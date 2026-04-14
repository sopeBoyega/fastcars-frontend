"""Profile page."""

from __future__ import annotations

import streamlit as st

from components.api_client import fetch_me
from components.ui import initialize_page, render_sidebar, require_auth, section_intro


initialize_page(title="Profile", icon="👤")
render_sidebar()
require_auth("Please log in to view your profile.")
section_intro(
    eyebrow="Profile",
    title="Your account details.",
    description="View the details linked to your FastCars account.",
)

user, using_mock, message = fetch_me()
if using_mock and message:
    st.info(message)

if user:
    st.write(f"**Name:** {user.get('name', '-')}")
    st.write(f"**Email:** {user.get('email', '-')}")
    st.write(f"**Phone:** {user.get('phone', '-')}")
else:
    st.error("Could not load profile details.")
