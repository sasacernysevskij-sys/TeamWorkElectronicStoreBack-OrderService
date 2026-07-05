import requests
from config import CART_SERVICE_URL

# Получает содержимое корзины пользователя из CartFavoriteService по токену авторизации.
# Используется OrderService при создании заказа
def get_my_cart(token: str):
    try:
        response = requests.get(
            f"{CART_SERVICE_URL}/api/cart",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        try:
            data = response.json()
        except ValueError:
            data = {"detail": "Некорректный ответ CartFavoriteService"}
        return data, response.status_code
    except requests.RequestException:
        return {"detail": "CartFavoriteService недоступен"}, 503

# Очищает корзину пользователя в CartFavoriteService после успешного создания заказа
def clear_my_cart(token: str):
    try:
        response = requests.delete(
            f"{CART_SERVICE_URL}/api/cart/clear",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        try:
            data = response.json()
        except ValueError:
            data = {"message": "Корзина очищена"}
        return data, response.status_code
    except requests.RequestException:
        return {"detail": "CartFavoriteService недоступен"}, 503