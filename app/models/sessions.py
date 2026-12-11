from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
#relationship позваляет работать со связями между таблицами так, как будто это обычные объекты в питоне

from app.database import Base
from app.models.users import Users

class Sessions(Base):
    __tablename__ = 'sessions'

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id',  ondelete='CASCADE'))
    user: Mapped[Users] = relationship() #виртуальный атрибут для связи, а не колонка