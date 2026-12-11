from fastapi import APIRouter, Request, UploadFile, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.dependenses import require_role
from app.etl import list_sources, run_etl, resolve_source, save_upload
from app.models.etl_run import EtlRun
from app.models.users import Users
from app.templates import templates

router = APIRouter()


#страница етл
@router.get("/etl", response_class=HTMLResponse)
def etl_page(
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(require_role("admin")),
        msg: str | None = None,
        error: str | None = None,
        run_id: int | None = None,
):
    #берем последние 20 запусков для истории
    runs = db.scalars(select(EtlRun).order_by(EtlRun.id.desc()).limit(20)).all()

    return templates.TemplateResponse(
        request=request,
        name="etl.html",
        context={
            "runs": runs,
            "msg": msg,
            "error": error,
            "last_run_id": run_id,
            "user": user,
            "sources": list_sources(),
        }
    )


#загрузка файла
@router.post("/etl/upload", response_class=RedirectResponse)
def upload_file(
        file: UploadFile,
        user: Users = Depends(require_role("admin")),
):
    if not file.filename:
        return RedirectResponse("/etl?error=nofile", status_code=302)
    if not file.filename.lower().endswith(".csv"):
        return RedirectResponse("/etl?error=notcsv", status_code=302)

    payload = file.file.read() #объект, который ведет себя как файл, чтобы не загружать оперативку
    if len(payload) > 2 * 1024 * 1024:  #ограничение 2 МБ
        return RedirectResponse("/etl?error=big", status_code=302)

    save_upload(file.filename, payload)
    return RedirectResponse("/etl?msg=uploaded", status_code=302)


#запуск пайплайна
@router.post("/etl/run", response_class=RedirectResponse)
def etl_run(
        db: Session = Depends(get_db),
        user: Users = Depends(require_role("admin")),
        source: str = Form("sample"),
):
    run = run_etl(db, resolve_source(source), user.id)
    return RedirectResponse(f"/etl?msg={run.status}&run_id={run.id}", status_code=302)