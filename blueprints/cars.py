# blueprints/cars.py
from __future__ import annotations

from datetime import date, timedelta

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from utils.api import ApiError, estimate_booking_total, fetch_car, fetch_cars, is_authenticated, subscribe_to_newsletter


cars_bp = Blueprint("cars", __name__)


def _coerce_date(value: str | None, fallback: date) -> date:
    try:
        return date.fromisoformat(value or "")
    except ValueError:
        return fallback


@cars_bp.get("/cars")
def listing():
    filters = {
        "brand_id": request.args.get("brand_id", "All"),
        "category": request.args.get("category", "All"),
        "status_filter": "active",
    }

    try:
        all_cars = fetch_cars()
        cars = fetch_cars(filters)
    except ApiError as exc:
        flash(str(exc), "error")
        all_cars = []
        cars = []

    brands = sorted({car["brand_id"] for car in all_cars if car["brand_id"]})
    categories = sorted({car["category"] for car in all_cars if car["category"]})
    session["filters"] = filters

    return render_template(
        "cars/listing.html",
        cars=cars,
        brands=brands,
        categories=categories,
        filters=filters,
    )


@cars_bp.post("/newsletter/subscribe")
def newsletter_subscribe():
    email = request.form.get("email", "").strip()
    if not email:
        flash("Please enter your email address.", "error")
        return redirect(url_for("cars.listing", _anchor="newsletter"))

    try:
        response = subscribe_to_newsletter(email)
    except ApiError as exc:
        flash(str(exc), "error")
    else:
        message = response.get("message") if isinstance(response, dict) else None
        flash(message or "You are subscribed to the Fast Cars newsletter.", "success")

    return redirect(url_for("cars.listing", _anchor="newsletter"))


@cars_bp.get("/cars/<car_id>")
def detail(car_id: str):
    try:
        car = fetch_car(car_id)
    except ApiError as exc:
        flash(str(exc), "error")
        return redirect(url_for("cars.listing"))

    if not car:
        flash("We couldn't load that car yet.", "error")
        return redirect(url_for("cars.listing"))

    session["selected_car_id"] = car["id"]

    saved_dates = session.get("booking_dates", {})
    fallback_start = date.today() + timedelta(days=1)
    fallback_end = date.today() + timedelta(days=3)
    start_value = request.args.get("start_date") or saved_dates.get("start_date") or fallback_start.isoformat()
    end_value = request.args.get("end_date") or saved_dates.get("end_date") or fallback_end.isoformat()

    start_date = _coerce_date(start_value, fallback_start)
    end_date = _coerce_date(end_value, max(start_date, fallback_end))
    if end_date < start_date:
        end_date = start_date
    days, total_cost = estimate_booking_total(start_date, end_date, car["daily_rate"])

    session["booking_dates"] = {"start_date": start_date.isoformat(), "end_date": end_date.isoformat()}

    return render_template(
        "cars/detail.html",
        car=car,
        booking_preview={"start_date": start_date.isoformat(), "end_date": end_date.isoformat(), "days": days, "total_cost": total_cost},
        is_authenticated=is_authenticated(),
    )
