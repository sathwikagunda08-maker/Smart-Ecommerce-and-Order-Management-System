
from pydantic import BaseModel, Field, EmailStr
from typing import Optional


# Product schemas
class ProductCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    stock: int = Field(default=0, ge=0)


class ProductResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    stock: int

    class Config:
        from_attributes = True


# Order item schemas
class OrderItemCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    price: float

    class Config:
        from_attributes = True


# Order schemas
class OrderCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=100)
    items: list[OrderItemCreate] = Field(..., min_length=1)


class OrderResponse(BaseModel):
    id: int
    customer_name: str
    total_amount: float
    status: str

    class Config:
        from_attributes = True


# Customer schemas
class CustomerCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: Optional[str] = Field(default=None, max_length=15)
    address: Optional[str] = Field(default=None, max_length=300)


class CustomerResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None

    class Config:
        from_attributes = True


# Shopping cart schemas
class CartItemCreate(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(default=1, gt=0)


class CartItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int

    class Config:
        from_attributes = True


class CartResponse(BaseModel):
    id: int
    customer_id: int
    items: list[CartItemResponse] = []

    class Config:
        from_attributes = True


# Checkout response schema
class CheckoutResponse(BaseModel):
    message: str
    order_id: int
    customer_id: int
    total_amount: float
    status: str


# User registration schema
class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8)


# User response schema
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        from_attributes = True


# User login schema
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Login token response schema
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
