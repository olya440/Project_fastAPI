from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, ForeignKey

from app.database import Base
from app.models.users import Users
from app.models.beavers import Beavers

class Observations(Base):
    __tablename__ = "observations"

    id: Mapped[int] = mapped_column(primary_key=True)
    beaver_id: Mapped[int] = mapped_column(ForeignKey('beavers.id', ondelete="CASCADE"))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete="CASCADE"))
    kind: Mapped[str] = mapped_column(String(), default='other') #это колонка отвечает за поведение (или за какой то факт о бобре) бобрика в момент наблюдения, тут пишем только категорию
    note: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)
    beaver: Mapped[Beavers] = relationship()
    user: Mapped[Users] = relationship()