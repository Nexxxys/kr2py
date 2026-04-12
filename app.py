from fastapi import FastAPI, Path, Query, Form, Request, Response, HTTPException, Header
from typing import Annotated
import time
import datetime
from models import UserCreate, Product, CommonHeaders
from constants import sample_products
from auth import authenticate_user, create_session_token, verify_and_extend_session

app = FastAPI(title="FastAPI KR2", version="1.0.0")

# --- Задание 3.1 ---
@app.post("/create_user")
def create_user_endpoint(user: UserCreate):
    # Возвращаем полученные данные
    return user.dict()

# --- Задание 3.2 ---
@app.get("/product/{product_id}", response_model=Product)
def get_product(product_id: int = Path(..., title="ID продукта")):
    product = next((p for p in sample_products if p.product_id == product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.get("/products/search")
def search_products(
    keyword: str = Query(..., title="Ключевое слово для поиска"),
    category: str | None = Query(None, title="Категория для фильтрации"),
    limit: int = Query(10, title="Максимальное количество товаров", ge=1)
):
    results = []
    for product in sample_products:
        if keyword.lower() in product.name.lower():
            if category is None or category.lower() == product.category.lower():
                results.append(product)
                if len(results) >= limit:
                    break
    return results

# --- Задание 5.1, 5.2, 5.3 (аутентификация с продлением) ---
@app.post("/login")
def login(
    response: Response,
    username: str = Form(...),
    password: str = Form(...)
):
    user = authenticate_user(username, password)
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")

    token = create_session_token(user["id"])
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=False, # Для тестирования
        max_age=300 # 5 минут
    )
    # В задании 5.1 ответ должен содержать cookie, этого достаточно
    return {"msg": "Login successful"}

@app.get("/profile")
def get_profile(request: Request, response: Response):
    user_id = verify_and_extend_session(request, response)
    # Возвращаем информацию профиля
    return {"user_id": user_id, "profile_info": "This is your profile."}


# --- Задание 5.4 ---
@app.get("/headers")
def get_headers(
    user_agent: Annotated[str | None, Header()] = None,
    accept_language: Annotated[str | None, Header()] = None,
):
    if not user_agent or not accept_language:
        raise HTTPException(status_code=400, detail="Missing required headers")

    # Простая проверка формата Accept-Language (упрощенная)
    # Более сложная проверка в моделях для задания 5.5
    import re
    if not re.match(r'^([a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})?(;q=[0-9](\.[0-9])?)?,?)+$', accept_language):
        raise HTTPException(status_code=400, detail="Invalid Accept-Language format")

    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language
    }

# --- Задание 5.5 ---
@app.get("/headers_new")
def get_headers_new(common_headers: CommonHeaders = Header()):
    return common_headers.dict(by_alias=True)

@app.get("/info")
def get_info(
    response: Response,
    common_headers: CommonHeaders = Header()
):
    # Устанавливаем заголовок X-Server-Time
    server_time = datetime.datetime.utcnow().isoformat()
    response.headers["X-Server-Time"] = server_time

    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": common_headers.dict(by_alias=True)
    }
