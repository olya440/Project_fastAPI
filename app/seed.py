import hashlib

from sqlalchemy import select, func

from app.database import Base, engine, SessionLocal
from app.models.beavers import Beavers
from app.models.dams import Dams
from app.models.users import Users

USERS = [
    ("admin", hashlib.sha256("12345".encode()).hexdigest(), "admin"),
    ("moderator", hashlib.sha256("qwerty".encode()).hexdigest(), "moderator"),
    ("user", hashlib.sha256("asdfg".encode()).hexdigest(), "user"),
]

DEFAULT_DAMS = [
    ("Плотина у ивы", "Лена", 8.0, 2021),
    ("Самая большая плотина", "Лена", 14.5, 2022),
]

DEFAULT_BEAVERS = [
    ("Бобик", 22.5, 6, "M", "active", "Плотина у ивы"),
    ("Бобрик-добрик", 25.0, 9, "F", "active", "Плотина у ивы"),
    ("Данил", 18.0, 4, "M", "active", "Самая большая плотина"),
    ("Вэний", 30.5, 18, "M", "missing", None),
]

#создание таблиц
def init_db():
    Base.metadata.create_all(engine) #для каждой модели генерирует скл

    with SessionLocal() as db:
        #добовляем пользователей
        if db.scalar(select(func.count()).select_from(Users)) == 0:
            for u, p, r in USERS:
                db.add(Users(username=u, password=p, role=r)) #добавляет объект в сессию, но пока не в бд
            db.commit()

        # получаем админа для привязки (кто обновил)
        admin = db.scalar(select(Users).where(Users.role == "admin"))

        #добавляем плотины
        dams_dict = {} #нужен, чтобы потом по имени плотины найти её id и привязать к бобру
        if db.scalar(select(func.count()).select_from(Dams)) == 0:
            for  n, r, l, b in DEFAULT_DAMS:
                dam = Dams(name=n, river=r, length_m=l, built_year=b)
                db.add(dam)
                db.flush() #отправляет INSERT в БД без коммита
                dams_dict[n] = dam
            db.commit()
        else:
            for d in db.scalars(select(Dams)): #db.scalars(select(Dams)) - список всех объектов
                dams_dict[d.name] = d

        #добавляем бобров
        beavers_dict = {}  # по имени бобра найдём его id для привязки к наблюдениям
        if db.scalar(select(func.count()).select_from(Beavers)) == 0:
            for n, w, a, s, st, d in DEFAULT_BEAVERS:
                beaver = Beavers(
                    name=n,
                    weight=w,
                    age=a,
                    sex=s,
                    status=st,
                    dam_id=dams_dict[d].id if d else None,
                    updated_by_id=admin.id if admin else None
                )
                db.add(beaver)
                db.flush()
                beavers_dict[n] = beaver
            db.commit()
        else:
            for b in db.scalars(select(Beavers)):
                beavers_dict[b.name] = b

if __name__ == '__main__':
    init_db()
    print("БД успешно создана и наполнена")

