
from fastapi import FastAPI

from app.products import router as product_router
from app.orders import router as order_router
from app.customers import router as customer_router
from app.cart import router as cart_router
from app.auth import router as auth_router

from app.database import engine, Base
from app import models

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Ecommerce and Order Management System",
    description="An online shopping and order management platform",
    version="1.0.0"
)

# Register API routers
app.include_router(product_router)
app.include_router(order_router)
app.include_router(customer_router)
app.include_router(cart_router)
app.include_router(auth_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Ecommerce and Order Management System",
        "status": "Application is running successfully"
    }
