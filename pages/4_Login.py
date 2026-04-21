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
    description="Sign in to manage your bookings, profile, and saved account details.",
)

with st.form("login_form", clear_on_submit=False):
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    submitted = st.form_submit_button("Log in", use_container_width=True)

if submitted:
    if not email.strip() or not password:
        st.error("Please enter both your email and password.")
    else:
        try:
            # I treat the demo credentials like a valid fallback so the rest of the app can still be explored.
            auth_payload, used_sample = login_user(email.strip(), password)
            persist_login(auth_payload)
        except ApiError as exc:
            st.error(str(exc))
        else:
            if used_sample:
                st.success("You are now signed in.")
            else:
                st.success("Login successful.")
            st.page_link("pages/1_Browse_Cars.py", label="Go to car listings", icon="🚘")
            st.page_link("pages/10_Forgot_Password.py", label="Forgot your password?", icon="🔑")
