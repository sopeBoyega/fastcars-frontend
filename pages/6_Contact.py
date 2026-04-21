"""Contact page."""

from __future__ import annotations

import streamlit as st

from components.api_client import get_current_user, submit_enquiry
from components.ui import initialize_page, render_panel, render_sidebar, section_intro


initialize_page(title="Contact", icon="✉️")
render_sidebar()
section_intro(
    eyebrow="Enquiries",
    title="Ask a question before you book.",
    description="Send us a message and our team will get back to you as soon as possible.",
    meta=["Public form", "Fast response", "Trip-specific support"],
)

user = get_current_user() or {}
support_left, support_right = st.columns(2, gap="medium")
with support_left:
    render_panel(
        "Fast response help",
        "Ask about availability, business rentals, longer stays, or pickup requirements before you book.",
        eyebrow="Support",
    )
with support_right:
    render_panel(
        "What to include",
        "Sharing your phone number and trip dates helps the team respond with a more useful answer.",
        eyebrow="Tip",
    )

with st.form("enquiry_form"):
    # I prefill the contact form with known account details to make support requests faster for signed-in users.
    name = st.text_input("Name", value=user.get("name", ""))
    email = st.text_input("Email", value=user.get("email", ""))
    phone = st.text_input("Phone", value=user.get("phone", ""))
    message = st.text_area("Message", height=150)
    submitted = st.form_submit_button("Send enquiry", use_container_width=True)

if submitted:
    if not all([name.strip(), email.strip(), phone.strip(), message.strip()]):
        st.error("Name, email, phone, and message are required.")
    else:
        _, used_demo = submit_enquiry(name.strip(), email.strip(), phone.strip(), message.strip())
        if used_demo:
            st.success("Your message has been received.")
        else:
            st.success("Enquiry sent successfully.")
        st.caption("Our team will respond using the contact details you provided.")
