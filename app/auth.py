import hashlib #для хеширования паролей
import secrets #для генерации случайного session_id

from fastapi.params import Depends #нужен для передачи сессии бд в функцию get_current_user
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi.requests import Request
from fastapi import Response

from app.database import get_db
from app.models.sessions import Sessions
from app.models.users import Users


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def check_credentials(db: Session, username: str, password: str) -> Users | None:
    #проверка логина и пароля
    user = db.scalar(select(Users).where(Users.username == username))
    if user is None:
        return None

    if user.password != hash_password(password):
        return None

    return user

def login_user(db: Session, response: Response, user: Users):
    #создание сессии (вход)
    session_id = secrets.token_hex(16)
    db.add(Sessions(session_id=session_id, user_id=user.id))
    response.set_cookie("session_id", session_id, httponly=True) #отправляем куки в браузер
    db.commit()
    return session_id

def get_current_user(request: Request, db: Session = Depends(get_db)):
    #эта функция нужна для защищенных страниц
    session_id = request.cookies.get("session_id")
    if not session_id:
        return None

    #ищем сессию в бд
    session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
    if not session:
        return None
    return session.user

def logout_user(db: Session, response: Response, request: Request):
    session_id = request.cookies.get("session_id")
    if session_id is not None:
        session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
        db.delete(session)
        db.commit()
    response.delete_cookie("session_id")

def register_user(db: Session, username: str, password: str) -> Users:
    #хешируем пароль и создаем юзера с ролью "user"
    new_user = Users(username=username, password=hash_password(password), role="user")
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
