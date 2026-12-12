from typing import Optional

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Float, Integer, ForeignKey

from app.database import Base
from app.models.users import Users

class Beavers(Base):
    __tablename__ = 'beavers'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    weight: Mapped[float] = mapped_column(Float)
    age: Mapped[int] = mapped_column(Integer, default=0)
    sex: Mapped[str] = mapped_column(String, default='unknown')
    status: Mapped[str] = mapped_column(String, default='active')
    dam_id: Mapped[Optional[int]] = mapped_column(ForeignKey('dams.id', ondelete='SET NULL'))
    updated_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey('users.id', ondelete='SET NULL'))
    dam: Mapped[Optional['Dams']] = relationship(back_populates='beavers') #связь двусторонняя: из бобра можно получить плотину (beaver.dam), а из плотины — список бобров (dam.beavers)
    updated_by: Mapped[Optional[Users]] = relationship()