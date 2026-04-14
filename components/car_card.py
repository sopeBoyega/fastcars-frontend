"""Reusable car card render function."""

from __future__ import annotations

import streamlit as st


def render_car_card(car: dict, key_prefix: str = "car") -> None:
    """Render a compact vehicle card with a detail-page action."""
    st.markdown('<div class="car-card">', unsafe_allow_html=True)
    st.image(car["image_url"], use_container_width=True)
    st.caption(car["category"])
    st.subheader(f' {car["name"]}')

    st.write(car["description"])
    specs = f'{car["seats"]} seats • {car["transmission"]} • {car["fuel_type"]}'
    st.caption(specs)
    footer_left, footer_right = st.columns([1, 1])
    with footer_left:
        st.markdown(f'<span class="daily-rate">${car["daily_rate"]:.0f}/day</span>', unsafe_allow_html=True)
    with footer_right:
        if st.button("View details", key=f'{key_prefix}-{car["id"]}', use_container_width=True):
            st.session_state["selected_car_id"] = car["id"]
            st.switch_page("pages/2_Car_Detail.py")
    st.markdown("</div>", unsafe_allow_html=True)
