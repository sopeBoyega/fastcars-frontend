"""Profile page."""

from __future__ import annotations

import streamlit as st

from components.api_client import ApiError, change_password, fetch_me, update_profile
from components.ui import initialize_page, render_panel, render_sidebar, require_auth, section_intro


initialize_page(title="Profile", icon="👤")
render_sidebar()
require_auth("Please log in to view your profile.")
section_intro(
    eyebrow="Profile",
    title="Your account details.",
    description="View and update the details linked to your FastCars account.",
    meta=["Protected route", "Profile update", "Password change"],
)

user, using_sample, message = fetch_me()
if using_sample and message:
    st.info(message)

if not user:
    st.error("Could not load profile details.")
    st.stop()

# I show a quick account snapshot first so the user can confirm they are editing the right profile.
st.markdown(
    f"""
    <section class="fc-panel">
        <p class="fc-section-label">Account snapshot</p>
        <h3 class="fc-panel-title">{user.get("name", "Customer")}</h3>
        <p class="fc-panel-text">{user.get("email", "") or "No email available"}</p>
        <p class="fc-panel-text">Role: {str(user.get("role", "user")).title()}</p>
    </section>
    """,
    unsafe_allow_html=True,
)

details_col, password_col = st.columns(2, gap="medium")

with details_col:
    render_panel(
        "Personal details",
        "The backend currently supports updating your name and phone number from this page.",
        eyebrow="Profile edit",
    )
    with st.form("profile_form"):
        name = st.text_input("Full name", value=user.get("name", ""))
        email = st.text_input("Email", value=user.get("email", ""), disabled=True)
        phone = st.text_input("Phone", value=user.get("phone", ""))
        save_profile = st.form_submit_button("Save changes", use_container_width=True)
    if save_profile:
        if not name.strip():
            st.error("Your name is required.")
        elif phone and len(phone.strip()) < 7:
            st.error("Please enter a valid phone number.")
        else:
            try:
                # I keep profile editing limited to fields the backend currently supports to avoid false expectations.
                updated_user, used_sample = update_profile(name.strip(), phone.strip())
            except ApiError as exc:
                st.error(str(exc))
            else:
                st.success("Your details have been updated." if used_sample else "Profile updated successfully.")
                st.write(f"Current name: **{updated_user.get('name', '-')}**")
                st.write(f"Current phone: **{updated_user.get('phone', '-')}**")

with password_col:
    render_panel(
        "Change password",
        "Use your current password and choose a stronger replacement to keep your account secure.",
        eyebrow="Security",
    )
    with st.form("password_form"):
        current_password = st.text_input("Current password", type="password")
        new_password = st.text_input("New password", type="password")
        confirm_password = st.text_input("Confirm new password", type="password")
        save_password = st.form_submit_button("Update password", use_container_width=True)
    if save_password:
        if not current_password or not new_password:
            st.error("Please complete all password fields.")
        elif new_password != confirm_password:
            st.error("New passwords do not match.")
        else:
            try:
                # I separate password changes from profile edits so each action can fail or succeed independently.
                success_message, used_sample = change_password(current_password, new_password)
            except ApiError as exc:
                st.error(str(exc))
            else:
                st.success(success_message if not used_sample else "Your password has been changed.")

st.caption("Avatar upload is not part of the current backend handoff, so this page focuses on the supported profile routes.")
