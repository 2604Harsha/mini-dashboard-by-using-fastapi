from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt, JWTError
from typing import Optional
from models import User
from db import SessionLocal
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from dependencies import get_db
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from schemas import RegisterUser,Token


router = APIRouter(tags=["Authentication"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")



def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_user(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

def authenticate_user(db: Session, username: str, password: str):
    user = get_user(db, username)
    if not user or not verify_password(password, user.hashed_password):
        return False
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = get_user(db, username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user

# def role_required(required_role: str):
#     """Role-based dependency function."""
#     def wrapper(current_user: User = Depends(get_current_user)):
#         if current_user.role != required_role:
#             raise HTTPException(
#                 status_code=status.HTTP_403_FORBIDDEN,
#                 detail=f"Access forbidden: Requires {required_role} role",
#             )
#         return current_user
#     return wrapper

def role_required(*allowed_roles: str):
    """Flexible role-based dependency allowing multiple roles."""
    def wrapper(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden: Requires one of {allowed_roles} roles",
            )
        return current_user
    return wrapper


@router.post("/register")
def register(user: RegisterUser, db: Session = Depends(get_db)):
    """Register a new user with a role."""
    if get_user(db, user.username):
        raise HTTPException(status_code=400, detail="Username already exists")

    hashed_pw = get_password_hash(user.password)

    db_user = User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_pw,
        role=user.role  
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return {"msg": f"User '{user.username}' created successfully with role '{user.role}'"}

@router.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login and generate access token."""
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},  # 👈 Include role in JWT
        expires_delta=access_token_expires,
    )

    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/user/me")
def read_users_me(current_user: User = Depends(get_current_user)):
    """Return current user details."""
    return {
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
    }


@router.get("/admin/dashboard")
def admin_dashboard(current_user: User = Depends(role_required("admin"))):
    """Accessible only to Admins."""
    return {"msg": f"Welcome Admin {current_user.username}"}


@router.get("/user/dashboard")
def user_dashboard(current_user: User = Depends(role_required("user", "admin"))):
    """Accessible to both Users and Admins."""
    if current_user.role == "admin":
        return {"msg": f"Admin {current_user.username} viewing User Dashboard"}
    return {"msg": f"Welcome User {current_user.username}"}
