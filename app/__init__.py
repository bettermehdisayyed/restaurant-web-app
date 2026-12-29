"""Restaurant web application - main application factory."""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(config_overrides=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)

    # Default configuration
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///restaurant.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if config_overrides:
        app.config.update(config_overrides)

    db.init_app(app)

    # Import models so they are registered with SQLAlchemy
    from app import models  # noqa: F401

    # Import and register blueprints/routes
    from app.routes import main_bp
    app.register_blueprint(main_bp)

    # Create database tables within app context
    with app.app_context():
        db.create_all()
        _seed_database()

    return app


def _seed_database():
    """Seed the database with initial menu items if empty."""
    from app.models import MenuItem, Category

    if Category.query.first() is None:
        categories = [
            Category(name="Appetizers", slug="appetizers", display_order=1),
            Category(name="Main Courses", slug="main-courses", display_order=2),
            Category(name="Desserts", slug="desserts", display_order=3),
            Category(name="Beverages", slug="beverages", display_order=4),
        ]
        db.session.add_all(categories)
        db.session.flush()

        menu_items = [
            MenuItem(
                name="Bruschetta",
                description="Grilled bread topped with fresh tomatoes, garlic, basil, and olive oil.",
                price=8.99,
                category_id=categories[0].id,
                is_vegetarian=True,
                display_order=1,
            ),
            MenuItem(
                name="Calamari",
                description="Crispy fried calamari served with marinara sauce and lemon wedges.",
                price=12.99,
                category_id=categories[0].id,
                display_order=2,
            ),
            MenuItem(
                name="Grilled Salmon",
                description="Atlantic salmon fillet with lemon-dill butter, served with seasonal vegetables.",
                price=24.99,
                category_id=categories[1].id,
                is_gluten_free=True,
                display_order=1,
            ),
            MenuItem(
                name="Ribeye Steak",
                description="12oz USDA Prime ribeye steak with garlic mashed potatoes and asparagus.",
                price=34.99,
                category_id=categories[1].id,
                display_order=2,
            ),
            MenuItem(
                name="Margherita Pizza",
                description="Wood-fired pizza with fresh mozzarella, tomato sauce, and basil.",
                price=16.99,
                category_id=categories[1].id,
                is_vegetarian=True,
                display_order=3,
            ),
            MenuItem(
                name="Tiramisu",
                description="Classic Italian dessert with espresso-soaked ladyfingers and mascarpone cream.",
                price=9.99,
                category_id=categories[2].id,
                is_vegetarian=True,
                display_order=1,
            ),
            MenuItem(
                name="Cheesecake",
                description="New York style cheesecake with berry compote.",
                price=8.99,
                category_id=categories[2].id,
                is_vegetarian=True,
                display_order=2,
            ),
            MenuItem(
                name="Sparkling Water",
                description="Premium sparkling water (500ml).",
                price=3.99,
                category_id=categories[3].id,
                is_vegetarian=True,
                is_gluten_free=True,
                display_order=1,
            ),
            MenuItem(
                name="Fresh Lemonade",
                description="House-made fresh lemonade with mint.",
                price=4.99,
                category_id=categories[3].id,
                is_vegetarian=True,
                is_gluten_free=True,
                display_order=2,
            ),
        ]
        db.session.add_all(menu_items)
        db.session.commit()
