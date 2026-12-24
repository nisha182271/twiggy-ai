
import re
import json

from backend.database import SessionLocal
from backend.services.recommendation import recommend_foods
from mcp_server.client import run_mcp_tool


CITIES = [
    "Bengaluru",
    "Mumbai",
    "Delhi",
    "Hyderabad",
    "Chennai",
    "Pune",
]


def understand_request(message: str):
    text = message.lower().strip()

    preferences = {
        "city": None,
        "veg_type": None,
        "jain_friendly": None,
        "max_price": None,
        "max_spice_level": None,
        "exclude_allergens": [],
        "dish_query": None,
    }

    for city in CITIES:
        if city.lower() in text:
            preferences["city"] = city
            break

    if any(term in text for term in ["non veg", "non-veg", "nonvegetarian"]):
        preferences["veg_type"] = "nonveg"
    elif any(term in text for term in ["eggetarian", "eggitarian"]):
        preferences["veg_type"] = "egg"
    elif "vegan" in text:
        preferences["veg_type"] = "veg"
        preferences["exclude_allergens"].extend(["dairy", "egg"])
    elif any(term in text for term in ["vegetarian", "pure veg", "veg food"]):
        preferences["veg_type"] = "veg"

    if "jain" in text:
        preferences["jain_friendly"] = True

    price = re.search(
        r"(?:under|below|within|budget of|less than)\s*(?:₹|rs\.?|inr)?\s*(\d+)",
        text,
    )
    if price:
        preferences["max_price"] = float(price.group(1))

    if any(word in text for word in ["mild", "less spicy", "low spice", "not spicy"]):
        preferences["max_spice_level"] = 2
    elif "medium spicy" in text:
        preferences["max_spice_level"] = 3

    allergen_terms = {
        "peanut": ["peanut", "groundnut"],
        "gluten": ["gluten"],
        "dairy": ["dairy", "milk", "lactose"],
        "soy": ["soy", "soya"],
        "shellfish": ["shellfish", "prawn", "shrimp", "crab"],
        "egg": ["egg", "eggs"],
        "tree_nut": ["tree nut", "tree nuts", "almond", "cashew", "walnut"],
    }

    restriction_words = [
        "allergy", "allergic", "intolerant", "without",
        "no ", "avoid", "exclude", "can't eat",
        "cannot eat", "not eat",
    ]

    for allergen, terms in allergen_terms.items():
        for term in terms:
            if term in text:
                position = text.find(term)
                nearby_text = text[
                    max(0, position - 50):
                    position + len(term) + 50
                ]

                if any(word in nearby_text for word in restriction_words):
                    if allergen not in preferences["exclude_allergens"]:
                        preferences["exclude_allergens"].append(allergen)
                    break

    # Detect a specific dish request.
    dish_terms = [
        "dosa", "idli", "vada", "biryani", "pizza",
        "burger", "pasta", "paneer", "sandwich",
        "noodles", "momos", "thali", "chicken",
        "rice", "paratha", "roti", "cake",
    ]

    for dish in dish_terms:
        if dish in text:
            preferences["dish_query"] = dish
            break

    return preferences


#def chat_with_twiggy(message: str):
def chat_with_twiggy(message: str, session_id: str | None = None):

    preferences = understand_request(message)

    # Load saved customer preferences.
    if session_id:
        db = SessionLocal()
        try:
            from backend.models.customer_preferences import CustomerPreference

            saved = db.query(CustomerPreference).filter(
                CustomerPreference.session_id == session_id
            ).first()

            if saved:
                # Current search takes priority over saved defaults.
                preferences["city"] = (
                    preferences["city"] or saved.preferred_city
                )
                preferences["veg_type"] = (
                    preferences["veg_type"] or saved.veg_type
                )
                if preferences["jain_friendly"] is None:
                    preferences["jain_friendly"] = saved.jain_friendly

                if preferences["max_price"] is None:
                    preferences["max_price"] = saved.max_price

                if preferences["max_spice_level"] is None:
                    preferences["max_spice_level"] = saved.max_spice_level

                preferences["exclude_allergens"] = list(dict.fromkeys(
                    preferences["exclude_allergens"]
                    + (saved.exclude_allergens or [])
                ))
        finally:
            db.close()

    mcp_no_exact_matches = False
    if not preferences["city"]:
        return {
            "message": "Which city would you like food recommendations for?",
            "preferences": preferences,
            "recommendations": [],
        }

    # Use MCP when the user searches for a specific dish.
    if preferences["dish_query"]:
        try:
            result = run_mcp_tool(
                "search_food",
                {
                    "q": preferences["dish_query"],
                    "city": preferences["city"],
                    "veg_type": preferences["veg_type"],
                    "max_price": preferences["max_price"],
                    "jain_friendly": preferences["jain_friendly"],
                    "max_spice_level": preferences["max_spice_level"],
                    "exclude_allergens": preferences["exclude_allergens"],
                },
            )

            if result.is_error:
                raise RuntimeError("MCP food search failed")

            raw_text = result.content[0].text
            mcp_data = json.loads(raw_text)

            recommendations = [
                {
                    "dish_id": item["food_id"],
                    "dish_name": item["food_name"],
                    "restaurant": item["restaurant_name"],
                    "city": item["city"],
                    "veg_type": item["veg_type"],
                    "jain_friendly": item["jain_friendly"],
                    "spice_level": item["spice_level"],
                    "allergens": item["allergens"],
                    "price": item["price"],
                    "rating": item["rating"],
                }
                #or item in mcp_data.get("results", [])
                for item in mcp_data.get("results", [])[:10]
            ]

            if recommendations:
                return {
                    "message": f"MCP found {len(recommendations)} matching dishes.",
                    "search_source": "MCP",
                    "preferences": preferences,
                    "recommendations": recommendations,
                }

            print("MCP found no exact matches. Trying alternative recommendations.")
            mcp_no_exact_matches = True
        except Exception as error:
            print(f"MCP search failed: {error}")
            # Fall back to the existing recommendation engine.

    # Existing recommendation engine remains available.
    db = SessionLocal()

    try:
        results = recommend_foods(
            db=db,
            city=preferences["city"],
            veg_type=preferences["veg_type"],
            jain_friendly=preferences["jain_friendly"],
            max_price=preferences["max_price"],
            max_spice_level=preferences["max_spice_level"],
            exclude_allergens=preferences["exclude_allergens"],
            dish_query=preferences["dish_query"],
            limit=10,
        )

        used_fallback = False

        # If the requested dish is unavailable, find alternatives
        # while keeping every other user preference.
        if not results and preferences["dish_query"]:
            results = recommend_foods(
                db=db,
                city=preferences["city"],
                veg_type=preferences["veg_type"],
                jain_friendly=preferences["jain_friendly"],
                max_price=preferences["max_price"],
                max_spice_level=preferences["max_spice_level"],
                exclude_allergens=preferences["exclude_allergens"],
                dish_query=None,
                limit=10,
            )
            used_fallback = bool(results)

        recommendations = []

        for food, restaurant in results:
            recommendations.append({
                "dish_id": food.id,
                "dish_name": food.name,
                "restaurant": restaurant.name,
                "city": restaurant.city,
                "veg_type": food.veg_type,
                "jain_friendly": food.jain_friendly,
                "price": food.price,
                "rating": food.rating,
                "spice_level": food.spice_level,
                "allergens": food.allergens or [],
            })

        if used_fallback:
            message = (
                f"No {preferences['dish_query']} dishes matched all your "
                f"preferences. Here are {len(recommendations)} alternatives "
                f"that match your other preferences."
            )
        elif recommendations:
            message = f"I found {len(recommendations)} recommendations for you."
        else:
            message = (
                "I couldn't find matching dishes within those preferences. "
                "Please try increasing your budget or changing your filters."
            )

        return {
            "message": message,
            "search_source": "recommendation_engine",
            "preferences": preferences,
            "recommendations": recommendations,
        }
    finally:
        db.close()
