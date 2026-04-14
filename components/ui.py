"""Shared Streamlit layout and styling helpers."""

from __future__ import annotations

import streamlit as st

from components.api_client import get_current_user, is_authenticated, logout


GLOBAL_STYLES = """
<style>
    :root {
        --fc-ink: #13212f;
        --fc-ink-soft: #5d6b78;
        --fc-cream: #f7f1e3;
        --fc-panel: rgba(255, 251, 245, 0.95);
        --fc-line: rgba(19, 33, 47, 0.08);
        --fc-sidebar-top: #111827;
        --fc-sidebar-bottom: #1e293b;
        --fc-accent: #f97316;
        --fc-accent-strong: #ea580c;
        --fc-accent-soft: rgba(249, 115, 22, 0.14);
        --fc-success-soft: rgba(16, 185, 129, 0.18);
    }
    .stApp {
        background:
            radial-gradient(circle at top right, rgba(249, 115, 22, 0.20), transparent 26%),
            radial-gradient(circle at left center, rgba(255, 209, 102, 0.24), transparent 24%),
            linear-gradient(180deg, #fff9ef 0%, #f8f1e4 48%, #f4ebdd 100%);
        color: var(--fc-ink);
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2rem;
    }
    [data-testid="stSidebarNav"] {
        display: none;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, var(--fc-sidebar-top), var(--fc-sidebar-bottom));
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    [data-testid="stSidebar"] * {
        color: #f8fafc;
    }
    [data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.08);
    }
    [data-testid="stSidebar"] .stAlert {
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
    }
    [data-testid="stSidebar"] .stSuccess {
        background: var(--fc-success-soft);
    }
    [data-testid="stSidebar"] .stInfo {
        background: rgba(59, 130, 246, 0.16);
    }
    [data-testid="stSidebar"] button[kind="secondary"] {
        border-radius: 14px;
        border: 1px solid rgba(249, 115, 22, 0.55);
        background: rgba(249, 115, 22, 0.10);
    }
    [data-testid="stSidebar"] button[kind="secondary"]:hover {
        border-color: var(--fc-accent);
        background: rgba(249, 115, 22, 0.22);
        color: white;
    }
    [data-testid="stSidebar"] [data-testid="stPageLink"] a {
        border-radius: 14px;
        padding: 0.35rem 0.5rem;
        transition: background 0.2s ease, color 0.2s ease;
    }
    [data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
        background: rgba(255, 255, 255, 0.08);
    }
    [data-testid="stSidebar"] [data-testid="stPageLink-NavLinkActive"] a,
    [data-testid="stSidebar"] [data-testid="stPageLink"].st-emotion-cache-1rtdyuf a {
        background: linear-gradient(90deg, rgba(249, 115, 22, 0.28), rgba(249, 115, 22, 0.12));
        color: white;
        font-weight: 700;
    }
    .hero-wrap {
        padding: 1.5rem 1.6rem;
        border-radius: 24px;
        background:
            linear-gradient(135deg, rgba(19, 33, 47, 0.98), rgba(124, 45, 18, 0.88)),
            linear-gradient(180deg, rgba(255, 255, 255, 0.04), transparent);
        color: #fff8ef;
        box-shadow: 0 18px 60px rgba(44, 32, 18, 0.18);
        margin-bottom: 1.25rem;
    }
    .eyebrow {
        text-transform: uppercase;
        letter-spacing: 0.16rem;
        font-size: 0.72rem;
        opacity: 0.75;
        margin-bottom: 0.4rem;
    }
    .car-card {
        background: var(--fc-panel);
        border: 1px solid var(--fc-line);
        border-radius: 22px;
        padding: 0.9rem;
        box-shadow: 0 20px 44px rgba(77, 52, 25, 0.08);
        min-height: 100%;
    }
    .car-card img {
        border-radius: 16px;
    }
    .car-card h3 {
        color: var(--fc-ink);
        line-height: 1.12;
        margin-top: 0.35rem;
    }
    .car-card p, .car-card .stCaption {
        color: var(--fc-ink-soft);
    }
    .car-card-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        margin-top: 0.8rem;
    }
    .daily-rate {
        font-weight: 700;
        color: var(--fc-accent-strong);
        font-size: 1.05rem;
    }
    .stButton > button {
        border-radius: 14px;
        border: 1px solid transparent;
        background: linear-gradient(135deg, var(--fc-ink), #1f3042);
        color: #fff8ef;
        font-weight: 600;
    }
    .stButton > button:hover {
        border-color: var(--fc-accent);
        color: white;
        background: linear-gradient(135deg, var(--fc-accent-strong), var(--fc-accent));
    }
</style>
"""


def initialize_page(title: str, icon: str, layout: str = "centered") -> None:
    """Set base Streamlit config and app session defaults."""
    st.set_page_config(page_title=title, page_icon=icon, layout=layout)
    if "filters" not in st.session_state:
        st.session_state["filters"] = {"brand_id": "All", "category": "All", "status_filter": "active"}
    if "token" not in st.session_state:
        st.session_state["token"] = None
    if "user" not in st.session_state:
        st.session_state["user"] = None
    st.markdown(GLOBAL_STYLES, unsafe_allow_html=True)


def render_sidebar() -> None:
    """Render app-wide sidebar content."""
    user = get_current_user()
    with st.sidebar:
        st.title("FastCars")
        st.caption("Drive your next trip in comfort.")
        if is_authenticated() and user:
            st.success(f'Signed in as {user.get("name", user.get("email", "User"))}')
            if st.button("Log out", use_container_width=True):
                logout()
                st.rerun()
        else:
            st.info("Sign in or create an account to manage bookings and save your details.")
        st.divider()
        st.page_link("app.py", label="Home", icon="🏁")
        st.page_link("pages/1_Browse_Cars.py", label="Browse Cars", icon="🚘")
        st.page_link("pages/2_Car_Detail.py", label="Car Detail", icon="🔎")
        st.page_link("pages/3_Register.py", label="Register", icon="📝")
        st.page_link("pages/4_Login.py", label="Login", icon="🔐")
        st.page_link("pages/5_Book_Car.py", label="Book Car", icon="📅")
        st.page_link("pages/6_Contact.py", label="Contact", icon="✉️")
        st.page_link("pages/7_My_Bookings.py", label="My Bookings", icon="🧾")
        st.page_link("pages/8_Profile.py", label="Profile", icon="👤")
        st.page_link("pages/9_Testimonials.py", label="Testimonials", icon="💬")


def section_intro(eyebrow: str, title: str, description: str) -> None:
    """Render a styled section intro block."""
    st.markdown(
        f"""
        <section class="hero-wrap">
            <div class="eyebrow">{eyebrow}</div>
            <h1>{title}</h1>
            <p>{description}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def require_auth(message: str = "Please log in to continue.") -> None:
    """Stop page execution if the user is not authenticated."""
    if not is_authenticated():
        st.warning(message)
        st.stop()
