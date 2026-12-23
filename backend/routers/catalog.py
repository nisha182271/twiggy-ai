
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from backend.services.recommendation import recommend_foods

from backend.database import get_db
from backend.models.restaurant import Restaurant
from backend.models.food import Food


router = APIRouter(prefix="/catalog", tags=["Restaurant & Food Catalog"])


def restaurant_data(restaurant):
    return {
        "id": restaurant.id,
        "name": restaurant.name,
        "city": restaurant.city,
        "cuisine": restaurant.cuisine,
        "description": restaurant.description,
        "rating": restaurant.rating,
        "is_open": restaurant.is_open,
        "price_band": restaurant.price_band,
    }


def food_data(food):
    return {
        "id": food.id,
        "restaurant_id": food.restaurant_id,
        "name": food.name,
        "veg_type": food.veg_type,
        "jain_friendly": food.jain_friendly,
        "spice_level": food.spice_level,
        "allergens": food.allergens,
        "price": food.price,
        "prep_minutes": food.prep_minutes,
        "rating": food.rating,
    }


@router.get("/restaurants")
def list_restaurants(
    city: str | None = None,
    is_open: bool | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Restaurant)

    if city:
        query = query.filter(Restaurant.city.ilike(city.strip()))

    if is_open is not None:
        query = query.filter(Restaurant.is_open == is_open)

    restaurants = query.order_by(Restaurant.name).all()

    return {
        "count": len(restaurants),
        "restaurants": [restaurant_data(r) for r in restaurants],
    }


@router.get("/restaurants/{restaurant_id}")
def get_restaurant(
    restaurant_id: str,
    db: Session = Depends(get_db),
):
    restaurant = db.get(Restaurant, restaurant_id)

    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    return restaurant_data(restaurant)


@router.get("/restaurants/{restaurant_id}/menu")
def get_menu(
    restaurant_id: str,
    veg_type: str | None = None,
    jain_friendly: bool | None = None,
    max_price: float | None = Query(default=None, gt=0),
    search: str | None = None,
    db: Session = Depends(get_db),
):
    restaurant = db.get(Restaurant, restaurant_id)

    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    query = db.query(Food).filter(Food.restaurant_id == restaurant_id)

    if veg_type:
        normalized_type = veg_type.strip().lower()

        if normalized_type not in {"veg", "nonveg", "egg"}:
            raise HTTPException(
                status_code=400,
                detail="veg_type must be veg, nonveg, or egg",
            )

        query = query.filter(Food.veg_type == normalized_type)

    if jain_friendly is not None:
        query = query.filter(Food.jain_friendly == jain_friendly)

    if max_price is not None:
        query = query.filter(Food.price <= max_price)

    if search:
        query = query.filter(Food.name.ilike(f"%{search.strip()}%"))

    dishes = query.order_by(Food.name).all()

    return {
        "restaurant": restaurant_data(restaurant),
        "count": len(dishes),
        "menu": [food_data(dish) for dish in dishes],
    }


@router.get("/foods/search")
def search_foods(
    q: str = Query(min_length=1),
    city: str | None = None,
    veg_type: str | None = None,
    max_price: float | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Food, Restaurant)
        .join(Restaurant, Food.restaurant_id == Restaurant.id)
        .filter(Food.name.ilike(f"%{q.strip()}%"))
    )

    if city:
        query = query.filter(Restaurant.city.ilike(city.strip()))

    if veg_type:
        normalized_type = veg_type.strip().lower()

        if normalized_type not in {"veg", "nonveg", "egg"}:
            raise HTTPException(
                status_code=400,
                detail="veg_type must be veg, nonveg, or egg",
            )

        query = query.filter(Food.veg_type == normalized_type)

    if max_price is not None:
        query = query.filter(Food.price <= max_price)

    results = query.order_by(Food.rating.desc()).all()

    return {
        "count": len(results),
        "results": [
            {
                "dish": food_data(food),
                "restaurant": restaurant_data(restaurant),
            }
            for food, restaurant in results
        ],
    }

@router.get("/foods/recommend")
def get_recommendations(
    city: str | None = None,
    veg_type: str | None = None,
    jain_friendly: bool | None = None,
    max_price: float | None = Query(default=None, gt=0),
    max_spice_level: int | None = Query(default=None, ge=1, le=5),
    exclude_allergens: str | None = None,
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    if veg_type:
        veg_type = veg_type.strip().lower()

        if veg_type not in {"veg", "nonveg", "egg"}:
            raise HTTPException(
                status_code=400,
                detail="veg_type must be veg, nonveg, or egg",
            )

    excluded = [
        item.strip().lower()
        for item in (exclude_allergens or "").split(",")
        if item.strip()
    ]

    results = recommend_foods(
        db=db,
        city=city,
        veg_type=veg_type,
        jain_friendly=jain_friendly,
        max_price=max_price,
        max_spice_level=max_spice_level,
        exclude_allergens=excluded,
        limit=limit,
    )

    return {
        "count": len(results),
        "recommendations": [
            {
                "dish": food_data(food),
                "restaurant": restaurant_data(restaurant),
            }
            for food, restaurant in results
        ],
    }
