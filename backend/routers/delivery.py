
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.food import Food
from backend.models.restaurant import Restaurant
from backend.services.delivery import (
    calculate_distance_km,
    estimate_delivery_time,
)

router = APIRouter(
    prefix="/delivery",
    tags=["Delivery Estimation"],
)


class DeliveryEstimateRequest(BaseModel):
    food_id: str
    customer_lat: float = Field(ge=-90, le=90)
    customer_lng: float = Field(ge=-180, le=180)


@router.post("/estimate")
def get_delivery_estimate(
    request: DeliveryEstimateRequest,
    db: Session = Depends(get_db),
):
    food = db.query(Food).filter(
        Food.id == request.food_id
    ).first()

    if not food:
        raise HTTPException(
            status_code=404,
            detail="Food item not found.",
        )

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == food.restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found.",
        )

    if not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="This restaurant is currently closed.",
        )

    distance = calculate_distance_km(
        restaurant.lat,
        restaurant.lng,
        request.customer_lat,
        request.customer_lng,
    )

    estimate = estimate_delivery_time(
        prep_minutes=food.prep_minutes,
        distance_km=distance,
    )

    return {
        "food_id": food.id,
        "food_name": food.name,
        "restaurant_id": restaurant.id,
        "restaurant_name": restaurant.name,
        **estimate,
        "message": "This is an approximate delivery estimate, not a guaranteed arrival time.",
    }
