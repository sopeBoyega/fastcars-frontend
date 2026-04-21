"""Testimonials page."""

from __future__ import annotations

import streamlit as st

from components.api_client import fetch_testimonials, is_authenticated, submit_testimonial
from components.ui import initialize_page, render_panel, render_sidebar, section_intro


initialize_page(title="Testimonials", icon="💬")
render_sidebar()
section_intro(
    eyebrow="Testimonials",
    title="What customers are saying.",
    description="Read experiences from other customers and share your own after your trip.",
    meta=["Public reviews", "Moderated submissions"],
)

testimonials, using_mock, message = fetch_testimonials()
if using_mock and message:
    st.info(message)

st.markdown("### Customer reviews")
if testimonials:
    # I keep each testimonial in its own compact panel so the public feed stays readable.
    for testimonial in testimonials:
        st.markdown(
            f"""
            <section class="fc-panel fc-panel-compact">
                <h3 class="fc-panel-title">{testimonial.get("user_name", "Customer")}</h3>
                <p class="fc-panel-text">{testimonial.get("message", "")}</p>
            </section>
            """,
            unsafe_allow_html=True,
        )
else:
    render_panel(
        "No testimonials are live yet.",
        "New approved reviews will appear here automatically once they have been activated by an admin.",
        eyebrow="Public feed",
    )

if is_authenticated():
    render_panel(
        "Share your experience",
        "The backend creates new testimonials as inactive, so your message will appear after admin approval.",
        eyebrow="Submit",
    )
    with st.form("testimonial_form"):
        testimonial_message = st.text_area("Share your experience", height=120)
        submitted = st.form_submit_button("Submit testimonial", use_container_width=True)
    if submitted:
        if not testimonial_message.strip():
            st.error("Please enter a testimonial message.")
        else:
            # I submit the raw message here and let the backend or fallback flow handle moderation state.
            _, used_demo = submit_testimonial(testimonial_message.strip())
            if used_demo:
                st.success("Thank you. Your testimonial has been received.")
            else:
                st.success("Testimonial submitted for admin review.")
            st.caption("Your feedback will appear after it has been reviewed and activated.")
else:
    st.caption("Log in to submit a testimonial.")
