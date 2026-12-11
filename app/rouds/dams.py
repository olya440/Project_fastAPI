from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependenses import require_user
from app.templates import templates
from app.models.users import Users
from app.db_api import list_dams

router = APIRouter()

@router.get("/dams", response_class=HTMLResponse)
def dams_list(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
    dams = list_dams(db)
    return templates.TemplateResponse(
        request=request,
        name="dams.html",
        context={"dams": dams, "user": user}
    )