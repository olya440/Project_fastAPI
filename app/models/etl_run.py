from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.users import Users


class EtlRun(Base):
    __tablename__ = 'etl_run'

    id: Mapped[int] = (mapped_column(primary_key=True))
    mode: Mapped[str] = mapped_column(String(20), default='etl') #показывает, что именно мы запускаем
    source_filename: Mapped[str] = mapped_column(String(255), nullable=False) #имя исходного файла
    started_at: Mapped[datetime] = mapped_column(default=datetime.now)
    finished_at: Mapped[Optional[datetime]] = mapped_column(default=None)
    status: Mapped[str] = mapped_column(String, default='running')
    rows_extracted: Mapped[int] = mapped_column(default=0) #сколько строк прочитано из CSV
    rows_rejected: Mapped[int] = mapped_column(Integer, default=0) #сколько строк отклонено валидацией

    error: Mapped[Optional[str]] = mapped_column(Text, default=None)
    started_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey('users.id', ondelete='SET NULL')) #кто запустил
    started_by: Mapped[Optional[Users]] = relationship()