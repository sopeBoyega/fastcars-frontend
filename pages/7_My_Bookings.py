"""My bookings page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.api_client import fetch_cars, fetch_my_bookings
from components.ui import initialize_page, render_sidebar, require_auth, section_intro


initialize_page(title="My Bookings", icon="🧾")
render_sidebar()
require_auth("Please log in to see your booking history.")
section_intro(
    eyebrow="History",
    title="Your reservations in one place.",
    description="Track your upcoming and past reservations in one clear view.",
)

bookings, using_sample, message = fetch_my_bookings()
if using_sample and message:
    st.info(message)

if bookings:
    cars, _, _ = fetch_cars()
    car_lookup = {car["id"]: f'{car["brand_label"]} {car["name"]}' for car in cars}

    total_spend = sum(float(item.get("total_cost", 0)) for item in bookings)
    pending_count = sum(1 for item in bookings if item.get("status") == "pending")
    confirmed_count = sum(1 for item in bookings if item.get("status") == "confirmed")

    stats = st.columns(3)
    stats[0].metric("Total bookings", len(bookings))
    stats[1].metric("Pending", pending_count)
    stats[2].metric("Confirmed", confirmed_count)
    st.caption(f"Lifetime booked value: ${total_spend:.0f}")

    table = pd.DataFrame(bookings)
    # I backfill missing car names from the current inventory so older booking payloads still read clearly.
    if "car_name" not in table.columns:
        table["car_name"] = ""
    if "car_id" not in table.columns:
        table["car_id"] = ""
    table["car_name"] = (
        table["car_name"]
        .fillna("")
        .replace("", pd.NA)
        .fillna(table["car_id"].map(car_lookup))
        .fillna(table["car_id"])
    )
    table = table.rename(
        columns={
            "booking_ref": "Reference",
            "car_name": "Car",
            "start_date": "Start Date",
            "end_date": "End Date",
            "total_days": "Days",
            "total_cost": "Total",
            "status": "Status",
            "created_at": "Created",
        }
    )
    if "Status" in table.columns:
        table["Status"] = table["Status"].astype(str).str.title()
    visible_columns = [
        column
        for column in ["Reference", "Car", "Start Date", "End Date", "Days", "Total", "Status", "Created"]
        if column in table.columns
    ]
    if visible_columns:
        st.dataframe(table.loc[:, visible_columns], use_container_width=True, hide_index=True)
    else:
        st.caption("No booking details are available to display yet.")
else:
    st.caption("No bookings found yet.")
    st.page_link("pages/1_Browse_Cars.py", label="Browse available cars", icon="🚘")
