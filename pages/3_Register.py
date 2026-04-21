"""Register page."""

from __future__ import annotations

import streamlit as st

from components.api_client import persist_login, register_user
from components.ui import initialize_page, render_sidebar, section_intro


initialize_page(title="Register", icon="📝")
render_sidebar()
section_intro(
    eyebrow="Register",
    title="Create your FastCars account.",
    description=(
        "Join FastCars to save your details, manage your reservations, and enjoy "
        "a faster booking experience."
    ),
)

with st.form("register_form", clear_on_submit=False):
    name = st.text_input("Full name")
    email = st.text_input("Email")
    phone = st.text_input("Phone number")
    password = st.text_input("Password", type="password")
    confirm_password = st.text_input("Confirm password", type="password")
    submitted = st.form_submit_button("Create account", use_container_width=True)

if submitted:
    if not all([name.strip(), email.strip(), password]):
        st.error("Name, email, and password are required.")
    elif password != confirm_password:
        st.error("Passwords do not match.")
    else:
        # I log the user in immediately after registration so the onboarding flow does not stall.
        auth_payload, used_demo = register_user(
            {"name": name.strip(), "email": email.strip(), "phone": phone.strip(), "password": password}
        )
        persist_login(auth_payload)
        if used_demo:
            st.success("Your account has been created and you can continue exploring cars.")
        else:
            st.success("Registration successful.")
        st.page_link("pages/1_Browse_Cars.py", label="Start browsing cars", icon="🚘")
