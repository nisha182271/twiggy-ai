
import json
from pathlib import Path

from backend.database import Base, engine, SessionLocal
from backend.models.restaurant import Restaurant
from backend.models.food import Food


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_ROOT / "data" / "raw" / "twiggy_genie_v1"


def load_json(filename):
    path = DATASET_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def validate_data(restaurants, dishes):
    restaurant_ids = [item["id"] for item in restaurants]
    dish_ids = [item["id"] for item in dishes]

    if len(restaurant_ids) != len(set(restaurant_ids)):
        raise ValueError("Duplicate restaurant IDs found.")

    if len(dish_ids) != len(set(dish_ids)):
        raise ValueError("Duplicate dish IDs found.")

    known_restaurants = set(restaurant_ids)

    for dish in dishes:
        if dish["restaurant_id"] not in known_restaurants:
            raise ValueError(
                f"Unknown restaurant for dish {dish['id']}"
            )

        if not isinstance(dish["allergens"], list):
            raise ValueError(
                f"Invalid allergen list for dish {dish['id']}"
            )


def import_data():
    print("Reading dataset...")

    restaurants = load_json("restaurants.json")
    dishes = load_json("dishes.json")

    validate_data(restaurants, dishes)

    print("Dataset validation successful.")
    print(f"Restaurants found: {len(restaurants)}")
    print(f"Dishes found: {len(dishes)}")

    # Create database tables if they do not exist.
    Base.metadata.create_all(bind=engine)

    print("Importing records...")

    # Replace existing restaurant and food dataset records.
    with SessionLocal.begin() as db:
        db.query(Food).delete(synchronize_session=False)
        db.query(Restaurant).delete(synchronize_session=False)

        db.add_all([
            Restaurant(**item)
            for item in restaurants
        ])

        db.flush()

        db.add_all([
            Food(**item)
            for item in dishes
        ])

    print("Import completed successfully!")

    with SessionLocal() as db:
        print("Restaurants in database:", db.query(Restaurant).count())
        print("Dishes in database:", db.query(Food).count())

        first_dish = db.get(Food, "D0001")
        if first_dish:
            print("Sample dish:", first_dish.id, first_dish.name)
            print("Restaurant ID:", first_dish.restaurant_id)

        db.close()


if __name__ == "__main__":
    import_data()
