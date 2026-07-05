import requests

from config import PRODUCT_SERVICE_URL

# HTTP-клиент для общения с ProductService из OrderService.
# Получает товар по ID через REST API.
def get_product(product_id: int):
    try:
        response = requests.get(
            f"{PRODUCT_SERVICE_URL}/api/products/{product_id}",
            timeout=5
        )

        try:
            data = response.json()
        except ValueError:
            data = {"detail": "Некорректный ответ ProductService"}

        return data, response.status_code

    except requests.RequestException:
        return {"detail": "ProductService недоступен"}, 503

# Уменьшает остаток товара на складе через PATCH-запрос к ProductService.
# Вызывается при создании заказа для списания товаров
def decrease_stock(product_id: int, quantity: int):
    try:
        response = requests.patch(
            f"{PRODUCT_SERVICE_URL}/api/products/{product_id}/decrease-stock",
            json={"quantity": quantity},
            timeout=5
        )

        try:
            data = response.json()
        except ValueError:
            data = {"detail": "Некорректный ответ ProductService"}

        return data, response.status_code

    except requests.RequestException:
        return {"detail": "ProductService недоступен"}, 503