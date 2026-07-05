from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime
from db import Base


class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)#------------Уникальный идентификатор заказа
    user_id = Column(Integer, nullable=False, index=True)#---------ID пользователя, оформившего заказ
    status = Column(String(50), nullable=False, default="new")#----Статус заказа: new, processing, shipped, delivered, cancelled
    total_price = Column(Float, nullable=False)#-------------------Общая сумма заказа с учётом скидок
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)#--Дата и время оформления