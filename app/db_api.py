from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.beavers import Beavers
from app.models.dams import Dams
from app.models.observations import Observations


def list_beavers(db: Session):
    return db.scalars(select(Beavers).order_by(Beavers.id)).all() #колонка бобров

def get_beaver_by_id(db: Session, id: int):
    return db.scalar(select(Beavers).where(Beavers.id == id))

def create_beaver(db: Session, data: dict, user_id: int):
    beaver = Beavers(**data, updated_by_id=user_id)
    db.add(beaver)
    db.commit()
    db.refresh(beaver)
    return beaver

def updated_beaver_by_id(db: Session, id: int, data: dict, user_id: int):
    beaver = get_beaver_by_id(db, id)
    if beaver:
        for key, value in data.items():
            setattr(beaver, key, value) #устанавливает атрибут объекта
        beaver.updated_by_id = user_id
        db.commit()
    return beaver

def delete_beaver_by_id(db: Session, id: int):
    beaver = get_beaver_by_id(db, id)
    if beaver:
        db.delete(beaver)
        db.commit()

def list_dams(db: Session):
    return db.scalars(select(Dams).order_by(Dams.id)).all()

def get_beaver_stats(db: Session):
    weight_row = db.execute(
        select(func.avg(Beavers.weight), func.max(Beavers.weight), func.min(Beavers.weight))
    ).one()

    total = db.scalar(select(func.count()).select_from(Beavers))

    by_status = db.execute(
        select(Beavers.status, func.count()).group_by(Beavers.status)
    ).all()

    return {
        "weight_stats": {"avg": weight_row[0], "max": weight_row[1], "min": weight_row[2]},
        "total_beavers": total,
        "by_status": by_status
    }

def get_observations_for_beaver(db: Session, beaver_id: int):
    return db.scalars(select(Observations).where(Observations.beaver_id == beaver_id).order_by(Observations.created_at.desc())).all()

def create_observation(db: Session, beaver_id: int, user_id: int, kind: str, note: str):
    obs = Observations(beaver_id=beaver_id, user_id=user_id, kind=kind, note=note)
    db.add(obs)
    db.commit()
    return obs