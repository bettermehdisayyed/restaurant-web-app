"""Database models for the restaurant web application."""

from datetime import datetime, timezone
from app import db


class Category(db.Model):
    """Menu category (e.g. Appetizers, Main Courses)."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    slug = db.Column(db.String(100), nullable=False, unique=True)
    display_order = db.Column(db.Integer, default=0)

    menu_items = db.relationship("MenuItem", backref="category", lazy=True, cascade="all, delete-orphan")

    def __repr__(self):  # pragma: no cover - simple repr
        return f"<Category {self.name}>"


class MenuItem(db.Model):
    """A single menu item."""

    __tablename__ = "menu_items"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    is_vegetarian = db.Column(db.Boolean, default=False)
    is_gluten_free = db.Column(db.Boolean, default=False)
    display_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):  # pragma: no cover - simple repr
        return f"<MenuItem {self.name}>"

    def to_dict(self):
        """Return a dictionary representation for JSON responses."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "category_id": self.category_id,
            "category": self.category.name if self.category else None,
            "is_vegetarian": self.is_vegetarian,
            "is_gluten_free": self.is_gluten_free,
            "display_order": self.display_order,
        }


class Reservation(db.Model):
    """A table reservation."""

    __tablename__ = "reservations"

    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    party_size = db.Column(db.Integer, nullable=False)
    reservation_date = db.Column(db.Date, nullable=False)
    reservation_time = db.Column(db.Time, nullable=False)
    special_requests = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default="confirmed")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):  # pragma: no cover - simple repr
        return f"<Reservation {self.customer_name} on {self.reservation_date}>"

    def to_dict(self):
        """Return a dictionary representation for JSON responses."""
        return {
            "id": self.id,
            "customer_name": self.customer_name,
            "email": self.email,
            "phone": self.phone,
            "party_size": self.party_size,
            "reservation_date": self.reservation_date.isoformat() if self.reservation_date else None,
            "reservation_time": self.reservation_time.isoformat() if self.reservation_time else None,
            "special_requests": self.special_requests,
            "status": self.status,
        }


class Order(db.Model):
    """A food order."""

    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    items = db.Column(db.Text, nullable=False)  # JSON string of ordered items
    total = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="pending")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):  # pragma: no cover - simple repr
        return f"<Order {self.id} for {self.customer_name}>"

    def to_dict(self):
        """Return a dictionary representation for JSON responses."""
        return {
            "id": self.id,
            "customer_name": self.customer_name,
            "email": self.email,
            "phone": self.phone,
            "items": self.items,
            "total": self.total,
            "status": self.status,
        }
