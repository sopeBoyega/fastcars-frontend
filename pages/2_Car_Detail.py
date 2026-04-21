"""Car detail page."""

from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from components.api_client import estimate_booking_total, fetch_car, fetch_cars, is_authenticated
from components.ui import (
    initialize_page,
    render_kpi_strip,
    render_panel,
    render_section_header,
    render_sidebar,
    section_intro,
)


initialize_page(title="Car Detail", icon="🔎", layout="wide")
render_sidebar()

query_params = st.query_params
car_id = query_params.get("car_id", "") or st.session_state.get("selected_car_id", "")

if not car_id:
    all_cars, _, _ = fetch_cars()
    if all_cars:
        # I offer a fallback selector here so the page still works even when someone opens it directly.
        selected = st.selectbox(
            "Choose a car",
            options=all_cars,
            format_func=lambda car: f'{car["brand_label"]} {car["name"]}',
        )
        car_id = selected["id"]
        st.session_state["selected_car_id"] = car_id
        st.query_params["car_id"] = car_id

car, using_mock, message = fetch_car(car_id) if car_id else (None, False, None)

if using_mock and message:
    st.info(message)

if not car:
    st.error("We couldn't load that car yet.")
    st.stop()

section_intro(
    eyebrow=car["category"],
    title=f'{car["brand_label"]} {car["name"]}',
    description=car["description"],
    meta=[f'${car["daily_rate"]:.0f} / day', car["transmission"], f'{car["seats"]} seats'],
)

render_kpi_strip(
    [
        ("Daily rate", f'${car["daily_rate"]:.0f}'),
        ("Fuel type", car["fuel_type"]),
        ("Availability", car["status"].title()),
    ]
)

gallery_col, booking_col = st.columns([1.35, 1], gap="large")
with gallery_col:
    render_section_header(
        "Preview",
        "A clearer look at the vehicle before you book.",
        "The main image stays prominent, while supporting images are kept compact to reduce visual clutter.",
    )
    st.image(car["image_url"], use_container_width=True)
    extra_images = car.get("images", [])[1:4]
    if extra_images:
        thumbs = st.columns(len(extra_images), gap="small")
        for index, image_url in enumerate(extra_images):
            with thumbs[index]:
                st.image(image_url, use_container_width=True)

with booking_col:
    render_section_header(
        "Booking preview",
        "Choose dates and review the estimate before moving forward.",
        "Key trip details are grouped here so the call to action stays obvious and easy to trust.",
    )
    render_panel(
        "Vehicle summary",
        f'{car["seats"]} seats • {car["transmission"]} • {car["fuel_type"]}',
        eyebrow=car["brand_label"],
        compact=True,
    )
    saved_dates = st.session_state.get("booking_dates", {})
    default_start = saved_dates.get("start_date", date.today() + timedelta(days=1))
    default_end = saved_dates.get("end_date", date.today() + timedelta(days=3))
    start_date = st.date_input("Pickup date", value=default_start, min_value=date.today())
    end_date = st.date_input("Return date", value=default_end, min_value=start_date)
    # I calculate the estimate before the user leaves this page so the booking step feels lower-risk.
    days, total_cost = estimate_booking_total(start_date, end_date, car["daily_rate"])
    render_kpi_strip(
        [
            ("Duration", f"{days} day(s)"),
            ("Estimated total", f"${total_cost:.0f}"),
        ]
    )

    if is_authenticated():
        if st.button("Continue to booking", use_container_width=True):
            # I carry both the selected car and dates forward so the booking page opens prefilled.
            st.session_state["selected_booking_car_id"] = car["id"]
            st.session_state["booking_dates"] = {"start_date": start_date, "end_date": end_date}
            st.switch_page("pages/5_Book_Car.py")
    else:
        st.warning("Login is required before the booking page can confirm a reservation.")
        st.page_link("pages/4_Login.py", label="Log in to continue", icon="🔐")

bottom_left, bottom_right = st.columns(2, gap="medium")
with bottom_left:
    render_panel(
        "Why this car works",
        "Balanced for comfort, clarity, and ease of decision-making. The essentials are surfaced first so customers can move with confidence.",
        eyebrow="Decision support",
    )
with bottom_right:
    render_panel(
        "Need a second opinion?",
        "Browse a different category or compare this option against similar cars before you commit to the next step.",
        eyebrow="Next action",
    )
    st.page_link("pages/1_Browse_Cars.py", label="Back to inventory", icon="⬅️")
