# Order Service — сервис заказов

## Описание
Микросервис отвечает за создание заказов, списание товаров со склада, отправку email-подтверждений и просмотр истории заказов.

## Пакетф
- Python 
- FastAPI 
- SQLAlchemy 
- PyJWT 
- Werkzeug
- Requests (HTTP-клиенты к AuthService, ProductService, CartFavoriteService)
- SMTP (отправка писем через Gmail)

### Локально/запуск
pip install -r requirements.txt
uvicorn app:app --reload --port 8004

### Docker/запуск
docker build -t order-service .
docker run -d -p 8004:8004 --name order-container order-service

### Docker Compose (все сервисы)/запуск
docker-compose up -d --build

## Переменные окружения (.env)
SMTP_EMAIL=ваша-почта@gmail.com
SMTP_PASSWORD=пароль-приложения
AUTH_SERVICE_URL=http://auth:8001
PRODUCT_SERVICE_URL=http://product:8002
CART_SERVICE_URL=http://cart:8003

## API

### Заказы

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| POST | /api/orders | Создать заказ | Авторизован |
| GET | /api/orders | Мои заказы | Авторизован |

### Админские методы

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| GET | /api/orders/admin | Все заказы | Admin |
| GET | /api/orders/admin/count | Количество заказов | Admin |
| GET | /api/orders/admin/last-month | Заказы за 30 дней | Admin |
| GET | /api/orders/admin/last-month/sum | Сумма за 30 дней | Admin |
| GET | /api/orders/admin/{id}/items | Состав заказа | Admin |

## Процесс создания заказа

1. Получает корзину из CartFavoriteService
2. Проверяет остатки через ProductService
3. Списывает товары со склада (PATCH decrease-stock)
4. Очищает корзину в CartFavoriteService
5. Отправляет email с подтверждением
6. При ошибке — откатывает транзакцию

## URL
http://localhost:8004/docs