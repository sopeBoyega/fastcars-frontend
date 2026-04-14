"""My bookings page."""

from __future__ import annotations

import streamlit as st

from components.api_client import fetch_my_bookings
from components.ui import initialize_page, render_sidebar, require_auth, section_intro


initialize_page(title="My Bookings", icon="🧾")
render_sidebar()
require_auth("Please log in to see your booking history.")
section_intro(
    eyebrow="History",
    title="Your reservations in one place.",
    description="Track your upcoming and past reservations in one clear view.",
)

bookings, using_mock, message = fetch_my_bookings()
if using_mock and message:
    st.info(message)

if bookings:
    st.dataframe(bookings, use_container_width=True)
else:
    st.caption("No bookings found yet.")
