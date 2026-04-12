from pydantic import BaseModel, EmailStr, Field, validator
import re

class UserCreate(BaseModel):
    name: str = Field(..., description="Имя пользователя", min_length=1)
    email: EmailStr = Field(..., description="Адрес электронной почты")
    age: int | None = Field(None, description="Возраст пользователя", ge=1)
    is_subscribed: bool | None = Field(False, description="Подписан ли пользователь")

class Product(BaseModel):
    product_id: int
    name: str
    category: str
    price: float

# Модель для задания 5.5
class CommonHeaders(BaseModel):
    user_agent: str = Field(..., alias="User-Agent")
    accept_language: str = Field(..., alias="Accept-Language")

    @validator('accept_language')
    def validate_accept_language(cls, v):
        # Простая проверка формата Accept-Language (может быть усложнена)
        # Паттерн: lang-LOCALE,lang;q=0.9
        pattern = r'^([a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})?(;q=[0-9](\.[0-9])?)?,?)+$'
        if not re.match(pattern, v):
            raise ValueError("Неверный формат заголовка Accept-Language")
        return v