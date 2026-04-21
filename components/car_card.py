from __future__ import annotations

import html

import streamlit as st


def render_car_card(car: dict, key_prefix: str = "car") -> None:
    """Render a polished vehicle card with a detail-page action."""
    description = html.escape(car["description"])
    title = html.escape(f' {car["name"]}')
    category = html.escape(car["category"])
    specs = [
        f'{car["seats"]} seats',
        car["transmission"],
        car["fuel_type"],
    ]
    specs_html = "".join(f'<span class="fc-chip">{html.escape(item)}</span>' for item in specs)

    st.markdown('<section class="fc-card">', unsafe_allow_html=True)
    st.image(car["image_url"], use_container_width=True)
    st.markdown(f'<span class="fc-card-category">{category}</span>', unsafe_allow_html=True)
    st.markdown(f'<h3 class="fc-card-title">{title}</h3>', unsafe_allow_html=True)
    st.markdown(f'<p class="fc-card-text">{description}</p>', unsafe_allow_html=True)
    st.markdown(f'<div class="fc-card-specs">{specs_html}</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="fc-card-footer">
            <div>
                <div class="fc-price-label">Daily rate</div>
                <div class="fc-price-value">${car["daily_rate"]:.0f}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("View details", key=f'{key_prefix}-{car["id"]}', use_container_width=True):
        # I save the selected car in session state and the URL so the detail page can restore context either way.
        st.session_state["selected_car_id"] = car["id"]
        st.query_params["car_id"] = car["id"]
        st.switch_page("pages/2_Car_Detail.py")
    st.markdown("</section>", unsafe_allow_html=True)
