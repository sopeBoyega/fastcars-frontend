"""Shared Streamlit layout and styling helpers."""

from __future__ import annotations

import html

import streamlit as st

from components.api_client import get_current_user, is_authenticated, logout


GLOBAL_STYLES = """
<style>
    :root {
        --fc-bg: #f4f7fb;
        --fc-bg-elevated: rgba(255, 255, 255, 0.92);
        --fc-surface: #ffffff;
        --fc-surface-strong: #f9fbff;
        --fc-border: rgba(15, 23, 42, 0.08);
        --fc-border-strong: rgba(37, 99, 235, 0.18);
        --fc-shadow: 0 24px 60px rgba(15, 23, 42, 0.08);
        --fc-shadow-soft: 0 14px 34px rgba(15, 23, 42, 0.05);
        --fc-text: #0f172a;
        --fc-text-soft: #475569;
        --fc-text-faint: #64748b;
        --fc-accent: #2563eb;
        --fc-accent-strong: #1d4ed8;
        --fc-accent-soft: rgba(37, 99, 235, 0.10);
        --fc-success-soft: rgba(22, 163, 74, 0.12);
        --fc-warning-soft: rgba(245, 158, 11, 0.14);
        --fc-radius-xl: 28px;
        --fc-radius-lg: 22px;
        --fc-radius-md: 16px;
        --fc-content-width: 1220px;
    }

    .stApp {
        background:
            radial-gradient(circle at top left, rgba(37, 99, 235, 0.09), transparent 28%),
            radial-gradient(circle at bottom right, rgba(14, 165, 233, 0.08), transparent 24%),
            linear-gradient(180deg, #f8fbff 0%, #f4f7fb 44%, #eef3f9 100%);
        color: var(--fc-text);
    }

    .block-container {
        max-width: var(--fc-content-width);
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        padding-left: 2rem;
        padding-right: 2rem;
    }

    @media (max-width: 900px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
            padding-top: 1rem;
        }
    }

    h1, h2, h3, h4, h5, h6, p, div, span, label {
        color: var(--fc-text);
        font-family: "Aptos", "Segoe UI Variable", "Segoe UI", sans-serif;
    }

    p {
        color: var(--fc-text-soft);
        line-height: 1.55;
    }

    [data-testid="stSidebarNav"] {
        display: none;
    }

    [data-testid="stSidebar"] {
        background:
            linear-gradient(180deg, rgba(255, 255, 255, 0.96), rgba(244, 248, 255, 0.98));
        border-right: 1px solid var(--fc-border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1rem;
    }

    [data-testid="stSidebar"] * {
        color: var(--fc-text);
    }

    [data-testid="stSidebar"] .stAlert {
        border-radius: 18px;
        border: 1px solid var(--fc-border);
        background: rgba(255, 255, 255, 0.7);
    }

    [data-testid="stSidebar"] hr {
        border-color: var(--fc-border);
    }

    [data-testid="stSidebar"] [data-testid="stPageLink"] a {
        border-radius: 14px;
        padding: 0.45rem 0.65rem;
        transition: background 0.18s ease, color 0.18s ease, transform 0.18s ease;
    }

    [data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
        background: rgba(37, 99, 235, 0.08);
        color: var(--fc-accent-strong);
        transform: translateX(2px);
    }

    [data-testid="stSidebar"] [data-testid="stPageLink-NavLinkActive"] a,
    [data-testid="stSidebar"] [data-testid="stPageLink"].st-emotion-cache-1rtdyuf a {
        background: linear-gradient(135deg, rgba(37, 99, 235, 0.14), rgba(14, 165, 233, 0.10));
        color: var(--fc-accent-strong);
        font-weight: 700;
        border: 1px solid var(--fc-border-strong);
    }

    .fc-sidebar-brand {
        padding: 0.25rem 0 1rem;
    }

    .fc-sidebar-kicker {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.32rem 0.65rem;
        border-radius: 999px;
        background: rgba(37, 99, 235, 0.08);
        color: var(--fc-accent-strong);
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
    }

    .fc-sidebar-title {
        margin: 0.9rem 0 0.35rem;
        font-size: 1.65rem;
        font-weight: 800;
        letter-spacing: -0.03em;
    }

    .fc-sidebar-text {
        margin: 0;
        color: var(--fc-text-soft);
        font-size: 0.95rem;
        line-height: 1.55;
    }

    .fc-hero {
        position: relative;
        overflow: hidden;
        padding: 2rem;
        border-radius: var(--fc-radius-xl);
        background:
            linear-gradient(135deg, rgba(255, 255, 255, 0.96), rgba(244, 249, 255, 0.95));
        border: 1px solid rgba(255, 255, 255, 0.7);
        box-shadow: var(--fc-shadow);
        margin-bottom: 1.35rem;
    }

    .fc-hero::after {
        content: "";
        position: absolute;
        inset: auto -4rem -4rem auto;
        width: 220px;
        height: 220px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(37, 99, 235, 0.16), transparent 68%);
        pointer-events: none;
    }

    .fc-hero-kicker {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.38rem 0.75rem;
        border-radius: 999px;
        background: rgba(37, 99, 235, 0.08);
        color: var(--fc-accent-strong);
        font-size: 0.76rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 1rem;
    }

    .fc-hero-title {
        margin: 0;
        max-width: 12ch;
        font-size: clamp(2.2rem, 4vw, 3.7rem);
        line-height: 0.98;
        letter-spacing: -0.05em;
        font-weight: 800;
    }

    .fc-hero-text {
        margin: 1rem 0 0;
        max-width: 62ch;
        font-size: 1.02rem;
        color: var(--fc-text-soft);
    }

    .fc-hero-meta {
        display: flex;
        flex-wrap: wrap;
        gap: 0.65rem;
        margin-top: 1.35rem;
    }

    .fc-chip {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.46rem 0.8rem;
        border-radius: 999px;
        background: rgba(15, 23, 42, 0.04);
        color: var(--fc-text-soft);
        font-size: 0.86rem;
        font-weight: 600;
    }

    .fc-panel {
        background: var(--fc-bg-elevated);
        border: 1px solid var(--fc-border);
        border-radius: var(--fc-radius-lg);
        box-shadow: var(--fc-shadow-soft);
        padding: 1.25rem;
    }

    .fc-panel-compact {
        padding: 1rem 1.05rem;
    }

    .fc-panel-title {
        margin: 0;
        font-size: 1.05rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    .fc-panel-text {
        margin: 0.45rem 0 0;
        color: var(--fc-text-soft);
        font-size: 0.95rem;
    }

    .fc-kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
        gap: 0.9rem;
        margin: 1rem 0 1.25rem;
    }

    .fc-kpi {
        padding: 1rem 1.05rem;
        border-radius: 18px;
        border: 1px solid var(--fc-border);
        background: rgba(255, 255, 255, 0.9);
    }

    .fc-kpi-label {
        color: var(--fc-text-faint);
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.35rem;
    }

    .fc-kpi-value {
        font-size: 1.5rem;
        font-weight: 800;
        letter-spacing: -0.03em;
    }

    .fc-section-label {
        margin: 0 0 0.35rem;
        color: var(--fc-text-faint);
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 700;
    }

    .fc-section-title {
        margin: 0;
        font-size: 1.45rem;
        letter-spacing: -0.03em;
        font-weight: 750;
    }

    .fc-section-text {
        margin: 0.45rem 0 0;
        max-width: 64ch;
        color: var(--fc-text-soft);
    }

    .fc-card {
        background: rgba(255, 255, 255, 0.93);
        border: 1px solid var(--fc-border);
        border-radius: 22px;
        padding: 0.95rem;
        box-shadow: var(--fc-shadow-soft);
        overflow: hidden;
    }

    .fc-card img {
        border-radius: 18px;
    }

    .fc-card-category {
        display: inline-flex;
        align-items: center;
        padding: 0.34rem 0.62rem;
        border-radius: 999px;
        background: rgba(37, 99, 235, 0.08);
        color: var(--fc-accent-strong);
        font-size: 0.76rem;
        font-weight: 700;
        margin-top: 0.9rem;
    }

    .fc-card-title {
        margin: 0.65rem 0 0;
        font-size: 1.15rem;
        letter-spacing: -0.02em;
        font-weight: 750;
    }

    .fc-card-text {
        margin: 0.5rem 0 0;
        color: var(--fc-text-soft);
        font-size: 0.93rem;
        line-height: 1.55;
        min-height: 4.35rem;
    }

    .fc-card-specs {
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
        margin-top: 0.85rem;
    }

    .fc-card-footer {
        display: flex;
        align-items: end;
        justify-content: space-between;
        gap: 0.75rem;
        margin-top: 1rem;
    }

    .fc-price-label {
        font-size: 0.75rem;
        color: var(--fc-text-faint);
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }

    .fc-price-value {
        font-size: 1.35rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        color: var(--fc-text);
    }

    .fc-muted {
        color: var(--fc-text-faint);
    }

    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stBaseButton-secondary"] {
        min-height: 2.9rem;
        border-radius: 14px;
        border: 1px solid rgba(37, 99, 235, 0.18);
        background: linear-gradient(135deg, var(--fc-accent), var(--fc-accent-strong));
        color: white;
        font-weight: 700;
        box-shadow: 0 10px 24px rgba(37, 99, 235, 0.18);
        transition: transform 0.18s ease, box-shadow 0.18s ease, filter 0.18s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    [data-testid="stBaseButton-secondary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 16px 28px rgba(37, 99, 235, 0.24);
        filter: brightness(1.02);
    }

    .stTextInput input,
    .stTextArea textarea,
    .stDateInput input,
    .stSelectbox [data-baseweb="select"] > div,
    .stMultiSelect [data-baseweb="select"] > div {
        border-radius: 14px !important;
        border-color: var(--fc-border) !important;
        background: rgba(255, 255, 255, 0.92) !important;
        color: var(--fc-text) !important;
    }

    .stTextInput input:focus,
    .stTextArea textarea:focus,
    .stDateInput input:focus {
        border-color: rgba(37, 99, 235, 0.34) !important;
        box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.10) !important;
    }

    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.92);
        border: 1px solid var(--fc-border);
        border-radius: 18px;
        padding: 1rem 1rem 0.9rem;
        box-shadow: var(--fc-shadow-soft);
    }

    [data-testid="stMetricLabel"] {
        color: var(--fc-text-faint);
    }

    [data-testid="stMetricValue"] {
        color: var(--fc-text);
        letter-spacing: -0.03em;
    }

    .stAlert {
        border-radius: 16px;
        border: 1px solid var(--fc-border);
    }

    .stDataFrame, .stTable {
        border-radius: 18px;
        overflow: hidden;
        border: 1px solid var(--fc-border);
        box-shadow: var(--fc-shadow-soft);
    }

    .stForm {
        background: transparent;
        border: 0;
    }

    [data-testid="stVerticalBlock"] > [style*="flex-direction: column;"] > [data-testid="element-container"] {
        margin-bottom: 0.35rem;
    }
</style>
"""


def initialize_page(title: str, icon: str, layout: str = "centered") -> None:
    """Set base Streamlit config and app session defaults."""
    st.set_page_config(page_title=title, page_icon=icon, layout=layout)
    if "filters" not in st.session_state:
        # I store the browsing filters in session state so users do not lose their shortlist between pages.
        st.session_state["filters"] = {"brand_id": "All", "category": "All", "status_filter": "active"}
    if "token" not in st.session_state:
        st.session_state["token"] = None
    if "user" not in st.session_state:
        st.session_state["user"] = None
    if "selected_car_id" not in st.session_state:
        st.session_state["selected_car_id"] = ""
    if "selected_booking_car_id" not in st.session_state:
        st.session_state["selected_booking_car_id"] = ""
    if "booking_dates" not in st.session_state:
        # I keep the booking dates here so the detail and booking pages can hand off smoothly.
        st.session_state["booking_dates"] = {}
    st.markdown(GLOBAL_STYLES, unsafe_allow_html=True)


def render_sidebar() -> None:
    """Render app-wide sidebar content."""
    user = get_current_user()
    with st.sidebar:
        st.markdown(
            """
            <div class="fc-sidebar-brand">
                <span class="fc-sidebar-kicker">FastCars</span>
                <h2 class="fc-sidebar-title">Premium booking, minus the friction.</h2>
                <p class="fc-sidebar-text">Browse, book, and manage every trip from one calm, polished workspace.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if is_authenticated() and user:
            st.success(f'Signed in as {user.get("name", user.get("email", "User"))}')
            if st.button("Log out", use_container_width=True):
                # I rerun after logout so every protected page reflects the signed-out state immediately.
                logout()
                st.rerun()
        else:
            st.info("Sign in to book faster, manage reservations, and keep your details saved.")
        st.divider()
        st.page_link("app.py", label="Overview", icon="🚘")
        st.page_link("pages/1_Browse_Cars.py", label="Browse Cars", icon="🚘")
        st.page_link("pages/2_Car_Detail.py", label="Car Detail", icon="🔎")
        st.page_link("pages/5_Book_Car.py", label="Book Car", icon="📅")
        st.page_link("pages/7_My_Bookings.py", label="My Bookings", icon="🧾")
        st.page_link("pages/8_Profile.py", label="Profile", icon="👤")
        st.page_link("pages/9_Testimonials.py", label="Testimonials", icon="💬")
        st.page_link("pages/6_Contact.py", label="Contact", icon="✉️")
        st.divider()
        st.page_link("pages/3_Register.py", label="Register", icon="📝")
        st.page_link("pages/4_Login.py", label="Login", icon="🔐")
        st.page_link("pages/10_Forgot_Password.py", label="Forgot Password", icon="🔑")


def section_intro(eyebrow: str, title: str, description: str, meta: list[str] | None = None) -> None:
    """Render a styled section intro block."""
    safe_eyebrow = html.escape(eyebrow)
    safe_title = html.escape(title)
    safe_description = html.escape(description)
    meta_html = ""
    if meta:
        chips = "".join(f'<span class="fc-chip">{html.escape(item)}</span>' for item in meta)
        meta_html = f'<div class="fc-hero-meta">{chips}</div>'
    st.markdown(
        f"""
        <section class="fc-hero">
            <div class="fc-hero-kicker">{safe_eyebrow}</div>
            <h1 class="fc-hero-title">{safe_title}</h1>
            <p class="fc-hero-text">{safe_description}</p>
            {meta_html}
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_panel(title: str, text: str, *, eyebrow: str | None = None, compact: bool = False) -> None:
    """Render a reusable elevated panel."""
    classes = "fc-panel fc-panel-compact" if compact else "fc-panel"
    eyebrow_html = f'<p class="fc-section-label">{html.escape(eyebrow)}</p>' if eyebrow else ""
    st.markdown(
        f"""
        <section class="{classes}">
            {eyebrow_html}
            <h3 class="fc-panel-title">{html.escape(title)}</h3>
            <p class="fc-panel-text">{html.escape(text)}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_strip(items: list[tuple[str, str]]) -> None:
    """Render a compact KPI strip."""
    cards = "".join(
        f"""
        <div class="fc-kpi">
            <div class="fc-kpi-label">{html.escape(label)}</div>
            <div class="fc-kpi-value">{html.escape(value)}</div>
        </div>
        """
        for label, value in items
    )
    st.markdown(f'<section class="fc-kpi-grid">{cards}</section>', unsafe_allow_html=True)


def render_section_header(label: str, title: str, description: str) -> None:
    """Render a page subsection heading."""
    st.markdown(
        f"""
        <section style="margin: 0.25rem 0 1rem;">
            <p class="fc-section-label">{html.escape(label)}</p>
            <h2 class="fc-section-title">{html.escape(title)}</h2>
            <p class="fc-section-text">{html.escape(description)}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def require_auth(message: str = "Please log in to continue.") -> None:
    """Stop page execution if the user is not authenticated."""
    if not is_authenticated():
        # I stop the page here so protected content never renders before authentication is confirmed.
        st.warning(message)
        st.stop()
