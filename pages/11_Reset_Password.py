"""Reset password page."""

from __future__ import annotations

import streamlit as st

from components.api_client import ApiError, reset_password
from components.ui import initialize_page, render_sidebar, section_intro


initialize_page(title="Reset Password", icon="🔐")
render_sidebar()
section_intro(
    eyebrow="Reset Password",
    title="Choose a new password.",
    description="Enter the reset token you received and set a new password for your account.",
)

with st.form("reset_password_form", clear_on_submit=True):
    token = st.text_input("Reset token")
    new_password = st.text_input("New password", type="password")
    confirm_password = st.text_input("Confirm new password", type="password")
    submitted = st.form_submit_button("Update password", use_container_width=True)

if submitted:
    if not token.strip() or not new_password:
        st.error("Please complete all fields.")
    elif new_password != confirm_password:
        st.error("Passwords do not match.")
    else:
        try:
            # I require the token and matching passwords together so the reset step is explicit and predictable.
            message, _ = reset_password(token.strip(), new_password)
        except ApiError as exc:
            st.error(str(exc))
        else:
            st.success(message)
            st.page_link("pages/4_Login.py", label="Return to login", icon="🔐")
