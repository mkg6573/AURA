from sqlalchemy import func

from backend.database.connection import SessionLocal
from backend.models.user import User
from passlib.context import CryptContext


pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated = "auto"
)

def hash_password(password:str):
    return pwd_context.hash(password)

def verify_password(password:str,hashed_password:str):
    return pwd_context.verify(password,hashed_password)


def create_user(name:str,email:str,password:str):
    db = SessionLocal()

    try:
        hashed_password = hash_password(password)

        user = User(name=name,email=email,password_hash=hashed_password)
        db.add(user)
        db.commit()
        db.refresh(user)

        return user

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

def get_user(user_id:int):
    db = SessionLocal()

    try:
        return db.query(User).filter(
            user_id==user_id
            ).first()
    finally:
        db.close()    

def get_user_by_email(email: str, *, case_insensitive: bool = False):
    email_column = func.lower(User.email) if case_insensitive else User.email
    value = email.lower() if case_insensitive else email
    with SessionLocal() as db:
        return db.query(User).filter(email_column == value).first()
