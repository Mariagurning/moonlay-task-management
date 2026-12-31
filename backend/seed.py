from sqlalchemy.orm import Session
from pwdlib import PasswordHash
from database import engine
from models import User

pwd = PasswordHash.recommended()

with Session(engine) as db:
    for name in ["Maria", "Daniel", "Clara"]:
        email = name.lower() + "@example.com"

        if not db.query(User).filter_by(email=email).first():
            db.add(User(
                name=name,
                email=email,
                password_hash=pwd.hash("Demo123!")
            ))

    db.commit()
    print("Demo users created successfully!")
