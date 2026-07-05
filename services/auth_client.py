import requests

from config import AUTH_SERVICE_URL

# HTTP-клиент для общения с AuthService.
# Проверяет токен и возвращает данные пользователя (id, name, email, role)
def get_current_user(token: str):
    try:
        response = requests.get(
            f"{AUTH_SERVICE_URL}/api/auth/me",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )

        if response.status_code != 200:
            return None

        return response.json().get("user")

    except requests.RequestException:
        return None

# Проверяет что пользователь имеет роль admin.
# Используется ProductService и OrderService для защиты админских эндпоинтов
def verify_admin(token: str):
    user = get_current_user(token)

    if user and user.get("role") == "admin":
        return user

    return None
    
# Получает email пользователя по его ID через AuthService.
# Используется OrderService для отправки письма с подтверждением заказа
def get_user_email(token: str, user_id: int):
    try:
        response = requests.get(
            f"{AUTH_SERVICE_URL}/api/auth/me",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if response.status_code == 200:
            data = response.json()
            user = data.get("user", {})
            if user.get("id") == user_id:
                return user.get("email")
        return None
    except requests.RequestException:
        return None