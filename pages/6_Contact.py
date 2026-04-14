"""Contact page."""

from __future__ import annotations

import streamlit as st

from components.api_client import submit_enquiry
from components.ui import initialize_page, render_sidebar, section_intro


initialize_page(title="Contact", icon="✉️")
render_sidebar()
section_intro(
    eyebrow="Enquiries",
    title="Ask a question before you book.",
    description="Send us a message and our team will get back to you as soon as possible.",
)

with st.form("enquiry_form"):
    name = st.text_input("Name")
    email = st.text_input("Email")
    message = st.text_area("Message", height=150)
    submitted = st.form_submit_button("Send enquiry", use_container_width=True)

if submitted:
    if not all([name.strip(), email.strip(), message.strip()]):
        st.error("Name, email, and message are required.")
    else:
        enquiry, used_demo = submit_enquiry(name.strip(), email.strip(), message.strip())
        if used_demo:
            st.success("Your message has been received.")
        else:
            st.success("Enquiry sent successfully.")
        st.caption("Our team will respond using the email address you provided.")
