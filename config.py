import os

# URL базы данных (по умолчанию SQLite)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///orders.db")

# URL сервиса авторизации (для проверки токенов и получения email)
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth:8001")

# URL сервиса товаров (для проверки остатков и списания)
PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://product:8002")

# URL сервиса корзины (для получения и очистки корзины при создании заказа)
CART_SERVICE_URL = os.getenv("CART_SERVICE_URL", "http://cart:8003")

# SMTP настройки для отправки писем с подтверждением заказа
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")