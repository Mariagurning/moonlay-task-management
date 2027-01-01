from fastapi import Header
from workspace import active_workspace, workspace_users, valid_member
from datetime import time
from workspace import personal_workspace
import os
import jwt
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from pydantic import BaseModel
from pwdlib import PasswordHash
from database import engine
from models import User, Task

app = FastAPI(title="Task Management API")
pwd = PasswordHash.recommended()
SECRET = os.environ["SECRET_KEY"]
security = HTTPBearer()

def get_db():
    with Session(engine) as db:
        yield db

class Login(BaseModel):
    email: str
    password: str

@app.get("/")
def home():
    return {"message": "API is running"}

@app.post("/login")
def login(data: Login, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=data.email).first()

    if not user or not pwd.verify(data.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")

    token = jwt.encode({
        "sub": str(user.id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=2)
    }, SECRET, algorithm="HS256")

    return {
        "access_token": token,
        "token_type": "bearer",
        "name": user.name
    }

def current_user(x_workspace_id: int | None = Header(None), token=Depends(security), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(
            token.credentials,
            SECRET,
            algorithms=["HS256"],
            options={"require": ["exp", "sub"]}
        )
        user = db.get(User, int(payload["sub"]))
        if not user:
            raise HTTPException(401, "User not found")
        user.active_wid = active_workspace(db,user.id,x_workspace_id)
        return user
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(401, "Invalid or expired token")

@app.get("/users")
def get_users(
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    users = workspace_users(db,user.active_wid)
    return [
        {"id": u.id, "name": u.name}
        for u in users
    ]

from datetime import date
from typing import Literal
from pydantic import Field, ConfigDict

class TaskInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    status: Literal["Todo", "In Progress", "Done"]
    deadline: date
    deadline_time: time | None = None
    assignee_id: int = Field(gt=0)

def task_response(t):
    return {
        "id": t.id,
        "title": t.title,
        "description": t.description,
        "status": t.status,
        "deadline": t.deadline,
        "deadline_time": t.deadline_time,
        "assignee_id": t.assignee_id,
        "assignee": t.assignee.name
    }

@app.get("/tasks")
def get_tasks(
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    tasks = db.query(Task).filter_by(workspace_id=user.active_wid).order_by(Task.id.desc()).all()
    return [task_response(t) for t in tasks]

@app.post("/tasks", status_code=201)
def create_task(
    data: TaskInput,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    if not valid_member(db,user.active_wid,data.assignee_id):
        raise HTTPException(404, "Assignee not found")

    task = Task(**data.model_dump(), workspace_id=user.active_wid)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task_response(task)

@app.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    data: TaskInput,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    task = db.query(Task).filter_by(id=task_id, workspace_id=user.active_wid).first()
    if not task:
        raise HTTPException(404, "Task not found")

    if not valid_member(db,user.active_wid,data.assignee_id):
        raise HTTPException(404, "Assignee not found")

    for key, value in data.model_dump().items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task_response(task)

@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    task = db.query(Task).filter_by(id=task_id, workspace_id=user.active_wid).first()

    if not task:
        raise HTTPException(404, "Task not found")

    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}

class StatusInput(BaseModel):
    status: Literal["Todo", "In Progress", "Done"]

@app.patch("/tasks/{task_id}/status")
def change_status(
    task_id: int,
    data: StatusInput,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    task = db.query(Task).filter_by(id=task_id, workspace_id=user.active_wid).first()

    if not task:
        raise HTTPException(404, "Task not found")

    task.status = data.status
    db.commit()
    db.refresh(task)
    return task_response(task)

from assistant_api import Question, answer

@app.post("/chat")
def chat(
    data: Question,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    return {"answer": answer(db, data.question, user.active_wid)}

import re
from sqlalchemy.exc import IntegrityError

class Register(BaseModel):
    name: str = Field(min_length=2,max_length=100)
    email: str = Field(max_length=150)
    password: str = Field(min_length=8,max_length=128)
    confirm_password: str

@app.post("/register",status_code=201)
def register(data:Register,db:Session=Depends(get_db)):
    email=data.email.strip().lower()
    name=data.name.strip()

    if len(name)<2:
        raise HTTPException(400,"Invalid name")

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email):
        raise HTTPException(400,"Invalid email")

    if data.password != data.confirm_password:
        raise HTTPException(400,"Passwords do not match")

    if db.query(User).filter_by(email=email).first():
        raise HTTPException(409,"Email already registered")

    new_user=User(
        name=name,
        email=email,
        password_hash=pwd.hash(data.password)
    )

    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409,"Email already registered")

    return {"message":"Account created successfully"}

from teams import setup_teams
setup_teams(app,get_db,current_user)
