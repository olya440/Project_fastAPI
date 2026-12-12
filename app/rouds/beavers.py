from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependenses import require_user, require_role
from app.schemas import BeaverCreate, BeaverUpdate
from app.templates import templates
from app.models.users import Users
from app.db_api import (
    list_beavers,
    get_beaver_by_id,
    create_beaver,
    updated_beaver_by_id,
    delete_beaver_by_id,
    list_dams,
    get_observations_for_beaver,
    create_observation,
)


router = APIRouter()

#корневой маршрут
@router.get("/")
def root():
    return RedirectResponse(url="/beavers")

#список всех бобров
@router.get("/beavers", response_class=HTMLResponse)
def beavers_list(
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(require_user), #проверяет, что пользователь авторизован
        msg: str | None = None,
        error: str | None = None
):
    beavers = list_beavers(db)
    return templates.TemplateResponse(
        request=request,
        name="beavers.html",
        context={"beavers": beavers, "user": user, "msg": msg, "error": error}
    )


#карточка одного бобра
@router.get("/beavers/{id}", response_class=HTMLResponse)
def beaver_detail(
        id: int,
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(require_user)
):
    beaver = get_beaver_by_id(db, id)
    if not beaver:
        return RedirectResponse("/beavers?error=notfound", status_code=302)

    observations = get_observations_for_beaver(db, id)
    return templates.TemplateResponse(
        request=request,
        name="beaver.html",
        context={"beaver": beaver, "observations": observations, "user": user}
    )


#форма создания
@router.get("/beavers/new", response_class=HTMLResponse)
def beaver_new_page(
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(require_role("moderator"))
):
    dams = list_dams(db)
    return templates.TemplateResponse(
        request=request,
        name="beaver_form.html",
        context={"mode": "create", "beaver": None, "dams": dams, "user": user}
    )


#форма редактирования
@router.get("/beavers/{id}/edit", response_class=HTMLResponse)
def beaver_edit_page(
        id: int,
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(require_role("moderator"))
):
    beaver = get_beaver_by_id(db, id)
    if not beaver:
        return RedirectResponse("/beavers?error=notfound", status_code=302)

    dams = list_dams(db)
    return templates.TemplateResponse(
        request=request,
        name="beaver_form.html",
        context={"mode": "edit", "beaver": beaver, "dams": dams, "user": user}
    )


#API создания (принимает JSON от fetch)
@router.post("/api/beavers")
def api_create_beaver(
        data: BeaverCreate, #JSON из fetch
        db: Session = Depends(get_db),
        user: Users = Depends(require_role("moderator"))
):
    beaver = create_beaver(db, data.model_dump(), user.id) #data.model_dump() — превращает объект Pydantic в словарь
    return {"ok": True, "id": beaver.id}


#API обновления (принимает JSON от fetch)
@router.put("/api/beavers/{id}")
def api_update_beaver(
        id: int,
        data: BeaverUpdate,
        db: Session = Depends(get_db),
        user: Users = Depends(require_role("moderator"))
):
    beaver = updated_beaver_by_id(db, id, data.model_dump(exclude_unset=True), user.id) #exclude_unset=True — возвращает только те поля, которые были явно переданы
    if not beaver:
        raise HTTPException(status_code=404, detail="Бобр не найден")
    return {"ok": True, "id": beaver.id}


#fetch-удаление
@router.delete("/api/beavers/{id}")
def beaver_delete(
        id: int,
        db: Session = Depends(get_db),
        user: Users = Depends(require_role("admin")),
):
    delete_beaver_by_id(db, id)
    return {"ok": True}


#добавление наблюдения
@router.post("/beavers/{id}/observations")
def add_observation(
        id: int,
        db: Session = Depends(get_db),
        user: Users = Depends(require_role("moderator")),
        kind: str = Form(...),
        note: str = Form(...)
):
    create_observation(db, beaver_id=id, user_id=user.id, kind=kind, note=note)
    return RedirectResponse(f"/beavers/{id}", status_code=302)