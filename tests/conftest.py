import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool #"клей", который не даёт тестовой базе данных исчезнуть между запросами
from fastapi.testclient import TestClient #специальный «фейковый браузер» из FastAPI

from app.database import Base, get_db
from app.auth import get_current_user
from app.models.users import Users
from app.models.beavers import Beavers
from app.models.dams import Dams

#создаем тестовую БД в памяти (SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:" #база данных в оперативной памяти
#создает объект SQLAlchemy
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}, #разрешение использовать это соединение из любого потока
    poolclass=StaticPool, #пул соедениний, используем одно и то же соединение для всех запросов
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) #фабрика сессий, привязанная к тестовой базе


@pytest.fixture
def beaver_payload():
    return {"name": "Борис", "weight": 22.5, "age": 6, "sex": "M", "status": "active", "dam_id": None}

#импортирует ваше FastAPI-приложение, импорт внутри функции, чтобы не было циклического
@pytest.fixture
def app():
    from app.main import app as application
    return application


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine) #создаем таблицы

    #создаем админа для тестов
    db = TestingSessionLocal()
    admin = Users(id=1, username="admin", password="12345", role="admin")
    db.add(admin)
    db.commit()
    db.close()

    try:
        yield TestingSessionLocal() #отдаем сессию в тест
    finally:
        Base.metadata.drop_all(bind=engine) #удаляем таблицы после теста


@pytest.fixture
def client(app, db_session):
    def override_get_db():
        return db_session

    app.dependency_overrides[get_db] = override_get_db #подменяем на тестовую SQLite-сессию
    try:
        #создает фейковый браузер
        with TestClient(app) as c:
            yield c
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def admin_client(client, app, db_session):
    # подменяем проверку авторизации, чтобы не логиниться через форму
    admin = db_session.query(Users).filter(Users.role == "admin").first()
    app.dependency_overrides[get_current_user] = lambda: admin #анонимная функция, возвращающая объект admin
    return client