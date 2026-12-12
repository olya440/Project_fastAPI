from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
#через Mapped мы показываем, что это колонка, а не просто переменная; mapped_column - функция, которая создает саму колонку

from app.database import Base #родительский класс из database.py

#объявдение таблицы
class Users(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String, default='user')