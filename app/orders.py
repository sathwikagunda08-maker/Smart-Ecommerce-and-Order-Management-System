
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import (
    Order,
    OrderItem,
    Product,
    Cart,
    CartItem,
    Customer,
    User
)
from app.schemas import OrderCreate, OrderResponse, CheckoutResponse
from app.auth import get_current_user, require_admin

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


# Database connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Get the customer linked to the logged-in user
def get_current_customer(
    current_user: User,
    db: Session
):
    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer profile not found"
        )

    return customer


# Verify customer ownership
def verify_customer_ownership(
    customer_id: int,
    current_user: User,
    db: Session
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access this customer's orders"
        )

    return customer


# Create order manually
@router.post("/", response_model=OrderResponse)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = get_current_customer(current_user, db)

    total_amount = 0
    order_items = []

    for item in order_data.items:

        product = db.query(Product).filter(
            Product.id == item.product_id
        ).first()

        if product is None:
            raise HTTPException(
                status_code=404,
                detail=f"Product {item.product_id} not found"
            )

        if item.quantity <= 0:
            raise HTTPException(
                status_code=400,
                detail="Quantity must be greater than zero"
            )

        if product.stock < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {product.name}"
            )

        total_amount += product.price * item.quantity

        order_items.append({
            "product": product,
            "quantity": item.quantity,
            "price": product.price
        })

    try:
        new_order = Order(
            customer_id=customer.id,
            customer_name=customer.name,
            total_amount=total_amount,
            status="Pending"
        )

        db.add(new_order)
        db.flush()

        for item in order_items:

            product = item["product"]
            product.stock -= item["quantity"]

            new_item = OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                quantity=item["quantity"],
                price=item["price"]
            )

            db.add(new_item)

        db.commit()
        db.refresh(new_order)

        return new_order

    except Exception:
        db.rollback()
        raise


# Checkout from shopping cart
@router.post(
    "/checkout/{customer_id}",
    response_model=CheckoutResponse
)
def checkout(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = verify_customer_ownership(
        customer_id,
        current_user,
        db
    )

    cart = db.query(Cart).filter(
        Cart.customer_id == customer_id
    ).first()

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Shopping cart not found"
        )

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not cart_items:
        raise HTTPException(
            status_code=400,
            detail="Shopping cart is empty"
        )

    total_amount = 0
    order_items_data = []

    for item in cart_items:

        product = db.query(Product).filter(
            Product.id == item.product_id
        ).first()

        if product is None:
            raise HTTPException(
                status_code=404,
                detail=f"Product {item.product_id} not found"
            )

        if item.quantity <= 0:
            raise HTTPException(
                status_code=400,
                detail="Quantity must be greater than zero"
            )

        if product.stock < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {product.name}"
            )

        item_total = product.price * item.quantity
        total_amount += item_total

        order_items_data.append({
            "product": product,
            "quantity": item.quantity,
            "price": product.price
        })

    try:
        new_order = Order(
            customer_id=customer.id,
            customer_name=customer.name,
            total_amount=total_amount,
            status="Pending"
        )

        db.add(new_order)
        db.flush()

        for item in order_items_data:

            product = item["product"]
            product.stock -= item["quantity"]

            new_item = OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                quantity=item["quantity"],
                price=item["price"]
            )

            db.add(new_item)

        # Clear cart after successful order creation
        for cart_item in cart_items:
            db.delete(cart_item)

        db.commit()
        db.refresh(new_order)

        return {
            "message": "Checkout successful",
            "order_id": new_order.id,
            "customer_id": customer.id,
            "total_amount": total_amount,
            "status": new_order.status
        }

    except Exception:
        db.rollback()
        raise


# Get all orders
# Admin: all orders
# Customer: only their own orders
@router.get("/", response_model=list[OrderResponse])
def get_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Order)

    if current_user.role != "admin":

        customer = get_current_customer(current_user, db)

        query = query.filter(
            Order.customer_id == customer.id
        )

    return query.all()


# Get order by ID
@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if current_user.role != "admin":

        customer = get_current_customer(current_user, db)

        if order.customer_id != customer.id:
            raise HTTPException(
                status_code=403,
                detail="You are not authorized to access this order"
            )

    return order


# Update order status (Admin only)
@router.put("/{order_id}/status")
def update_order_status(
    order_id: int,
    status: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    allowed_statuses = [
        "Pending",
        "Confirmed",
        "Shipped",
        "Delivered",
        "Cancelled"
    ]

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid order status"
        )

    order.status = status

    db.commit()
    db.refresh(order)

    return {
        "message": "Order status updated successfully",
        "order_id": order.id,
        "status": order.status
    }
