
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)

SESSION_ID = "pytest_cart_customer"
FOOD_ID = "D0001"


def test_add_item_to_cart():
    response = client.post(
        f"/cart/{SESSION_ID}/items",
        json={"food_id": FOOD_ID, "quantity": 2},
    )

    assert response.status_code == 200
    assert response.json()["items"]


def test_view_cart():
    response = client.get(f"/cart/{SESSION_ID}")

    assert response.status_code == 200
    assert response.json()["items"]


def test_update_cart_item():
    response = client.patch(
        f"/cart/{SESSION_ID}/items/{FOOD_ID}",
        json={"food_id": FOOD_ID, "quantity": 3},
    )

    assert response.status_code == 200


def test_remove_cart_item():
    response = client.delete(
        f"/cart/{SESSION_ID}/items/{FOOD_ID}"
    )

    assert response.status_code == 200


def test_clear_cart():
    response = client.delete(f"/cart/{SESSION_ID}")

    assert response.status_code == 200
