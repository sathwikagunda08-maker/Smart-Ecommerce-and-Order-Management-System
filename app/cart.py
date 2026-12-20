
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Cart, CartItem, Customer, Product, User
from app.schemas import CartItemCreate
from app.auth import get_current_user

router = APIRouter(
    prefix="/cart",
    tags=["Shopping Cart"]
)


# Database connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Verify customer ownership
def get_owned_customer(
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
            detail="You are not authorized to access this customer's cart"
        )

    return customer


# Add product to cart
@router.post("/{customer_id}/items")
def add_to_cart(
    customer_id: int,
    item_data: CartItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = get_owned_customer(
        customer_id,
        current_user,
        db
    )

    product = db.query(Product).filter(
        Product.id == item_data.product_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    cart = db.query(Cart).filter(
        Cart.customer_id == customer.id
    ).first()

    if cart is None:
        cart = Cart(customer_id=customer.id)
        db.add(cart)
        db.flush()

    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.product_id == item_data.product_id
    ).first()

    new_quantity = item_data.quantity

    if cart_item:
        new_quantity += cart_item.quantity

    if product.stock < new_quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient product stock"
        )

    if cart_item:
        cart_item.quantity = new_quantity
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=product.id,
            quantity=new_quantity
        )
        db.add(cart_item)

    db.commit()
    db.refresh(cart_item)

    return {
        "message": "Product added to cart successfully",
        "cart_id": cart.id,
        "product_id": product.id,
        "quantity": cart_item.quantity
    }


# View cart
@router.get("/{customer_id}")
def view_cart(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = get_owned_customer(
        customer_id,
        current_user,
        db
    )

    cart = db.query(Cart).filter(
        Cart.customer_id == customer.id
    ).first()

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    total_amount = 0
    cart_items = []

    for item in items:
        product = db.query(Product).filter(
            Product.id == item.product_id
        ).first()

        if product:
            item_total = product.price * item.quantity
            total_amount += item_total

            cart_items.append({
                "product_id": product.id,
                "product_name": product.name,
                "price": product.price,
                "quantity": item.quantity,
                "item_total": item_total
            })

    return {
        "cart_id": cart.id,
        "customer_id": customer.id,
        "items": cart_items,
        "total_amount": total_amount
    }


# Update cart item quantity
@router.put("/{customer_id}/items/{item_id}")
def update_cart_item(
    customer_id: int,
    item_id: int,
    item_data: CartItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = get_owned_customer(
        customer_id,
        current_user,
        db
    )

    cart = db.query(Cart).filter(
        Cart.customer_id == customer.id
    ).first()

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    cart_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()

    if cart_item is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    product = db.query(Product).filter(
        Product.id == cart_item.product_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    if product.stock < item_data.quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient product stock"
        )

    cart_item.quantity = item_data.quantity

    db.commit()
    db.refresh(cart_item)

    return {
        "message": "Cart item quantity updated successfully",
        "item_id": cart_item.id,
        "quantity": cart_item.quantity
    }


# Remove item from cart
@router.delete("/{customer_id}/items/{item_id}")
def remove_cart_item(
    customer_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = get_owned_customer(
        customer_id,
        current_user,
        db
    )

    cart = db.query(Cart).filter(
        Cart.customer_id == customer.id
    ).first()

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    cart_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()

    if cart_item is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    db.delete(cart_item)
    db.commit()

    return {
        "message": "Product removed from cart successfully"
    }
