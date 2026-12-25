
from backend.models.food import Food
from backend.models.restaurant import Restaurant


def normalize_allergen(value):
    value = str(value).strip().lower()

    aliases = {
        "peanuts": "peanut",
        "groundnut": "peanut",
        "groundnuts": "peanut",
        "milk": "dairy",
        "lactose": "dairy",
        "soya": "soy",
        "eggs": "egg",
        "tree nuts": "tree_nut",
        "almond": "tree_nut",
        "cashew": "tree_nut",
        "walnut": "tree_nut",
        "prawn": "shellfish",
        "shrimp": "shellfish",
        "crab": "shellfish",
    }

    return aliases.get(value, value)


def recommend_foods(
    db,
    city=None,
    veg_type=None,
    jain_friendly=None,
    min_price = None,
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

    if min_price is not None:
        query = query.filter(Food.price >= min_price)

    if max_price is not None:
        query = query.filter(Food.price <= max_price)

    if max_spice_level is not None:
        query = query.filter(Food.spice_level <= max_spice_level)

    if dish_query:
        query = query.filter(
            Food.name.ilike(f"%{dish_query.strip()}%")
        )

    # Normalize excluded allergens before filtering.
    excluded = {
        normalize_allergen(item)
        for item in (exclude_allergens or [])
        if str(item).strip()
    }

    results = query.all()

    # Exclude dishes containing any matching allergen.
    if excluded:
        results = [
            (food, restaurant)
            for food, restaurant in results
            if not excluded.intersection(
                normalize_allergen(allergen)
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
