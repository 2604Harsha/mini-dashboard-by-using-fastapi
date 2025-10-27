from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import get_db, role_required
from models import Task, User
from schemas import TaskCreate, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["Tasks"])

# Admin routes
@router.post("/", dependencies=[Depends(role_required("admin"))])
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == task.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db_task = Task(title=task.title, description=task.description, user_id=user.id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return {"msg": "Task created", "task": {"id": db_task.id, "title": db_task.title}}

@router.put("/{task_id}", dependencies=[Depends(role_required("admin"))])
def update_task(task_id: int, task: TaskUpdate, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    for key, value in task.dict(exclude_unset=True).items():
        setattr(db_task, key, value)

    db.commit()
    db.refresh(db_task)
    return {"msg": "Task updated", "task": {"id": db_task.id, "title": db_task.title}}

@router.delete("/{task_id}", dependencies=[Depends(role_required("admin"))])
def delete_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(db_task)
    db.commit()
    return {"msg": "Task deleted"}

# User route
@router.get("/", dependencies=[Depends(role_required("user", "admin"))])
def list_tasks(current_user: User = Depends(role_required("user", "admin")), db: Session = Depends(get_db)):
    if current_user.role == "admin":
        tasks = db.query(Task).all()
    else:
        tasks = db.query(Task).filter(Task.user_id == current_user.id).all()
    
    return {"tasks": [{"id": t.id, "title": t.title, "description": t.description, "status": t.status, "user_id": t.user_id} for t in tasks]}
