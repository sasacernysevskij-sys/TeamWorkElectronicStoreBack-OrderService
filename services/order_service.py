from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from models.order import Order
from models.order_item import OrderItem

from services.cart_client import get_my_cart, clear_my_cart
from services.product_client import get_product, decrease_stock
from services.auth_client import get_user_email
from config import SMTP_HOST, SMTP_PORT, SMTP_EMAIL, SMTP_PASSWORD


class OrderService:
    # ---Отправляет email с подтверждением заказа через SMTP (Gmail).
    # ---Получает email пользователя через AuthService, формирует письмо с перечнем товаров и суммой
    def send_order_email(self, token, user_id, order_id, total_price, items):
        email = get_user_email(token, user_id)
        if not email:
            print(f"Не удалось получить email для user_id={user_id}")
            return

        items_text = ""
        for item in items:
            items_text += f"- {item['name']}: {item['quantity']} x {item['price']}₴\n"

        msg = MIMEMultipart()
        msg["Subject"] = f"Замовлення №{order_id} оформлено"
        msg["From"] = SMTP_EMAIL
        msg["To"] = email

        body = f"""Дякуємо за замовлення!

Номер замовлення: #{order_id}
Сума: {total_price}₴

Товари:
{items_text}

Статус: new
Очікуйте повідомлення про відправку.

З повагою, M·TAC Shop
"""
        msg.attach(MIMEText(body, "plain", "utf-8"))

        try:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
                server.starttls()
                server.login(SMTP_EMAIL, SMTP_PASSWORD)
                server.sendmail(SMTP_EMAIL, email, msg.as_string())
            print(f"Письмо отправлено на {email}")
        except Exception as e:
            print(f"Ошибка отправки письма: {e}")

    # ---Извлекает список товаров из ответа CartFavoriteService
    def _extract_cart_items(self, cart_response):
        if isinstance(cart_response, list):
            return cart_response
        if not isinstance(cart_response, dict):
            return []
        if isinstance(cart_response.get("items"), list):
            return cart_response["items"]
        if isinstance(cart_response.get("cart"), list):
            return cart_response["cart"]
        if isinstance(cart_response.get("cart_items"), list):
            return cart_response["cart_items"]
        return []
    # Создаёт заказ из корзины пользователя, шаги: 
    #1) получает корзину из CartFavoriteService, 
    #2) проверяет остатки через ProductService,
    #3) списывает товары со склада, 
    #4) очищает корзину, 
    #5) отправляет email с подтверждением.
    # При ошибке на любом шаге — откатывает транзакцию (rollback)
    def create_order(self, db, user_id, token):
        cart_response, cart_status = get_my_cart(token)

        if cart_status != 200:
            return {
                "detail": "Не удалось получить корзину",
                "cart_service_response": cart_response
            }, cart_status

        cart_items = self._extract_cart_items(cart_response)

        if len(cart_items) == 0:
            return {"detail": "Корзина пустая"}, 400

        try:
            total_price = 0
            products_data = []

            for cart_item in cart_items:
                product_id = cart_item.get("product_id")
                quantity = cart_item.get("quantity", 1)

                if product_id is None:
                    return {"detail": "В элементе корзины отсутствует product_id"}, 400

                product, product_status = get_product(product_id)

                if product_status == 404:
                    return {"detail": f"Товар с id {product_id} не найден"}, 404

                if product_status != 200:
                    return {
                        "detail": "Не удалось получить товар из ProductService",
                        "product_service_response": product
                    }, product_status

                stock = product.get("stock", 0)
                if stock < quantity:
                    return {"detail": f"Недостаточно товара на складе: {product.get('name')}"}, 400

                discount_percent = product.get("discount_percent", 0)
                discount_price = product.get("discount_price", product.get("price", 0))
                final_price = discount_price * quantity
                total_price += final_price

                products_data.append({
                    "product_id": product_id,
                    "name": product.get("name"),
                    "article": product.get("article"),
                    "price": product.get("price", 0),
                    "discount_percent": discount_percent,
                    "discount_price": discount_price,
                    "final_price": final_price,
                    "quantity": quantity,
                    "subtotal": discount_price * quantity
                })

            order = Order(
                user_id=user_id,
                status="new",
                total_price=total_price
            )
            db.add(order)
            db.flush()

            order_items_response = []

            for item in products_data:
                stock_response, stock_status = decrease_stock(
                    product_id=item["product_id"],
                    quantity=item["quantity"]
                )
                if stock_status != 200:
                    db.rollback()
                    return {
                        "detail": "Не удалось списать товар со склада",
                        "product_id": item["product_id"],
                        "product_service_response": stock_response
                    }, stock_status

                order_item = OrderItem(
                    order_id=order.id,
                    product_id=item["product_id"],
                    quantity=item["quantity"],
                    price=item["price"],
                    discount_percent=item["discount_percent"],
                    final_price=item["final_price"]
                )
                db.add(order_item)

                order_items_response.append({
                    "product_id": item["product_id"],
                    "name": item["name"],
                    "article": item["article"],
                    "quantity": item["quantity"],
                    "price": item["price"],
                    "discount_percent": item["discount_percent"],
                    "discount_price": item["discount_price"],
                    "final_price": item["final_price"]
                })

            db.commit()
            db.refresh(order)
            clear_my_cart(token)

            self.send_order_email(
                token=token,
                user_id=user_id,
                order_id=order.id,
                total_price=total_price,
                items=order_items_response
            )

            return {
                "message": "Заказ успешно создан",
                "order": {
                    "id": order.id,
                    "user_id": order.user_id,
                    "status": order.status,
                    "total_price": order.total_price,
                    "created_at": str(order.created_at),
                    "items": order_items_response
                }
            }, 201

        except Exception as e:
            db.rollback()
            return {"detail": "Ошибка при создании заказа", "error": str(e)}, 500
    # ---Возвращает историю заказов пользователя с товарами и скидками
    def get_my_orders(self, db, user_id):
        orders = db.query(Order).filter(Order.user_id == user_id).all()
        result = []

        for order in orders:
            order_items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
            items = []

            for order_item in order_items:
                product, product_status = get_product(order_item.product_id)
                product_name = None
                article = None

                if product_status == 200 and product is not None:
                    product_name = product.get("name")
                    article = product.get("article")

                items.append({
                    "product_id": order_item.product_id,
                    "name": product_name,
                    "article": article,
                    "quantity": order_item.quantity,
                    "price": order_item.price,
                    "discount_percent": order_item.discount_percent,
                    "final_price": order_item.final_price,
                    "subtotal": order_item.final_price
                })

            result.append({
                "id": order.id,
                "status": order.status,
                "total_price": order.total_price,
                "created_at": str(order.created_at),
                "items": items
            })

        return result, 200
    # ---Админский метод: все заказы с пагинацией, отсортированные по сумме (по убыванию)
    def get_all_orders_admin(self, db, skip=0, limit=10):
        orders = (
            db.query(Order)
            .order_by(Order.total_price.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return [
            {
                "id": order.id,
                "user_id": order.user_id,
                "status": order.status,
                "total_price": order.total_price,
                "created_at": str(order.created_at)
            }
            for order in orders
        ], 200

    # ---Админский метод: общее количество заказов
    def get_orders_count_admin(self, db):
        count = db.query(Order).count()
        return {"orders_count": count}, 200

    # ---Админский метод: сумма всех заказов за последние 30 дней
    def get_last_month_orders_sum_admin(self, db):
        date_from = datetime.utcnow() - timedelta(days=30)
        orders = db.query(Order).filter(Order.created_at >= date_from).all()
        total_sum = sum(order.total_price for order in orders)
        return {
            "period": "last_30_days",
            "orders_count": len(orders),
            "total_sum": total_sum
        }, 200

    # ---Админский метод: список заказов за последние 30 дней
    def get_last_month_orders_admin(self, db, skip=0, limit=10):
        date_from = datetime.utcnow() - timedelta(days=30)
        orders = (
            db.query(Order)
            .filter(Order.created_at >= date_from)
            .order_by(Order.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return [
            {
                "id": order.id,
                "user_id": order.user_id,
                "status": order.status,
                "total_price": order.total_price,
                "created_at": str(order.created_at)
            }
            for order in orders
        ], 200
    # ---Админский метод: детальная информация о заказе со списком товаров
    def get_order_items_by_order_id_admin(self, db, order_id):
        order = db.query(Order).filter(Order.id == order_id).first()
        if order is None:
            return {"detail": "Заказ не найден"}, 404

        order_items = db.query(OrderItem).filter(OrderItem.order_id == order_id).all()
        result = []

        for order_item in order_items:
            product, product_status = get_product(order_item.product_id)
            product_name = None
            article = None

            if product_status == 200 and product is not None:
                product_name = product.get("name")
                article = product.get("article")

            result.append({
                "id": order_item.id,
                "order_id": order_item.order_id,
                "product_id": order_item.product_id,
                "product_name": product_name,
                "article": article,
                "quantity": order_item.quantity,
                "price": order_item.price,
                "discount_percent": order_item.discount_percent,
                "final_price": order_item.final_price,
                "subtotal": order_item.final_price
            })

        return {
            "order": {
                "id": order.id,
                "user_id": order.user_id,
                "status": order.status,
                "total_price": order.total_price,
                "created_at": str(order.created_at)
            },
            "items": result
        }, 200