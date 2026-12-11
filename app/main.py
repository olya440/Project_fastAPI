from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles #приложение для css
from fastapi.requests import Request
from fastapi.responses import RedirectResponse

from app.seed import init_db
from app.rouds.auth import router as auth_router
from app.rouds.beavers import router as beavers_router
from app.rouds.dams import router as dams_router
from app.rouds.stats import router as stats_router
from app.rouds.etl import router as etl_router
from app.templates import templates

app = FastAPI()

#подключаем папку static для CSS
app.mount("/static", StaticFiles(directory="static"), name="static")

#создаем таблицы при старте (если их нет)
init_db()

#подключаем роутер авторизации
app.include_router(auth_router)
app.include_router(beavers_router)
app.include_router(dams_router)
app.include_router(stats_router)
app.include_router(etl_router)


#обработчик ошибки 401 (не авторизован)
@app.exception_handler(401) #декоратор перехватчик
def not_logged_in(request: Request, exc: HTTPException):
    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie("session_id")
    return response


#обработчик ошибки 403 (нет прав)
@app.exception_handler(403)
def forbidden(request: Request, exc: HTTPException):
    needed = exc.detail.get("needed_role") if isinstance(exc.detail, dict) else None
    return templates.TemplateResponse(
        request=request,
        name="403.html",
        context={"needed_role": needed},
        status_code=403
    )