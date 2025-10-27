
from pydantic import BaseModel, EmailStr
from  datetime import date 
from typing import Optional

class RegisterUser(BaseModel):
    username: str
    email: EmailStr
    full_name: str
    password: str
    role: Optional[str] = "user"  

class Token(BaseModel):
    access_token: str
    token_type: str

class TaskCreate(BaseModel):
    title: str
    description: str
    user_id: int  # assign task to this user

class TaskUpdate(BaseModel):
    title: Optional[str]
    description: Optional[str]
    status: Optional[str]

class LeaveRequestCreate(BaseModel):
    reason: str
    start_date: date
    end_date: date

class LeaveRequestUpdate(BaseModel):
    status: Optional[str] 