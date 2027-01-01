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

def current_user(token=Depends(security), db: Session = Depends(get_db)):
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
        return user
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(401, "Invalid or expired token")

@app.get("/users")
def get_users(
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    users = db.query(User).order_by(User.name).all()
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
    assignee_id: int = Field(gt=0)

def task_response(t):
    return {
        "id": t.id,
        "title": t.title,
        "description": t.description,
        "status": t.status,
        "deadline": t.deadline,
        "assignee_id": t.assignee_id,
        "assignee": t.assignee.name
    }

@app.get("/tasks")
def get_tasks(
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    tasks = db.query(Task).order_by(Task.id.desc()).all()
    return [task_response(t) for t in tasks]

@app.post("/tasks", status_code=201)
def create_task(
    data: TaskInput,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    if not db.get(User, data.assignee_id):
        raise HTTPException(404, "Assignee not found")

    task = Task(**data.model_dump())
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
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "Task not found")

    if not db.get(User, data.assignee_id):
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
    task = db.get(Task, task_id)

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
    task = db.get(Task, task_id)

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
    return {"answer": answer(db, data.question)}
