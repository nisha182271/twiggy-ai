
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models.cart import Cart, CartItem
from backend.models.food import Food
from backend.models.restaurant import Restaurant


def get_or_create_cart(db: Session, session_id: str):
    cart = db.scalar(
        select(Cart).where(
            Cart.session_id == session_id,
            Cart.status == "active",
        )
    )

    if cart is None:
        cart = Cart(session_id=session_id, status="active")
        db.add(cart)
        db.commit()
        db.refresh(cart)

    return cart


def get_cart(db: Session, session_id: str):
    cart = get_or_create_cart(db, session_id)

    items = []
    total = 0.0

    for item in cart.items:
        food = db.get(Food, item.food_id)

        if food is None:
            continue

        restaurant = db.get(Restaurant, food.restaurant_id)

        subtotal = round(food.price * item.quantity, 2)
        total += subtotal

        items.append({
            "food_id": food.id,
            "dish_name": food.name,
            "restaurant": restaurant.name if restaurant else None,
            "quantity": item.quantity,
            "unit_price": food.price,
            "subtotal": subtotal,
        })

    return {
        "cart_id": cart.id,
        "session_id": cart.session_id,
        "items": items,
        "total_items": sum(item["quantity"] for item in items),
        "total_amount": round(total, 2),
    }


def add_to_cart(
    db: Session,
    session_id: str,
    food_id: str,
    quantity: int = 1,
):
    if quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than zero.",
        )

    food = db.get(Food, food_id)

    if food is None:
        raise HTTPException(
            status_code=404,
            detail="Food item not found.",
        )

    restaurant = db.get(Restaurant, food.restaurant_id)

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found.",
        )

    if not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="This restaurant is currently closed.",
        )

    cart = get_or_create_cart(db, session_id)

    # Prevent mixing dishes from different restaurants.
    for item in cart.items:
        existing_food = db.get(Food, item.food_id)

        if (
            existing_food
            and existing_food.restaurant_id != food.restaurant_id
        ):
            raise HTTPException(
                status_code=409,
                detail="Your cart contains items from another restaurant. Clear your cart before switching restaurants.",
            )

    existing_item = db.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.food_id == food_id,
        )
    )

    if existing_item:
        existing_item.quantity += quantity
    else:
        db.add(
            CartItem(
                cart_id=cart.id,
                food_id=food_id,
                quantity=quantity,
            )
        )

    db.commit()

    return get_cart(db, session_id)

def update_cart_item(
    db: Session,
    session_id: str,
    food_id: str,
    quantity: int,
):
    if quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than zero.",
        )

    cart = db.scalar(
        select(Cart).where(
            Cart.session_id == session_id,
            Cart.status == "active",
        )
    )

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Active cart not found.",
        )

    item = db.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.food_id == food_id,
        )
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Item not found in cart.",
        )

    item.quantity = quantity
    db.commit()

    return get_cart(db, session_id)

def remove_cart_item(
    db: Session,
    session_id: str,
    food_id: str,
):
    cart = db.scalar(
        select(Cart).where(
            Cart.session_id == session_id,
            Cart.status == "active",
        )
    )

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Active cart not found.",
        )

    item = db.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.food_id == food_id,
        )
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Item not found in cart.",
        )

    db.delete(item)
    db.commit()

    return get_cart(db, session_id)

def clear_cart(db: Session, session_id: str):
    cart = db.scalar(
        select(Cart).where(
            Cart.session_id == session_id,
            Cart.status == "active",
        )
    )

    if cart is None:
        raise HTTPException(
            status_code=404,
            detail="Active cart not found.",
        )

    for item in list(cart.items):
        db.delete(item)

    db.commit()

    return get_cart(db, session_id)
