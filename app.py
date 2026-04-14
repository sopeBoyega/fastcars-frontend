"""Entry point for the FastCars customer Streamlit app."""

from components.ui import initialize_page, render_sidebar, section_intro


initialize_page(
    title="FastCars",
    icon="🚗",
    layout="wide",
)
render_sidebar()

section_intro(
    eyebrow="Fast Cars",
    title="Rent the right car without the back-and-forth.",
    description=(
        "Browse available vehicles, compare categories, and book with confidence "
        "from one simple dashboard."
    ),
)
