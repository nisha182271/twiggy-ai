
from mcp.server import MCPServer
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend.models.restaurant import Restaurant
from backend.models.food import Food


server = MCPServer(
    name="twiggy-ai",
    version="1.0.0",
)


@server.tool(
    description="Search restaurants by city and open or closed status."
)
def search_restaurants(
    city: str | None = None,
    is_open: bool | None = None,
) -> dict:
    db: Session = SessionLocal()

    try:
        query = db.query(Restaurant)

        if city:
            query = query.filter(
                Restaurant.city.ilike(city.strip())
            )

        if is_open is not None:
            query = query.filter(
                Restaurant.is_open == is_open
            )

        restaurants = query.order_by(Restaurant.name).limit(50).all()

        return {
            "count": len(restaurants),
            "restaurants": [
                {
                    "id": r.id,
                    "name": r.name,
                    "city": r.city,
                    "cuisine": r.cuisine,
                    "rating": r.rating,
                    "is_open": r.is_open,
                    "price_band": r.price_band,
                }
                for r in restaurants
            ],
        }

    finally:
        db.close()



@server.tool(
    description=(
        "Search food dishes by name, city, food type, price, "
        "Jain preference, spice level and excluded allergens. "
        "Only searches open restaurants."
    )
)
def search_food(
    q: str,
    city: str | None = None,
    veg_type: str | None = None,
    max_price: float | None = None,
    jain_friendly: bool | None = None,
    max_spice_level: int | None = None,
    exclude_allergens: list[str] | None = None,
) -> dict:
    db: Session = SessionLocal()

    try:
        if not q or not q.strip():
            return {"error": "Search query cannot be empty."}

        query = (
            db.query(Food, Restaurant)
            .join(Restaurant, Food.restaurant_id == Restaurant.id)
            .filter(
                Food.name.ilike(f"%{q.strip()}%"),
                Restaurant.is_open.is_(True),
            )
        )

        if city:
            query = query.filter(
                Restaurant.city.ilike(city.strip())
            )

        if veg_type:
            normalized_type = veg_type.strip().lower()

            if normalized_type not in {"veg", "nonveg", "egg"}:
                return {
                    "error": "veg_type must be veg, nonveg, or egg"
                }

            query = query.filter(
                Food.veg_type == normalized_type
            )

        if max_price is not None:
            if max_price <= 0:
                return {"error": "max_price must be greater than zero"}

            query = query.filter(Food.price <= max_price)

        if jain_friendly is not None:
            query = query.filter(
                Food.jain_friendly == jain_friendly
            )

        if max_spice_level is not None:
            if not 0 <= max_spice_level <= 5:
                return {
                    "error": "max_spice_level must be between 0 and 5"
                }

            query = query.filter(
                Food.spice_level <= max_spice_level
            )

        excluded = {
            item.strip().lower()
            for item in (exclude_allergens or [])
            if item.strip()
        }

        results = query.order_by(Food.rating.desc()).limit(200).all()

        if excluded:
            results = [
                (food, restaurant)
                for food, restaurant in results
                if not excluded.intersection(
                    allergen.lower()
                    for allergen in (food.allergens or [])
                )
            ]

        results = results[:50]

        return {
            "count": len(results),
            "results": [
                {
                    "food_id": food.id,
                    "food_name": food.name,
                    "veg_type": food.veg_type,
                    "jain_friendly": food.jain_friendly,
                    "spice_level": food.spice_level,
                    "allergens": food.allergens or [],
                    "price": food.price,
                    "rating": food.rating,
                    "restaurant_id": restaurant.id,
                    "restaurant_name": restaurant.name,
                    "city": restaurant.city,
                }
                for food, restaurant in results
            ],
        }

    finally:
        db.close()


if __name__ == "__main__":
    server.run(transport="stdio")
