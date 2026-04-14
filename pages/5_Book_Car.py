"""Book car page."""

from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from components.api_client import ApiError, create_booking, estimate_booking_total, fetch_car
from components.ui import initialize_page, render_sidebar, require_auth, section_intro


initialize_page(title="Book Car", icon="📅")
render_sidebar()
require_auth("Please log in before opening the booking flow.")

car_id = st.session_state.get("selected_booking_car_id") or st.session_state.get("selected_car_id")
car, using_mock, message = fetch_car(car_id) if car_id else (None, False, None)

section_intro(
    eyebrow="Bookings",
    title="Confirm your dates and submit the reservation.",
    description=(
        "Choose your dates, review the total, and send your reservation request."
    ),
)

if using_mock and message:
    st.info(message)

if car:
    st.write(
        f'Booking **{car["brand_label"]} {car["name"]}** at **${car["daily_rate"]:.0f}/day**.'
    )
    start_date = st.date_input("Pickup date", value=date.today() + timedelta(days=1), min_value=date.today())
    end_date = st.date_input("Return date", value=date.today() + timedelta(days=2), min_value=start_date)
    total_days, total_price = estimate_booking_total(start_date, end_date, car["daily_rate"])
    st.info(f"{total_days} day(s) • ${total_price:.0f} estimated total")
    if st.button("Submit booking", type="primary", use_container_width=True):
        try:
            booking, used_demo = create_booking(car["id"], start_date, end_date)
        except ApiError as exc:
            st.error(str(exc))
        else:
            if used_demo:
                st.success("Your reservation request has been received.")
            else:
                st.success("Booking created successfully.")
            st.write(f"Status: **{booking.get('status', 'pending').title()}**")
            st.write(f"Reservation dates: **{booking.get('start_date')}** to **{booking.get('end_date')}**")
            st.write(f"Total: **${float(booking.get('total_price', 0)):.0f}**")
else:
    st.caption("Select a car from Browse Cars or Car Detail first.")
