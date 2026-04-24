# blueprints/bookings.py
from __future__ import annotations

from datetime import date, timedelta

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from utils.api import ApiError, create_booking, estimate_booking_total, fetch_car, fetch_cars, fetch_my_bookings
from utils.decorators import login_required


bookings_bp = Blueprint("bookings", __name__)


def _coerce_date(value: str | None, fallback: date) -> date:
    try:
        return date.fromisoformat(value or "")
    except ValueError:
        return fallback


@bookings_bp.route("/book/<car_id>", methods=["GET", "POST"])
@login_required
def book(car_id: str):
    try:
        car = fetch_car(car_id)
    except ApiError as exc:
        flash(str(exc), "error")
        return redirect(url_for("cars.listing"))

    if not car:
        flash("Start from the inventory page or a car detail page so the booking form has the right vehicle loaded.", "error")
        return redirect(url_for("cars.listing"))

    session["selected_booking_car_id"] = car["id"]
    saved_dates = session.get("booking_dates", {})
    fallback_start = date.today() + timedelta(days=1)
    fallback_end = date.today() + timedelta(days=2)
    default_start = request.args.get("start_date") or saved_dates.get("start_date") or fallback_start.isoformat()
    default_end = request.args.get("end_date") or saved_dates.get("end_date") or fallback_end.isoformat()

    if request.method == "POST":
        start_value = request.form.get("start_date", default_start)
        end_value = request.form.get("end_date", default_end)
        start_date = _coerce_date(start_value, fallback_start)
        end_date = _coerce_date(end_value, max(start_date, fallback_end))
        if end_date < start_date:
            end_date = start_date
        session["booking_dates"] = {"start_date": start_date.isoformat(), "end_date": end_date.isoformat()}
        try:
            booking = create_booking(car["id"], start_date, end_date)
        except ApiError as exc:
            flash(str(exc), "error")
            return redirect(url_for("bookings.book", car_id=car_id, start_date=start_value, end_date=end_value))

        flash("Your reservation request has been received.", "success")
        return render_template(
            "bookings/book.html",
            car=car,
            booking=booking,
            booking_form={"start_date": start_value, "end_date": end_value},
            totals={"days": booking.get("total_days", 0), "total_price": booking.get("total_cost", 0)},
        )

    start_date = _coerce_date(default_start, fallback_start)
    end_date = _coerce_date(default_end, max(start_date, fallback_end))
    if end_date < start_date:
        end_date = start_date
    days, total_price = estimate_booking_total(start_date, end_date, car["daily_rate"])
    session["booking_dates"] = {"start_date": start_date.isoformat(), "end_date": end_date.isoformat()}

    return render_template(
        "bookings/book.html",
        car=car,
        booking=None,
        booking_form={"start_date": start_date.isoformat(), "end_date": end_date.isoformat()},
        totals={"days": days, "total_price": total_price},
    )


@bookings_bp.get("/my-bookings")
@login_required
def my_bookings():
    try:
        bookings = fetch_my_bookings()
        cars = fetch_cars()
    except ApiError as exc:
        flash(str(exc), "error")
        bookings = []
        cars = []

    car_lookup = {car["id"]: f'{car["brand_label"]} {car["name"]}' for car in cars}

    for booking in bookings:
        if not booking.get("car_name"):
            booking["car_name"] = car_lookup.get(booking.get("car_id"), booking.get("car_id", ""))

    total_spend = sum(float(item.get("total_cost", 0)) for item in bookings)
    pending_count = sum(1 for item in bookings if str(item.get("status", "")).lower() == "pending")
    confirmed_count = sum(1 for item in bookings if str(item.get("status", "")).lower() == "confirmed")

    return render_template(
        "bookings/my_bookings.html",
        bookings=bookings,
        stats={
            "total_bookings": len(bookings),
            "pending_count": pending_count,
            "confirmed_count": confirmed_count,
            "total_spend": total_spend,
        },
    )
