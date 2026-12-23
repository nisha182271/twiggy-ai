
import math


def calculate_distance_km(
    restaurant_lat: float,
    restaurant_lng: float,
    customer_lat: float,
    customer_lng: float,
) -> float:
    """Calculate straight-line distance using the Haversine formula."""

    earth_radius_km = 6371

    lat1 = math.radians(restaurant_lat)
    lat2 = math.radians(customer_lat)

    lat_difference = math.radians(customer_lat - restaurant_lat)
    lng_difference = math.radians(customer_lng - restaurant_lng)

    a = (
        math.sin(lat_difference / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(lng_difference / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return round(earth_radius_km * c, 2)


def estimate_delivery_time(
    prep_minutes: int,
    distance_km: float,
    average_speed_kmph: float = 20,
) -> dict:
    """Estimate delivery time using preparation and travel time."""

    if prep_minutes < 0:
        raise ValueError("Preparation time cannot be negative.")

    if distance_km < 0:
        raise ValueError("Distance cannot be negative.")

    if average_speed_kmph <= 0:
        raise ValueError("Average speed must be greater than zero.")

    travel_minutes = math.ceil(
        (distance_km / average_speed_kmph) * 60
    )

    total_minutes = prep_minutes + travel_minutes

    return {
        "preparation_minutes": prep_minutes,
        "distance_km": distance_km,
        "estimated_travel_minutes": travel_minutes,
        "estimated_total_minutes": total_minutes,
        "estimate_type": "Approximate estimate",
    }
