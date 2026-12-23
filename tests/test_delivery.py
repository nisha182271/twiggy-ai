
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_delivery_estimate_success():
    response = client.post(
        "/delivery/estimate",
        json={
            "food_id": "D0001",
            "customer_lat": 12.9716,
            "customer_lng": 77.5946,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["food_id"] == "D0001"
    assert data["distance_km"] >= 0
    assert data["estimated_travel_minutes"] >= 0
    assert data["estimated_total_minutes"] >= 0
    assert "approximate" in data["message"].lower()


def test_delivery_invalid_food():
    response = client.post(
        "/delivery/estimate",
        json={
            "food_id": "INVALID",
            "customer_lat": 12.9716,
            "customer_lng": 77.5946,
        },
    )

    assert response.status_code == 404


def test_delivery_invalid_coordinates():
    response = client.post(
        "/delivery/estimate",
        json={
            "food_id": "D0001",
            "customer_lat": 100,
            "customer_lng": 77.5946,
        },
    )

    assert response.status_code == 422


def test_delivery_missing_fields():
    response = client.post(
        "/delivery/estimate",
        json={"food_id": "D0001"},
    )

    assert response.status_code == 422
