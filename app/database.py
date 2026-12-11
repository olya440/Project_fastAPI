from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
#DeclarativeBase — базовый класс для описания таблиц современным способом

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_URL = "postgresql+psycopg2://postgres:676767676767@localhost:5432/beavers"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)
#sessionmaker создает класс шаблон, а с помощью bind мы  привязываем этот шаблон к нашему движку

class Base(DeclarativeBase):
    #этот класс нужен, чтобы модели знали, что они являются твблицами бд
    pass

def get_db():
    db = SessionLocal() #создаем сессию
    try:
        yield db #отдаем ее в нужную функцию маршрута
    finally:
        db.close() #закрываем