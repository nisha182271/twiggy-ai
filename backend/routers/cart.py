
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.cart import (
    get_cart,
    add_to_cart,
    update_cart_item,
    remove_cart_item,
    clear_cart,
)

router = APIRouter(prefix="/cart", tags=["Shopping Cart"])


class AddCartItemRequest(BaseModel):
    food_id: str
    quantity: int = Field(default=1, gt=0)


@router.get("/{session_id}")
def view_cart(
    session_id: str,
    db: Session = Depends(get_db),
):
    return get_cart(db, session_id)


@router.post("/{session_id}/items")
def add_cart_item(
    session_id: str,
    request: AddCartItemRequest,
    db: Session = Depends(get_db),
):
    return add_to_cart(
        db=db,
        session_id=session_id,
        food_id=request.food_id,
        quantity=request.quantity,
    )

@router.patch("/{session_id}/items/{food_id}")
def update_cart_item_quantity(
    session_id: str,
    food_id: str,
    request: AddCartItemRequest,
    db: Session = Depends(get_db),
):
    return update_cart_item(
        db=db,
        session_id=session_id,
        food_id=food_id,
        quantity=request.quantity,
    )

@router.delete("/{session_id}/items/{food_id}")
def delete_cart_item(
    session_id: str,
    food_id: str,
    db: Session = Depends(get_db),
):
    return remove_cart_item(
        db=db,
        session_id=session_id,
        food_id=food_id,
    )

@router.delete("/{session_id}")
def delete_entire_cart(
    session_id: str,
    db: Session = Depends(get_db),
):
    return clear_cart(
        db=db,
        session_id=session_id,
    )
