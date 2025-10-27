from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models import User as UserModel
from dependencies import get_db, get_current_user  

router = APIRouter()



@router.get("/admin/dashboard",tags=['login and profile'])
def admin_dashboard(
    db: Session = Depends(get_db), 
    current_user: UserModel = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied! Admins only.")

    users = db.query(UserModel).all()
    return {
        "message": f"Welcome Admin {current_user.username}",
        "dashboard": "Admin Dashboard",
        "total_users": len(users),
        "users": [{"username": u.username, "email": u.email, "role": u.role} for u in users]
        
    }


@router.get("/user/dashboard",tags=['login and profile'])
def user_dashboard(current_user: UserModel = Depends(get_current_user)):
    if current_user.role != "user":
        raise HTTPException(status_code=403, detail="Access denied! Users only.")
    return {
        "dashboard": "User Dashboard",
        "message": f"Welcome {current_user.username}! You can view your own data only."
    }

@router.get("/user/me",tags=['login and profile'])
def user_me(db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    response = {
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role
    }

    if current_user.role == "admin":
        response["total_users"] = db.query(UserModel).count()

    return response