
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_restaurant_catalog():
    response = client.get("/catalog/restaurants")
    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, dict)
    assert "count" in data
    assert "restaurants" in data
    assert data["count"] == len(data["restaurants"])
    assert len(data["restaurants"]) > 0

def test_food_search():
    response = client.get(
        "/catalog/foods/search",
        params={"q": "dosa", "city": "Bengaluru"},
    )
    assert response.status_code == 200


def test_chat_requires_message():
    response = client.post("/chat/", json={})
    assert response.status_code == 422
