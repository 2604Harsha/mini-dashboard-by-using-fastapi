# from fastapi import FastAPI, Depends, HTTPException, status
# from sqlalchemy.orm import Session
# from db import SessionLocal, engine
# from models import User as UserModel
# from passlib.context import CryptContext
# from pydantic import BaseModel, EmailStr
# from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
# from datetime import datetime, timedelta
# from jose import JWTError, jwt
# from typing import Optional
# from routes.role_routers import router

# # Create tables
# UserModel.metadata.create_all(bind=engine)

# SECRET_KEY = "your_secret_key_here"
# ALGORITHM = "HS256"
# ACCESS_TOKEN_EXPIRE_MINUTES = 30

# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# app = FastAPI()
# app.include_router(router)

# # Dependency
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# # Password utils
# def get_password_hash(password: str) -> str:
#     return pwd_context.hash(password)

# def verify_password(plain_password: str, hashed_password: str) -> bool:
#     return pwd_context.verify(plain_password, hashed_password)

# # Pydantic models
# class RegisterUser(BaseModel):
#     username: str
#     email: EmailStr
#     full_name: str
#     password: str

# class User(BaseModel):
#     username: str
#     email: EmailStr
#     full_name: str

# class Token(BaseModel):
#     access_token: str
#     token_type: str

# # DB operations
# def get_user(db: Session, username: str):
#     return db.query(UserModel).filter(UserModel.username == username).first()

# def authenticate_user(db: Session, username: str, password: str):
#     user = get_user(db, username)
#     if not user or not verify_password(password, user.hashed_password):
#         return False
#     return user

# def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
#     to_encode = data.copy()
#     expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
#     to_encode.update({"exp": expire})
#     return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
#     try:
#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#         username: str = payload.get("sub")
#         if username is None:
#             raise HTTPException(status_code=401, detail="Invalid token")
#     except JWTError:
#         raise HTTPException(status_code=401, detail="Invalid token")
#     user = get_user(db, username)
#     if not user:
#         raise HTTPException(status_code=401, detail="User not found")
#     return user

# # Routes
# @app.post("/register")
# def register(user: RegisterUser, db: Session = Depends(get_db)):
#     if get_user(db, user.username):
#         raise HTTPException(status_code=400, detail="Username already exists")
#     hashed_pw = get_password_hash(user.password)
#     db_user = UserModel(
#         username=user.username,
#         email=user.email,
#         full_name=user.full_name,
#         hashed_password=hashed_pw
#     )
#     db.add(db_user)
#     db.commit()
#     db.refresh(db_user)
#     return {"msg": "User created successfully"}

# @app.post("/token", response_model=Token)
# def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
#     user = authenticate_user(db, form_data.username, form_data.password)
#     if not user:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Incorrect username or password",
#             headers={"WWW-Authenticate": "Bearer"},
#         )
#     access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
#     access_token = create_access_token(
#         data={"sub": user.username}, expires_delta=access_token_expires
#     )
#     return {"access_token": access_token, "token_type": "bearer"}

# @app.get("/user/me")
# def read_users_me(
#     current_user: UserModel = Depends(get_current_user), 
#     db: Session = Depends(get_db)
# ):
#     response = {
#         "username": current_user.username,
#         "email": current_user.email,
#         "full_name": current_user.full_name,
#         "role": current_user.role
#     }
#     if current_user.role == "admin":
#         total_users = db.query(UserModel).count()
#         response["total_users"] = total_users

#     return response



# from fastapi import FastAPI
# from db import Base, engine
# from routes.auth import router as auth_router
# from routes.role_routers import router as role_router

# Base.metadata.create_all(bind=engine)

# app = FastAPI()

# app.include_router(auth_router)
# app.include_router(role_router)


from fastapi import FastAPI
from db import Base, engine
from routes.auth import router as auth_router
from routes.role_routers import router as role_router
from routes.task import router as task_router
from routes.leave import router as leave_router
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth_router)
app.include_router(role_router)
app.include_router(task_router)
app.include_router(leave_router)
