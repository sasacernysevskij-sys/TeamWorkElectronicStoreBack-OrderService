from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db import engine, Base

from models.order import Order
from models.order_item import OrderItem

from routes.order_routes import router as order_router


app = FastAPI(title="Order Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(order_router)


@app.get("/")
def home():
    return {"message": "Order Service работает!"}