"""Book car page."""

from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from components.api_client import ApiError, create_booking, estimate_booking_total, fetch_car
from components.ui import (
    initialize_page,
    render_kpi_strip,
    render_panel,
    render_section_header,
    render_sidebar,
    require_auth,
    section_intro,
)


initialize_page(title="Book Car", icon="📅", layout="wide")
render_sidebar()
require_auth("Please log in before booking a car.")

car_id = st.session_state.get("selected_booking_car_id") or st.session_state.get("selected_car_id")
# I reuse whichever car id was chosen most recently so this page supports both booking entry points.
car, using_sample, message = fetch_car(car_id) if car_id else (None, False, None)

section_intro(
    eyebrow="Bookings",
    title="Confirm dates and send a polished reservation request.",
    description="The booking flow keeps the next action obvious: review the car, choose the dates, and submit with confidence.",
    meta=["Live date estimate", "Clear confirmation state", "Account-linked request"],
)

if using_sample and message:
    st.info(message)

if not car:
    render_panel(
        "No car selected yet.",
        "Start from the inventory page or a car detail page so the booking form has the right vehicle loaded.",
        eyebrow="Booking setup",
    )
    st.page_link("pages/1_Browse_Cars.py", label="Browse available cars", icon="🚘")
    st.stop()

saved_dates = st.session_state.get("booking_dates", {})
default_start = saved_dates.get("start_date", date.today() + timedelta(days=1))
default_end = saved_dates.get("end_date", date.today() + timedelta(days=2))

top_left, top_right = st.columns([1.25, 1], gap="large")
with top_left:
    render_section_header(
        "Selected car",
        f'{car["brand_label"]} {car["name"]}',
        "The left side keeps the visual context strong so customers never lose sight of what they are booking.",
    )
    st.image(car["image_url"], use_container_width=True)

with top_right:
    render_panel(
        "Vehicle summary",
        f'{car["category"]} • {car["seats"]} seats • {car["transmission"]} • {car["fuel_type"]}',
        eyebrow="Reservation summary",
    )
    date_left, date_right = st.columns(2, gap="small")
    with date_left:
        start_date = st.date_input("Pickup date", value=default_start, min_value=date.today())
    with date_right:
        end_date = st.date_input("Return date", value=default_end, min_value=start_date)

    # I persist the working dates on every render so the user does not lose progress while comparing pages.
    st.session_state["booking_dates"] = {"start_date": start_date, "end_date": end_date}
    total_days, total_price = estimate_booking_total(start_date, end_date, car["daily_rate"])
    render_kpi_strip(
        [
            ("Duration", f"{total_days} day(s)"),
            ("Daily rate", f'${car["daily_rate"]:.0f}'),
            ("Estimated total", f"${total_price:.0f}"),
        ]
    )

    if st.button("Submit booking request", type="primary", use_container_width=True):
        try:
            # I submit only after recomputing from the current form values so the confirmation matches the latest dates.
            booking, used_sample = create_booking(car["id"], start_date, end_date)
        except ApiError as exc:
            st.error(str(exc))
        else:
            st.success("Your reservation request has been received.")
            if booking:
                st.session_state["selected_booking_car_id"] = car["id"]
                render_panel(
                    "Booking submitted",
                    (
                        f'Status: {booking.get("status", "pending").title()} • '
                        f'Dates: {booking.get("start_date")} to {booking.get("end_date")} • '
                        f'Total: ${float(booking.get("total_cost", 0)):.0f}'
                    ),
                    eyebrow=booking.get("booking_ref", "Reservation"),
                )
            if used_sample:
                st.caption("The booking is using the current sample fallback and will sync with live data when available.")
            st.page_link("pages/7_My_Bookings.py", label="View my bookings", icon="🧾")

bottom_left, bottom_right = st.columns(2, gap="medium")
with bottom_left:
    render_panel(
        "What happens next",
        "After you submit, your request appears in My Bookings so you can monitor its latest status without guessing.",
        eyebrow="Flow clarity",
    )
with bottom_right:
    render_panel(
        "Need to compare again?",
        "You can return to the car detail page or inventory without losing the dates already selected in this session.",
        eyebrow="Flexible path",
    )
    st.page_link("pages/2_Car_Detail.py", label="Back to car detail", icon="⬅️")
