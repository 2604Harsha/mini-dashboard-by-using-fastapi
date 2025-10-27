from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import get_db, role_required
from models import LeaveRequest, User
from schemas import LeaveRequestCreate, LeaveRequestUpdate

router = APIRouter(prefix="/leaves", tags=["Leave Requests"])

# User creates leave request
@router.post("/", dependencies=[Depends(role_required("user"))])
def create_leave(request: LeaveRequestCreate, db: Session = Depends(get_db), current_user: User = Depends(role_required("user"))):
    leave = LeaveRequest(
        user_id=current_user.id,
        reason=request.reason,
        start_date=request.start_date,
        end_date=request.end_date
    )
    db.add(leave)
    db.commit()
    db.refresh(leave)
    return {"msg": "Leave request submitted", "leave_id": leave.id}

# User sees their own leave requests
@router.get("/my", dependencies=[Depends(role_required("user"))])
def my_leaves(db: Session = Depends(get_db), current_user: User = Depends(role_required("user"))):
    leaves = db.query(LeaveRequest).filter(LeaveRequest.user_id == current_user.id).all()
    return {"leaves": [{"id": l.id, "reason": l.reason, "start_date": l.start_date, "end_date": l.end_date, "status": l.status} for l in leaves]}

# Admin sees all leave requests
@router.get("/", dependencies=[Depends(role_required("admin"))])
def all_leaves(db: Session = Depends(get_db)):
    leaves = db.query(LeaveRequest).all()
    return {"leaves": [{"id": l.id, "user_id": l.user_id, "reason": l.reason, "start_date": l.start_date, "end_date": l.end_date, "status": l.status} for l in leaves]}

# Admin updates leave status
@router.put("/{leave_id}", dependencies=[Depends(role_required("admin"))])
def update_leave(leave_id: int, request: LeaveRequestUpdate, db: Session = Depends(get_db)):
    leave = db.query(LeaveRequest).filter(LeaveRequest.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")
    if request.status not in ["approved", "rejected"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    leave.status = request.status
    db.commit()
    db.refresh(leave)
    return {"msg": "Leave request updated", "leave": {"id": leave.id, "status": leave.status}}
