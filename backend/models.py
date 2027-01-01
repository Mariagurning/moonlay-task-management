from sqlalchemy import Time
from sqlalchemy import (
    Column, Integer, String, Text,
    Date, ForeignKey, CheckConstraint
)
from sqlalchemy.orm import declarative_base, relationship
from database import engine

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)

    tasks = relationship("Task", back_populates="assignee")

class Task(Base):
    workspace_id = Column(Integer, nullable=False)
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
   
    description = Column(Text, nullable=False)
    status = Column(String(20), default="Todo", nullable=False)
    deadline = Column(Date, nullable=False)
    deadline_time = Column(Time, nullable=True)
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    assignee = relationship("User", back_populates="tasks")

    __table_args__ = (
        CheckConstraint(
            "status IN ('Todo', 'In Progress', 'Done')",
            name="valid_status"
        ),
    )

if __name__ == "__main__":
    Base.metadata.create_all(engine)
    print("Tables created successfully!")
