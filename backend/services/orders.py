
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models.cart import Cart
from backend.models.food import Food
from backend.models.restaurant import Restaurant
from backend.models.order import Order, OrderItem


def create_order(db: Session, session_id: str):
    cart = db.scalar(
        select(Cart).where(
            Cart.session_id == session_id,
            Cart.status == "active",
        )
    )

    if cart is None or not cart.items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty.",
        )

    order_items = []
    total_amount = 0.0
    restaurant_id = None

    for cart_item in cart.items:
        food = db.get(Food, cart_item.food_id)

        if food is None:
            raise HTTPException(
                status_code=404,
                detail=f"Food item {cart_item.food_id} not found.",
            )

        restaurant = db.get(Restaurant, food.restaurant_id)

        if restaurant is None or not restaurant.is_open:
            raise HTTPException(
                status_code=400,
                detail=f"Restaurant for {food.name} is currently closed.",
            )

        if restaurant_id is None:
            restaurant_id = food.restaurant_id
        elif restaurant_id != food.restaurant_id:
            raise HTTPException(
                status_code=400,
                detail="Your cart contains items from multiple restaurants.",
            )

        subtotal = round(food.price * cart_item.quantity, 2)
        total_amount += subtotal

        order_items.append({
            "food_id": food.id,
            "food_name": food.name,
            "quantity": cart_item.quantity,
            "unit_price": food.price,
            "subtotal": subtotal,
        })

    total_amount = round(total_amount, 2)

    order = Order(
        session_id=session_id,
        restaurant_id=restaurant_id,
        total_amount=total_amount,
        status="awaiting_confirmation",
        requires_reconfirmation=total_amount > 2000,
    )

    db.add(order)
    db.flush()

    for item in order_items:
        db.add(
            OrderItem(
                order_id=order.id,
                food_id=item["food_id"],
                food_name=item["food_name"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                subtotal=item["subtotal"],
            )
        )

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "session_id": order.session_id,
        "status": order.status,
        "items": order_items,
        "total_amount": order.total_amount,
        "requires_reconfirmation": order.requires_reconfirmation,
        "message": (
            "Order total exceeds ₹2,000. Additional customer confirmation is required."
            if order.requires_reconfirmation
            else "Please confirm your order before it is placed."
        ),
    }
def confirm_order(
    db: Session,
    order_id: int,
    additional_confirmation: bool = False,
):
    order = db.get(Order, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found.",
        )

    if order.status != "awaiting_confirmation":
        raise HTTPException(
            status_code=400,
            detail=f"Order cannot be confirmed because its status is {order.status}.",
        )

    if order.requires_reconfirmation and not additional_confirmation:
        raise HTTPException(
            status_code=400,
            detail="This order exceeds ₹2,000. Please provide additional confirmation.",
        )

    order.status = "confirmed"
    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "status": order.status,
        "total_amount": order.total_amount,
        "message": "Your order has been confirmed successfully.",
    }
def cancel_order(db: Session, order_id: int):
    order = db.get(Order, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found.",
        )

    if order.status != "awaiting_confirmation":
        raise HTTPException(
            status_code=400,
            detail="Only orders awaiting confirmation can be cancelled.",
        )

    order.status = "cancelled"
    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "status": order.status,
        "message": "Your order has been cancelled.",
    }

def get_order_history(db: Session, session_id: str):
    orders = db.scalars(
        select(Order)
        .where(Order.session_id == session_id)
        .order_by(Order.created_at.desc())
    ).all()

    return {
        "session_id": session_id,
        "total_orders": len(orders),
        "orders": [
            {
                "order_id": order.id,
                "restaurant_id": order.restaurant_id,
                "status": order.status,
                "total_amount": order.total_amount,
                "requires_reconfirmation": order.requires_reconfirmation,
                "created_at": order.created_at,
                "items": [
                    {
                        "food_id": item.food_id,
                        "food_name": item.food_name,
                        "quantity": item.quantity,
                        "unit_price": item.unit_price,
                        "subtotal": item.subtotal,
                    }
                    for item in order.items
                ],
            }
            for order in orders
        ],
    }
