from pathlib import Path

from sqlalchemy import create_engine #движок — это объект, который знает, как подключаться к базе данных
from sqlalchemy.orm import sessionmaker, DeclarativeBase #DeclarativeBase — базовый класс для описания таблиц

BASE_DIR = Path(__file__).resolve().parent.parent #корень проекта

DATABASE_URL = "postgresql+psycopg2://postgres:676767676767@localhost:5432/beavers" #строка подключения

engine = create_engine(DATABASE_URL) #объект для подключения к бд

SessionLocal = sessionmaker(bind=engine) #создание сессии
#sessionmaker создает класс шаблон, а с помощью bind мы  привязываем этот шаблон к нашему движку

class Base(DeclarativeBase):
    #этот класс нужен, чтобы модели знали, что они являются твблицами бд
    pass

def get_db():
    db = SessionLocal() #создаем сессию
    try:
        yield db #отдаем ее в нужную функцию роутера
    finally:
        db.close() #закрываем