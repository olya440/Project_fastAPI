from typing import Literal, Optional #Literal разерешат только строго определенные значения
from pydantic import BaseModel, Field, field_validator, model_validator
#Field - функция, которая задает правила валидации, field_validator - декоратор для создания своей проверки для конкретного поля, model_validator - декоратор для создания проверки, которая сравнивает несколько полей между собой

#валидация при входе
class LoginForm(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=128)

#валидация при регистрации
class RegisterForm(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=128)
    password2: str = Field(min_length=6, max_length=128)

    @model_validator(mode="after")
    def password_match(self):
        if self.password != self.password2:
            raise ValueError("Пароли не совпадают")
        return self #self - объект RegisterForm с уже заполненными полями

#валидация при создании бобра
class BeaverCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    weight: float = Field(ge=0, le=80)
    age: int = Field(ge=0, le=40)
    sex: Literal["M", "F", "unknown"] = "unknown"
    status: Literal["active", "relocated", "dead", "missing"] = "active"
    dam_id: Optional[int] = Field(default=None, ge=1)

    @field_validator("name")
    @classmethod #пишем, что метод принадлежит классу, а не его экземпляру, надо для новой версии пайдантик
    def strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Имя не может быть пустым")
        return v

#валидация при редактировании
class BeaverUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=100)
    weight: Optional[float] = Field(default=None, ge=0, le=80)
    age: Optional[int] = Field(default=None, ge=0, le=40)
    sex: Optional[Literal["M", "F", "unknown"]] = None
    status: Optional[Literal["active", "relocated", "dead", "missing"]] = None
    dam_id: Optional[int] = Field(default=None, ge=1)

#валидация при добавлении наблюдения
class ObservationCreate(BaseModel):
    kind: Literal["sighting", "feeding", "repair", "health", "other"] = "other"
    note: str = Field(min_length=3, max_length=500)