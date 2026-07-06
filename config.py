import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///orders.db")
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth:8001")
PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://product:8002")
CART_SERVICE_URL = os.getenv("CART_SERVICE_URL", "http://cart:8003")

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_EMAIL = os.getenv("SMTP_EMAIL", "sasacernysevskij@gmail.com")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "qrgawqvxbiwobjfj")