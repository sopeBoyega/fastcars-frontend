"""Entry point for the FastCars customer Streamlit app."""

from __future__ import annotations

import streamlit as st

from components.api_client import subscribe_newsletter
from components.ui import (
    initialize_page,
    render_kpi_strip,
    render_panel,
    render_section_header,
    render_sidebar,
    section_intro,
)


initialize_page(
    title="FastCars",
    icon="🚗",
    layout="wide",
)
# I render the shared sidebar right away so the main dashboard feels connected to the rest of the app.
render_sidebar()

section_intro(
    eyebrow="FastCars customer app",
    title="Book the right car with premium clarity.",
    description=(
        "Explore available vehicles, compare trip-ready options, and manage reservations "
        "through an interface designed to stay calm, clear, and fast."
    ),
    meta=["Live inventory", "Booking history", "Account tools"],
)

render_kpi_strip(
    [
        ("Booking flow", "3 guided steps"),
        ("Search style", "Brand + category"),
        ("Customer tools", "Bookings, profile, support"),
    ]
)

overview_left, overview_right = st.columns([1.45, 1], gap="large")
with overview_left:
    render_section_header(
        "Overview",
        "A cleaner way to move from browsing to booking.",
        "The product flow is built around quick decisions: find a car, inspect the details, confirm the dates.",
    )
    feature_cols = st.columns(3, gap="medium")
    with feature_cols[0]:
        render_panel(
            "Sharper discovery",
            "Browse a curated inventory with a stronger visual hierarchy and cleaner cards.",
            eyebrow="Browse",
        )
    with feature_cols[1]:
        render_panel(
            "Confident booking",
            "Preview dates, cost, and key specs before you commit to a reservation request.",
            eyebrow="Book",
        )
    with feature_cols[2]:
        render_panel(
            "Calm account tools",
            "Keep every reservation, testimonial, and account detail organized in one place.",
            eyebrow="Manage",
        )

with overview_right:
    render_panel(
        "Stay in the loop",
        "Get special offers, new arrivals, and seasonal travel updates without leaving the app.",
        eyebrow="Newsletter",
    )
    # I keep the newsletter signup on the home page so new visitors can take a lightweight action immediately.
    with st.form("newsletter_form", clear_on_submit=True):
        email = st.text_input("Email address", placeholder="you@example.com")
        submitted = st.form_submit_button("Subscribe", use_container_width=True)
    if submitted:
        if not email.strip():
            st.error("Please enter your email address.")
        else:
            message, _ = subscribe_newsletter(email.strip())
            st.success(message)

render_section_header(
    "Navigate",
    "Choose the next task quickly.",
    "Primary actions are grouped so customers can move forward without scanning through clutter.",
)

cards = st.columns(3, gap="medium")
with cards[0]:
    render_panel(
        "Browse cars",
        "Compare categories, daily rates, and vehicle highlights before picking a ride.",
        eyebrow="Start here",
    )
    st.page_link("pages/1_Browse_Cars.py", label="Explore vehicles", icon="➡️")
with cards[1]:
    render_panel(
        "Manage bookings",
        "Review your reservation history and check the latest status of each request.",
        eyebrow="Returning users",
    )
    st.page_link("pages/7_My_Bookings.py", label="Open bookings", icon="➡️")
with cards[2]:
    render_panel(
        "Update your account",
        "Keep your profile details current and maintain a smoother booking experience.",
        eyebrow="Account",
    )
    st.page_link("pages/8_Profile.py", label="Go to profile", icon="➡️")
