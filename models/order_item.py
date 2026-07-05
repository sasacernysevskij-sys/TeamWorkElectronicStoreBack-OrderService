from sqlalchemy import Column, Integer, Float, ForeignKey
from db import Base


class OrderItem(Base):
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)#-------------------Уникальный идентификатор записи
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)#--ID заказа
    product_id = Column(Integer, nullable=False, index=True)#-------------ID товара
    quantity = Column(Integer, nullable=False)#---------------------------Количество товара в заказе
    price = Column(Float, nullable=False)#--------------------------------Цена товара на момент заказа (без скидки)
    discount_percent = Column(Integer, nullable=False, default=0)#--------Процент скидки на момент заказа
    final_price = Column(Float, nullable=False)#--------------------------Цена со скидкой × количество