from typing import Optional, List
# Optional - необязательно

from sqlalchemy import String, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

class Dams(Base):
    __tablename__ = 'dams'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    river: Mapped[str] = mapped_column(String, nullable=False)
    length_m: Mapped[float] = mapped_column(Float, default=0.0)
    built_year: Mapped[Optional[int]] = mapped_column(default=None)
    beavers: Mapped[List['Beavers']] = relationship(back_populates='dam')
    #back_populates='dam' - это указатель на «ответную» сторону связи