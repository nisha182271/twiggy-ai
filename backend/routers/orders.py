
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.orders import (
    create_order,
    confirm_order,
    cancel_order,
    get_order_history,
)

router = APIRouter(
    prefix="/orders",
    tags=["Order Management"],
)


class OrderConfirmationRequest(BaseModel):
    additional_confirmation: bool = False


@router.post("/{session_id}")
def place_order(
    session_id: str,
    db: Session = Depends(get_db),
):
    return create_order(db, session_id)


@router.post("/{order_id}/confirm")
def confirm_customer_order(
    order_id: int,
    request: OrderConfirmationRequest,
    db: Session = Depends(get_db),
):
    return confirm_order(
        db=db,
        order_id=order_id,
        additional_confirmation=request.additional_confirmation,
    )


@router.post("/{order_id}/cancel")
def cancel_customer_order(
    order_id: int,
    db: Session = Depends(get_db),
):
    return cancel_order(db, order_id)
@router.get("/{session_id}/history")
def order_history(
    session_id: str,
    db: Session = Depends(get_db),
):
    return get_order_history(db, session_id)