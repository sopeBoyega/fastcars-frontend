"""Login page."""

from __future__ import annotations

import streamlit as st

from components.api_client import ApiError, login_user, persist_login
from components.ui import initialize_page, render_sidebar, section_intro


initialize_page(title="Login", icon="🔐")
render_sidebar()
section_intro(
    eyebrow="Login",
    title="Welcome back to FastCars.",
    description=(
        "Sign in to continue with your bookings, profile, and saved account details."
    ),
)

with st.form("login_form", clear_on_submit=False):
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    submitted = st.form_submit_button("Log in", use_container_width=True)

if submitted:
    try:
        auth_payload, used_demo = login_user(email.strip(), password)
    except ApiError as exc:
        st.error(str(exc))
    else:
        persist_login(auth_payload)
        if used_demo:
            st.success("You are now signed in.")
        else:
            st.success("Login successful.")
        st.page_link("pages/1_Browse_Cars.py", label="Go to car listings", icon="🚘")
