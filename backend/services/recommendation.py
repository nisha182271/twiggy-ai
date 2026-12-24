
from backend.models.food import Food
from backend.models.restaurant import Restaurant


def recommend_foods(
    db,
    city=None,
    veg_type=None,
    jain_friendly=None,
    max_price=None,
    max_spice_level=None,
    exclude_allergens=None,
    dish_query=None,
    limit=10,
):
    query = (
        db.query(Food, Restaurant)
        .join(Restaurant, Food.restaurant_id == Restaurant.id)
        .filter(Restaurant.is_open.is_(True))
    )

    if city:
        query = query.filter(
            Restaurant.city.ilike(city.strip())
        )

    if veg_type:
        query = query.filter(
            Food.veg_type == veg_type.strip().lower()
        )

    if jain_friendly is not None:
        query = query.filter(
            Food.jain_friendly == jain_friendly
        )

    if max_price is not None:
        query = query.filter(Food.price <= max_price)

    if max_spice_level is not None:
        query = query.filter(
            Food.spice_level <= max_spice_level
        )

    if dish_query:
        query = query.filter(
            Food.name.ilike(f"%{dish_query.strip()}%")
        )

    excluded = {
        item.strip().lower()
        for item in (exclude_allergens or [])
        if item.strip()
    }

    results = query.all()

    if excluded:
        results = [
            (food, restaurant)
            for food, restaurant in results
            if not excluded.intersection(
                allergen.lower()
                for allergen in (food.allergens or [])
            )
        ]

    results.sort(
        key=lambda item: (
            item[0].rating or 0,
            item[1].rating or 0,
        ),
        reverse=True,
    )

    return results[:limit]
