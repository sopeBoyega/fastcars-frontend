"""Browse cars page."""

from __future__ import annotations

import streamlit as st

from components.api_client import fetch_cars
from components.car_card import render_car_card
from components.ui import initialize_page, render_sidebar, section_intro


initialize_page(title="Browse Cars", icon="🚘", layout="wide")
render_sidebar()
section_intro(
    eyebrow="Browse",
    title="Find a car that fits the trip, not just the budget.",
    description=(
        "Explore our collection by brand and category to find the right match "
        "for city rides, business travel, and family getaways."
    ),
)

all_cars, _, _ = fetch_cars()
brands = ["All"] + sorted({car["brand_id"] for car in all_cars})
categories = ["All"] + sorted({car["category"] for car in all_cars})
saved_filters = st.session_state["filters"]

brand_lookup = {"All": "All brands"} | {car["brand_id"]: car["brand_label"] for car in all_cars}

col1, col2 = st.columns([1, 1])
with col1:
    brand_id = st.selectbox(
        "Brand",
        brands,
        index=brands.index(saved_filters["brand_id"]) if saved_filters["brand_id"] in brands else 0,
        format_func=lambda item: brand_lookup.get(item, item),
    )
with col2:
    category = st.selectbox(
        "Category",
        categories,
        index=categories.index(saved_filters["category"]) if saved_filters["category"] in categories else 0,
    )

filters = {"brand_id": brand_id, "category": category, "status_filter": "active"}
st.session_state["filters"] = filters
cars, using_mock, message = fetch_cars(filters)

if using_mock and message:
    st.info(message)

if not cars:
    st.warning("No cars matched the current filters.")
else:
    columns = st.columns(3)
    for index, car in enumerate(cars):
        with columns[index % 3]:
            render_car_card(car, key_prefix=f"browse-{index}")
