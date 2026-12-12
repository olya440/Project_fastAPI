from fastapi import Request, APIRouter
from fastapi.params import Form, Depends #Form нужен, чтобы брать поле из html формы
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from pydantic import ValidationError

from app.database import get_db
from app.auth import check_credentials, login_user, logout_user, register_user
from app.schemas import RegisterForm #схема Pydantic для проверки регистрации
from app.templates import templates
from app.models.users import Users

#объект роутера, котрый союирает все маршруты
router = APIRouter()

#страница входа
@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, error: str | None = None, msg: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name='login.html',
        context={'error': error, 'msg': msg}
    )

#обработка входа
@router.post("/api/login")
def login(
        request: Request,
        db: Session = Depends(get_db), #создаем сессию
        username: str = Form(...), #... - поле обязательное, без него ошибка 422
        password: str = Form(...),
):
    user = check_credentials(db, username, password)
    if user is None:
        return RedirectResponse("/login?error=wrong", status_code=302) #статус код означает временное перенаправление

    response = RedirectResponse("/beavers", status_code=302)
    login_user(db, response, user) #создаёт сессию в базе и ставит cookie
    return response

@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request, error: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name='register.html',
        context={'error': error}
    )

@router.post("/api/register")
def register(
        request: Request,
        db: Session = Depends(get_db),
        username: str = Form(...),
        password: str = Form(...),
        password2: str = Form(...),
):
    try:
        #валидация данных через Pydantic
        data = RegisterForm(username=username, password=password, password2=password)

        #проверяем, нет ли уже такого пользователя
        existing = db.scalar(select(Users).where(Users.username == data.username))
        if existing:
            return RedirectResponse("/register?error=Этот логин уже занят", status_code=302)

        #создаем пользавателя
        register_user(db, data.username, data.password)
        return RedirectResponse("/login?msg=registered", status_code=302)

    except ValidationError as e:
        #если Pydantic нашел ошибки, выводим их на страницу
        err_msg = "; ".join(err["msg"] for err in e.errors())
        return RedirectResponse(f"/register?error={err_msg}", status_code=302)

#выход из системы
@router.post("/api/logout")
def logout(
    request: Request,
    db: Session = Depends(get_db)
):
    response = RedirectResponse("/login", status_code=302)
    logout_user(db, response, request)
    return response