"""Forgot password page."""

from __future__ import annotations

import streamlit as st

from components.api_client import ApiError, forgot_password
from components.ui import initialize_page, render_sidebar, section_intro


initialize_page(title="Forgot Password", icon="🔑")
render_sidebar()
section_intro(
    eyebrow="Account Help",
    title="Reset your password.",
    description="Enter the email address linked to your account and we will help you regain access.",
)

with st.form("forgot_password_form", clear_on_submit=True):
    email = st.text_input("Email address")
    submitted = st.form_submit_button("Send reset link", use_container_width=True)

if submitted:
    if not email.strip():
        st.error("Please enter your email address.")
    else:
        try:
            # I keep the reset request lightweight here and move the actual password change to the next page.
            message, _ = forgot_password(email.strip())
        except ApiError as exc:
            st.error(str(exc))
        else:
            st.success(message)
            st.page_link("pages/11_Reset_Password.py", label="Already have a reset token?", icon="🔐")
