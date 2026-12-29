"""Pytest suite for the restaurant web application."""

import pytest
from app import create_app


@pytest.fixture
def app():
    """Create a Flask app configured for testing with an in-memory SQLite database."""
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "SECRET_KEY": "test-secret-key",
        }
    )
    return app


@pytest.fixture
def client(app):
    """Create a test client for the app."""
    return app.test_client()


# --- Home page ---

def test_home_page(client):
    """Home page should load successfully."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"The Golden Spoon" in response.data


# --- Menu pages ---

def test_menu_page(client):
    """Menu page should load successfully."""
    response = client.get("/menu")
    assert response.status_code == 200
    assert b"Our Menu" in response.data


def test_category_menu_page(client):
    """A specific category menu page should load successfully."""
    response = client.get("/menu/appetizers")
    assert response.status_code == 200
    assert b"Appetizers" in response.data


def test_category_menu_404(client):
    """Unknown category slug should return 404."""
    response = client.get("/menu/nonexistent")
    assert response.status_code == 404


# --- API endpoint ---

def test_api_menu(client):
    """API menu endpoint should return JSON menu items."""
    response = client.get("/api/menu")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert data[0]["name"] == "Bruschetta"


# --- Reservation ---

def test_reservation_page(client):
    """Reservation page should load successfully."""
    response = client.get("/reservation")
    assert response.status_code == 200
    assert b"Reserve a Table" in response.data


def test_reservation_submit(client):
    """Submitting a valid reservation should create a record and redirect."""
    response = client.post(
        "/reservation",
        data={
            "customer_name": "John Doe",
            "email": "john@example.com",
            "phone": "5551234567",
            "party_size": "2",
            "reservation_date": "2026-12-31",
            "reservation_time": "19:00",
            "special_requests": "Window seat",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Reservation confirmed" in response.data


# --- Contact ---

def test_contact_page(client):
    """Contact page should load successfully."""
    response = client.get("/contact")
    assert response.status_code == 200
    assert b"Contact Us" in response.data


def test_contact_submit(client):
    """Submitting a valid contact message should flash success."""
    response = client.post(
        "/contact",
        data={
            "name": "Jane Smith",
            "email": "jane@example.com",
            "message": "Hello, I have a question.",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Thank you for your message" in response.data


def test_contact_submit_missing_fields(client):
    """Submitting a contact form with missing fields should flash an error."""
    response = client.post(
        "/contact",
        data={"name": "", "email": "", "message": ""},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"All fields are required" in response.data


# --- About ---

def test_about_page(client):
    """About page should load successfully."""
    response = client.get("/about")
    assert response.status_code == 200
    assert b"About Us" in response.data


# --- Order API ---

def test_order_place(client):
    """Placing a valid order should return 201 with order id."""
    response = client.post(
        "/order",
        json={
            "customer_name": "Order Tester",
            "email": "order@example.com",
            "phone": "5550001111",
            "items": [{"id": 1, "name": "Bruschetta", "price": 8.99, "quantity": 1}],
            "total": 8.99,
        },
    )
    assert response.status_code == 201
    data = response.get_json()
    assert data["message"] == "Order placed successfully"
    assert "order_id" in data


def test_order_place_missing_fields(client):
    """Placing an order with missing fields should return 400."""
    response = client.post(
        "/order",
        json={"customer_name": "Tester"},
    )
    assert response.status_code == 400
