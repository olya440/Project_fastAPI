import pytest
from pydantic import ValidationError #исключение, которое Pydantic выбрасывает, когда данные не проходят проверку
from app.schemas import BeaverCreate

#проверка очистки имени
def test_beaver_create_strips_name(beaver_payload):
    beaver_payload["name"] = "   Борис    "
    beaver = BeaverCreate(**beaver_payload) #словарь с правильными данными для бобра
    assert beaver.name == "Борис"  #пробелы должны обрезаться

@pytest.mark.parametrize(
    "field, value",
    [
        ("weight", -1),     #вес не может быть отрицательным
        ("weight", 101),    #вес не может быть больше 80
        ("age", -1),        #возраст не может быть отрицательным
        ("age", 100),       #возраст не может быть больше 40
    ]
)
def test_beaver_create_rejects_invalid_data(field, value, beaver_payload):
    beaver_payload[field] = value

    with pytest.raises(ValidationError) as exc_info: #с помощью as exc_info можем понять к какому полю относиться ошибка
        BeaverCreate(**beaver_payload)

    #проверяем, что ошибка относится именно к тому полю, которое мы сломали
    assert exc_info.value.errors()[0]["loc"] == (field,)