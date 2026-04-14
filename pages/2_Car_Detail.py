"""Car detail page."""

from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from components.api_client import estimate_booking_total, fetch_car, fetch_cars, is_authenticated
from components.ui import initialize_page, render_sidebar, section_intro


initialize_page(title="Car Detail", icon="🔎", layout="wide")
render_sidebar()

query_params = st.query_params
car_id = query_params.get("car_id", "") or st.session_state.get("selected_car_id", "")

if not car_id:
    all_cars, _, _ = fetch_cars()
    if all_cars:
        selected = st.selectbox(
            "Choose a car",
            options=all_cars,
            format_func=lambda car: f'{car["brand"]} {car["name"]}',
        )
        car_id = selected["id"]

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
)

left, right = st.columns([1.4, 1])
with left:
    st.image(car["image_url"], use_container_width=True)
with right:
    st.metric("Daily Rate", f'${car["daily_rate"]:.0f}')
    st.write(f'**Seats:** {car["seats"]}')
    st.write(f'**Transmission:** {car["transmission"]}')
    st.write(f'**Fuel Type:** {car["fuel_type"]}')
    st.write(f'**Status:** {car["status"].title()}')

    start_date = st.date_input("Pickup date", value=date.today() + timedelta(days=1), min_value=date.today())
    end_date = st.date_input("Return date", value=date.today() + timedelta(days=3), min_value=start_date)
    days, total_cost = estimate_booking_total(start_date, end_date, car["daily_rate"])
    st.success(f"{days} day(s) estimated • ${total_cost:.0f} total")

    if is_authenticated():
        if st.button("Continue to booking", use_container_width=True):
            st.session_state["selected_booking_car_id"] = car["id"]
            st.switch_page("pages/5_Book_Car.py")
    else:
        st.warning("Login is required before the booking page can confirm a reservation.")
        st.page_link("pages/4_Login.py", label="Log in to continue", icon="🔐")
