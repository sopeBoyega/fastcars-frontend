"""Browse cars page."""

from __future__ import annotations

import streamlit as st

from components.api_client import fetch_cars
from components.car_card import render_car_card
from components.ui import (
    initialize_page,
    render_kpi_strip,
    render_panel,
    render_section_header,
    render_sidebar,
    section_intro,
)


initialize_page(title="Browse Cars", icon="🚘", layout="wide")
render_sidebar()

all_cars, _, _ = fetch_cars()
# I build the filter options from the live car list so the dropdowns always reflect available inventory.
brands = ["All"] + sorted({car["brand_id"] for car in all_cars})
categories = ["All"] + sorted({car["category"] for car in all_cars})
saved_filters = st.session_state["filters"]
brand_lookup = {"All": "All brands"} | {car["brand_id"]: car["brand_label"] for car in all_cars}

section_intro(
    eyebrow="Browse inventory",
    title="Find a car that fits the trip and the tone.",
    description=(
        "Filter the fleet by brand and category, then compare each option in a clearer, more "
        "structured card layout designed for faster decisions."
    ),
    meta=["Curated categories", "Quick comparison", "One-click detail view"],
)

filter_col, insight_col = st.columns([1.45, 1], gap="large")
with filter_col:
    render_section_header(
        "Filters",
        "Narrow the shortlist without losing context.",
        "Use the filters below to focus on the vehicles that match the kind of trip you are planning.",
    )
    filter_inner_left, filter_inner_right = st.columns(2, gap="medium")
    with filter_inner_left:
        brand_id = st.selectbox(
            "Brand",
            brands,
            index=brands.index(saved_filters["brand_id"]) if saved_filters["brand_id"] in brands else 0,
            format_func=lambda item: brand_lookup.get(item, item),
        )
    with filter_inner_right:
        category = st.selectbox(
            "Category",
            categories,
            index=categories.index(saved_filters["category"]) if saved_filters["category"] in categories else 0,
        )

with insight_col:
    render_panel(
        "How to browse smarter",
        "Start broad with category, then refine by brand once you know the kind of experience you want.",
        eyebrow="Tip",
    )

filters = {"brand_id": brand_id, "category": category, "status_filter": "active"}
# I save the latest filter choice so the user can move across pages without resetting the shortlist.
st.session_state["filters"] = filters
cars, using_mock, message = fetch_cars(filters)

if using_mock and message:
    st.info(message)

render_kpi_strip(
    [
        ("Visible cars", str(len(cars))),
        ("Selected brand", brand_lookup.get(brand_id, brand_id)),
        ("Selected category", category),
    ]
)

render_section_header(
    "Results",
    "A cleaner inventory grid.",
    "Each card surfaces the essentials first, so users can compare without reading every detail page.",
)

if not cars:
    render_panel(
        "No cars match the current filters.",
        "Adjust the brand or category to widen the result set and bring more vehicles into view.",
        eyebrow="No results",
    )
else:
    columns = st.columns(3, gap="medium")
    # I spread cards across fixed columns here to keep the comparison grid easy to scan.
    for index, car in enumerate(cars):
        with columns[index % 3]:
            render_car_card(car, key_prefix=f"browse-{index}")
