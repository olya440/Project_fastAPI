from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependenses import require_user
from app.templates import templates
from app.models.users import Users
from app.db_api import get_beaver_stats

router = APIRouter()

@router.get("/stats", response_class=HTMLResponse)
def stats_page(
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(require_user),
):
    #получаем статистику из функции db_api
    stats = get_beaver_stats(db)

    return templates.TemplateResponse(
        request=request,
        name='stats.html',
        context={
            "weight_stats": stats["weight_stats"],
            "total_beavers": stats["total_beavers"],
            "by_status": stats["by_status"],
            "user": user
        }
    )