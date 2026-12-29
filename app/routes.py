"""Routes and views for the restaurant web application."""

import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import db
from app.models import Category, MenuItem, Reservation, Order

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Home page with featured items and restaurant info."""
    categories = Category.query.order_by(Category.display_order).all()
    featured = MenuItem.query.limit(6).all()
    return render_template("index.html", categories=categories, featured=featured)


@main_bp.route("/menu")
def menu():
    """Full menu page grouped by category."""
    categories = (
        Category.query.order_by(Category.display_order).all()
    )
    return render_template("menu.html", categories=categories)


@main_bp.route("/menu/<slug>")
def category_menu(slug):
    """Menu items for a specific category."""
    category = Category.query.filter_by(slug=slug).first_or_404()
    items = (
        MenuItem.query.filter_by(category_id=category.id)
        .order_by(MenuItem.display_order)
        .all()
    )
    return render_template("category_menu.html", category=category, items=items)


@main_bp.route("/api/menu")
def api_menu():
    """JSON endpoint returning all menu items."""
    items = MenuItem.query.order_by(MenuItem.display_order).all()
    return jsonify([item.to_dict() for item in items])


@main_bp.route("/reservation", methods=["GET", "POST"])
def reservation():
    """Reservation form page and submission handler."""
    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        party_size = request.form.get("party_size", type=int)
        reservation_date = request.form.get("reservation_date", "").strip()
        reservation_time = request.form.get("reservation_time", "").strip()
        special_requests = request.form.get("special_requests", "").strip() or None

        # Basic validation
        errors = []
        if not customer_name:
            errors.append("Customer name is required.")
        if not email:
            errors.append("Email is required.")
        if not phone:
            errors.append("Phone is required.")
        if not party_size or party_size < 1:
            errors.append("Party size must be at least 1.")
        if not reservation_date:
            errors.append("Reservation date is required.")
        if not reservation_time:
            errors.append("Reservation time is required.")

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("reservation.html")

        from datetime import datetime

        try:
            res_date = datetime.strptime(reservation_date, "%Y-%m-%d").date()
            res_time = datetime.strptime(reservation_time, "%H:%M").time()
        except ValueError:
            flash("Invalid date or time format.", "error")
            return render_template("reservation.html")

        reservation = Reservation(
            customer_name=customer_name,
            email=email,
            phone=phone,
            party_size=party_size,
            reservation_date=res_date,
            reservation_time=res_time,
            special_requests=special_requests,
        )
        db.session.add(reservation)
        db.session.commit()

        flash(
            f"Reservation confirmed for {customer_name} on {reservation_date} at {reservation_time}.",
            "success",
        )
        return redirect(url_for("main.reservation"))

    return render_template("reservation.html")


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    """Contact page and message submission."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("All fields are required.", "error")
            return render_template("contact.html")

        flash("Thank you for your message! We will get back to you soon.", "success")
        return redirect(url_for("main.contact"))

    return render_template("contact.html")


@main_bp.route("/order", methods=["POST"])
def order():
    """Place a food order (JSON API)."""
    data = request.get_json(silent=True) or {}
    customer_name = data.get("customer_name", "").strip()
    email = data.get("email", "").strip()
    phone = data.get("phone", "").strip()
    items = data.get("items", [])
    total = data.get("total", 0)

    if not customer_name or not email or not phone or not items:
        return jsonify({"error": "Missing required fields"}), 400

    order = Order(
        customer_name=customer_name,
        email=email,
        phone=phone,
        items=json.dumps(items),
        total=total,
    )
    db.session.add(order)
    db.session.commit()

    return jsonify({"message": "Order placed successfully", "order_id": order.id}), 201


@main_bp.route("/about")
def about():
    """About page with restaurant information."""
    return render_template("about.html")
