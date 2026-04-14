"""Testimonials page."""

from __future__ import annotations

import streamlit as st

from components.api_client import fetch_testimonials, is_authenticated, submit_testimonial
from components.ui import initialize_page, render_sidebar, section_intro


initialize_page(title="Testimonials", icon="💬")
render_sidebar()
section_intro(
    eyebrow="Testimonials",
    title="What customers are saying.",
    description=(
        "Read experiences from other customers and share your own after your trip."
    ),
)

testimonials, using_mock, message = fetch_testimonials()
if using_mock and message:
    st.info(message)

for testimonial in testimonials:
    st.markdown(f"**{testimonial['user_name']}**")
    st.write(testimonial["message"])
    st.caption("Visible publicly" if testimonial.get("is_active") else "Waiting for admin approval")
    st.divider()

if is_authenticated():
    with st.form("testimonial_form"):
        testimonial_message = st.text_area("Share your experience", height=120)
        submitted = st.form_submit_button("Submit testimonial", use_container_width=True)
    if submitted:
        if not testimonial_message.strip():
            st.error("Please enter a testimonial message.")
        else:
            saved, used_demo = submit_testimonial(testimonial_message.strip())
            if used_demo:
                st.success("Thank you. Your testimonial has been received.")
            else:
                st.success("Testimonial submitted for admin review.")
            st.caption("Your feedback will appear after it has been reviewed.")
else:
    st.caption("Log in to submit a testimonial.")
