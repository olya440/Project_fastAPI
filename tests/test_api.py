from app.models.beavers import Beavers
from app.models.users import Users
from app.auth import hash_password


def test_list_beavers_requires_login(client):
    #без авторизации должно перекидывать на /login
    response = client.get("/beavers", follow_redirects=False) #отправляет GET-запрос на страницу со списком
    assert response.status_code == 302 #проверяем, что сервер вернул редирект, а не страницу
    assert response.headers["Location"] == "/login" #проверяем, куда именно сервер перенаправил


def test_create_beaver_saves_data(admin_client, db_session, beaver_payload):
    #создаем бобра через JSON API (fetch)
    response = admin_client.post("/api/beavers", json=beaver_payload)

    assert response.status_code == 200
    body = response.json() #получаем JSON-ответ сервера
    assert body["ok"] is True #проверяем, что сервер подтвердил создание

    #проверяем, что бобр действительно появился в БД
    saved_beaver = db_session.query(Beavers).filter(Beavers.id == body["id"]).first()
    assert saved_beaver is not None
    assert saved_beaver.name == "Борис"
    assert saved_beaver.weight == 22.5

#проверка прав
def test_delete_beaver_forbidden_for_user(client, db_session):
    #создаем обычного пользователя
    user = Users(username="user1", password=hash_password("123456"), role="user")
    db_session.add(user)
    db_session.commit()

    #логиним его
    client.post("/api/login", data={"username": "user1", "password": "123456"})

    #пытаемся удалить бобра (должно быть 403 Forbidden)
    response = client.delete("/api/beavers/1")
    assert response.status_code == 403