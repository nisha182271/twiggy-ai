
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def create_test_cart(quantity=1):
    session_id = f"pytest_order_{uuid4().hex[:10]}"

    response = client.post(
        f"/cart/{session_id}/items",
        json={"food_id": "D0001", "quantity": quantity},
    )

    assert response.status_code == 200
    return session_id


def test_create_and_confirm_order():
    session_id = create_test_cart()

    response = client.post(f"/orders/{session_id}")

    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "awaiting_confirmation"
    assert data["total_amount"] > 0
    assert data["requires_reconfirmation"] is False

    order_id = data["order_id"]

    confirm_response = client.post(
        f"/orders/{order_id}/confirm",
        json={"additional_confirmation": False},
    )

    assert confirm_response.status_code == 200
    assert confirm_response.json()["status"] == "confirmed"


def test_cancel_order():
    session_id = create_test_cart()

    response = client.post(f"/orders/{session_id}")
    assert response.status_code == 200

    order_id = response.json()["order_id"]

    cancel_response = client.post(
        f"/orders/{order_id}/cancel"
    )

    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] == "cancelled"


def test_order_history():
    session_id = create_test_cart()

    response = client.post(f"/orders/{session_id}")
    assert response.status_code == 200

    history_response = client.get(
        f"/orders/{session_id}/history"
    )

    assert history_response.status_code == 200

    data = history_response.json()
    assert data["total_orders"] >= 1
    assert len(data["orders"]) >= 1


def test_large_order_requires_additional_confirmation():
    session_id = create_test_cart(quantity=6)

    response = client.post(f"/orders/{session_id}")

    assert response.status_code == 200
    data = response.json()

    assert data["requires_reconfirmation"] is True
    order_id = data["order_id"]

    rejected_response = client.post(
        f"/orders/{order_id}/confirm",
        json={"additional_confirmation": False},
    )

    assert rejected_response.status_code == 400

    confirmed_response = client.post(
        f"/orders/{order_id}/confirm",
        json={"additional_confirmation": True},
    )

    assert confirmed_response.status_code == 200
    assert confirmed_response.json()["status"] == "confirmed"


def test_empty_cart_cannot_create_order():
    session_id = f"pytest_empty_{uuid4().hex[:10]}"

    response = client.post(f"/orders/{session_id}")

    assert response.status_code == 400