from fastapi import HTTPException, Request, Response
from itsdangerous import URLSafeTimedSerializer
import uuid
import time
from constants import USERS_DB

# Настройки безопасности
SECRET_KEY = "your-super-secret-key-change-me" # В реальной жизни - из переменной окружения
serializer = URLSafeTimedSerializer(SECRET_KEY)

SESSION_TIMEOUT = 300  # 5 минут (в секундах)
EXTEND_THRESHOLD = 180  # 3 минуты (в секундах)

def authenticate_user(username: str, password: str):
    user = USERS_DB.get(username)
    if user and user["password"] == password:
        return user
    return None

def create_session_token(user_id: str):
    timestamp = int(time.time())
    data = f"{user_id}.{timestamp}"
    signature = serializer.dumps(data)
    return signature

def verify_and_extend_session(request: Request, response: Response):
    session_token = request.cookies.get("session_token")
    if not session_token:
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        # itsdangerous автоматически проверяет подпись и время жизни (max_age)
        # Но нам нужно самим обработать продление
        # Разделяем токен вручную
        parts = session_token.rsplit('.', 1) # Разделяем на 'data' и 'signature'
        if len(parts) != 2:
             raise HTTPException(status_code=401, detail="Invalid session")
        data, signature = parts[0], parts[1]

        # Проверяем подпись
        decoded_data = serializer.loads(signature, max_age=SESSION_TIMEOUT + 1) # +1 чтобы не сработало время его самого
        if decoded_data != data:
             raise HTTPException(status_code=401, detail="Invalid session")

        # Теперь разбираем data
        user_id_str, timestamp_str = data.split('.', 1)
        timestamp = int(timestamp_str)
        current_time = int(time.time())

        time_since_last_activity = current_time - timestamp

        if time_since_last_activity > SESSION_TIMEOUT:
            raise HTTPException(status_code=401, detail="Session expired")

        should_extend = EXTEND_THRESHOLD <= time_since_last_activity < SESSION_TIMEOUT
        if should_extend:
            new_token = create_session_token(user_id_str)
            response.set_cookie(
                key="session_token",
                value=new_token,
                httponly=True,
                secure=False,  # Для тестирования
                max_age=SESSION_TIMEOUT
            )
        return user_id_str

    except Exception as e: # ItsDangerous может выбросить SignatureExpired, BadSignature
        print(f"Auth error: {e}") # Логирование для отладки
        raise HTTPException(status_code=401, detail="Invalid session")