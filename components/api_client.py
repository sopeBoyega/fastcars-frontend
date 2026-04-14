"""Configured httpx helpers for API calls."""

from __future__ import annotations

import os
import re
from datetime import date
from typing import Any

import httpx
import streamlit as st


DEMO_USER = {
    "_id": "demo-user",
    "name": "Demo Driver",
    "email": "demo@fastcars.test",
    "phone": "+234 800 000 0000",
    "role": "user",
}

MOCK_CARS = [
    {
        "id": "car-001",
        "brand_id": "toyota",
        "brand_label": "Toyota",
        "name": "Corolla Cross",
        "category": "SUV",
        "description": "A practical crossover with strong fuel economy and room for family trips.",
        "images": [
            "https://images.unsplash.com/photo-1549924231-f129b911e442?auto=format&fit=crop&w=1200&q=80"
        ],
        "daily_rate": 75,
        "seats": 5,
        "transmission": "Automatic",
        "fuel_type": "Petrol",
        "status": "active",
    },
    {
        "id": "car-002",
        "brand_id": "mercedes-benz",
        "brand_label": "Mercedes-Benz",
        "name": "C-Class",
        "category": "Luxury",
        "description": "Comfort-first executive sedan for business travel and polished arrivals.",
        "images": [
            "https://images.unsplash.com/photo-1553440569-bcc63803a83d?auto=format&fit=crop&w=1200&q=80"
        ],
        "daily_rate": 140,
        "seats": 5,
        "transmission": "Automatic",
        "fuel_type": "Petrol",
        "status": "active",
    },
    {
        "id": "car-003",
        "brand_id": "honda",
        "brand_label": "Honda",
        "name": "Civic Touring",
        "category": "Economy",
        "description": "Smooth city handling, refined interior, and excellent value for solo drivers.",
        "images": [
            "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1200&q=80"
        ],
        "daily_rate": 60,
        "seats": 5,
        "transmission": "Automatic",
        "fuel_type": "Petrol",
        "status": "active",
    },
    {
        "id": "car-004",
        "brand_id": "lexus",
        "brand_label": "Lexus",
        "name": "RX 350",
        "category": "Premium",
        "description": "A premium SUV with soft-road confidence and a calm, quiet cabin.",
        "images": [
            "https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?auto=format&fit=crop&w=1200&q=80"
        ],
        "daily_rate": 165,
        "seats": 5,
        "transmission": "Automatic",
        "fuel_type": "Hybrid",
        "status": "active",
    },
]

MOCK_BOOKINGS = [
    {
        "_id": "booking-001",
        "user_id": "demo-user",
        "car_id": "car-001",
        "start_date": "2026-04-15",
        "end_date": "2026-04-17",
        "total_days": 3,
        "total_price": 225.0,
        "status": "pending",
        "created_at": "2026-04-13T10:00:00Z",
    }
]

MOCK_TESTIMONIALS = [
    {
        "_id": "testimonial-001",
        "user_id": "demo-user",
        "user_name": "Demo Driver",
        "message": "Pickup was smooth and the car was exactly as listed.",
        "is_active": True,
        "created_at": "2026-04-13T10:00:00Z",
    }
]


class ApiError(Exception):
    """Raised when an API request fails."""


def get_api_url() -> str:
    """Resolve the FastAPI base URL from Streamlit secrets or environment."""
    if "API_URL" in st.secrets:
        return str(st.secrets["API_URL"]).rstrip("/")
    return os.getenv("API_URL", "http://localhost:8000").rstrip("/")


def get_auth_headers() -> dict[str, str]:
    """Build Authorization headers from session state."""
    token = st.session_state.get("token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def get_demo_notice() -> str:
    """Return a consistent message for mock-backed experiences."""
    return "Some live features are temporarily unavailable, so sample content is being shown."


def _client() -> httpx.Client:
    return httpx.Client(base_url=get_api_url(), timeout=8.0)


def _raise_api_error(response: httpx.Response) -> None:
    try:
        detail = response.json().get("detail")
    except Exception:
        detail = None
    raise ApiError(detail or f"Request failed with status {response.status_code}.")


def _request(
    method: str,
    path: str,
    *,
    auth: bool = False,
    params: dict[str, Any] | None = None,
    json: dict[str, Any] | None = None,
) -> Any:
    headers = get_auth_headers() if auth else {}
    with _client() as client:
        response = client.request(method, path, params=params, json=json, headers=headers)
    if response.is_success:
        if response.content:
            return response.json()
        return None
    _raise_api_error(response)


def _brand_label(brand_id: str | None) -> str:
    if not brand_id:
        return "FastCars"
    return brand_id.replace("-", " ").replace("_", " ").title()


def _clean_car_name(name: str | None) -> str:
    """Strip accidental ObjectId prefixes from car names returned by the API."""
    if not name:
        return "Unnamed Car"
    cleaned = re.sub(r"^[0-9a-fA-F]{24}\s+", "", name.strip())
    return cleaned or "Unnamed Car"


def _normalize_car(car: dict[str, Any]) -> dict[str, Any]:
    images = car.get("images") or []
    return {
        "id": car.get("id") or car.get("_id") or "",
        "brand_id": car.get("brand_id") or "",
        "brand_label": car.get("brand_label") or car.get("brand_name") or _brand_label(car.get("brand_id")),
        "name": _clean_car_name(car.get("name")),
        "category": car.get("category") or "Uncategorised",
        "description": car.get("description") or "No description available yet.",
        "images": images,
        "daily_rate": float(car.get("daily_rate") or 0),
        "seats": int(car.get("seats") or 4),
        "transmission": car.get("transmission") or "Automatic",
        "fuel_type": car.get("fuel_type") or "Petrol",
        "status": car.get("status") or "active",
        "created_at": car.get("created_at"),
        "image_url": images[0] if images else "https://images.unsplash.com/photo-1494976388531-d1058494cdd8?auto=format&fit=crop&w=1200&q=80",
    }


def _filter_mock_cars(cars: list[dict[str, Any]], filters: dict[str, Any]) -> list[dict[str, Any]]:
    brand_id = filters.get("brand_id")
    category = filters.get("category")
    filtered = cars
    if brand_id and brand_id != "All":
        filtered = [car for car in filtered if car["brand_id"] == brand_id]
    if category and category != "All":
        filtered = [car for car in filtered if car["category"] == category]
    return filtered


def fetch_cars(filters: dict[str, Any] | None = None) -> tuple[list[dict[str, Any]], bool, str | None]:
    """Fetch cars using the backend's agreed response shape."""
    filters = filters or {}
    params = {
        "category": None if filters.get("category") in (None, "All") else filters.get("category"),
        "brand_id": None if filters.get("brand_id") in (None, "All") else filters.get("brand_id"),
        "status_filter": filters.get("status_filter", "active"),
    }
    try:
        payload = _request("GET", "/api/cars/", params=params)
        return [_normalize_car(item) for item in payload], False, None
    except Exception:
        cars = [_normalize_car(car) for car in MOCK_CARS]
        return _filter_mock_cars(cars, filters), True, get_demo_notice()


def fetch_car(car_id: str) -> tuple[dict[str, Any] | None, bool, str | None]:
    """Fetch a single car by ID."""
    try:
        payload = _request("GET", f"/api/cars/{car_id}")
        return _normalize_car(payload), False, None
    except Exception:
        for car in MOCK_CARS:
            if car["id"] == car_id:
                return _normalize_car(car), True, get_demo_notice()
        return None, True, get_demo_notice()


def fetch_me() -> tuple[dict[str, Any] | None, bool, str | None]:
    """Fetch the current authenticated user."""
    try:
        payload = _request("GET", "/api/users/me", auth=True)
        return payload, False, None
    except Exception:
        if is_authenticated():
            return DEMO_USER, True, get_demo_notice()
        return None, True, "Please log in to continue."


def register_user(payload: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    """Register a user through the API or a local demo fallback."""
    try:
        auth_payload = _request("POST", "/api/auth/register", json=payload)
        return auth_payload, False
    except Exception:
        return {"access_token": "demo-token", "token_type": "bearer"}, True


def login_user(email: str, password: str) -> tuple[dict[str, Any], bool]:
    """Log a user in through the API or a local demo account."""
    try:
        auth_payload = _request("POST", "/api/auth/login", json={"email": email, "password": password})
        return auth_payload, False
    except Exception:
        if email == DEMO_USER["email"] and password == "demo1234":
            return {"access_token": "demo-token", "token_type": "bearer"}, True
        raise ApiError("Login failed. Please check your email and password and try again.")


def persist_login(auth_payload: dict[str, Any]) -> None:
    """Store auth details in session state and hydrate the user profile."""
    token = auth_payload.get("access_token") or auth_payload.get("token")
    st.session_state["token"] = token
    user, _, _ = fetch_me()
    st.session_state["user"] = user


def get_current_user() -> dict[str, Any] | None:
    """Return the authenticated user snapshot from session state."""
    return st.session_state.get("user")


def is_authenticated() -> bool:
    """Return True when a token is present."""
    return bool(st.session_state.get("token"))


def logout() -> None:
    """Clear the local auth session."""
    st.session_state.pop("token", None)
    st.session_state.pop("user", None)


def estimate_booking_total(start_date: date, end_date: date, daily_rate: float) -> tuple[int, float]:
    """Estimate booking cost from selected dates."""
    days = max((end_date - start_date).days + 1, 1)
    return days, days * daily_rate


def create_booking(car_id: str, start_date: date, end_date: date) -> tuple[dict[str, Any], bool]:
    """Create a booking using the agreed backend payload."""
    payload = {
        "car_id": car_id,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
    }
    try:
        booking = _request("POST", "/api/bookings/", auth=True, json=payload)
        return booking, False
    except Exception:
        days, total = estimate_booking_total(start_date, end_date, next(car["daily_rate"] for car in MOCK_CARS if car["id"] == car_id))
        return {
            "_id": "demo-booking",
            "user_id": DEMO_USER["_id"],
            "car_id": car_id,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "total_days": days,
            "total_price": total,
            "status": "pending",
            "created_at": "2026-04-13T10:00:00Z",
        }, True


def fetch_my_bookings() -> tuple[list[dict[str, Any]], bool, str | None]:
    """Fetch the current user's bookings."""
    try:
        payload = _request("GET", "/api/bookings/me", auth=True)
        return payload, False, None
    except Exception:
        if is_authenticated():
            return MOCK_BOOKINGS, True, get_demo_notice()
        return [], True, "Please log in to view your bookings."


def fetch_testimonials() -> tuple[list[dict[str, Any]], bool, str | None]:
    """Fetch public testimonials."""
    try:
        payload = _request("GET", "/api/testimonials/")
        return payload, False, None
    except Exception:
        return MOCK_TESTIMONIALS, True, get_demo_notice()


def submit_testimonial(message: str) -> tuple[dict[str, Any], bool]:
    """Submit a testimonial for moderation."""
    try:
        payload = _request("POST", "/api/testimonials/", auth=True, json={"message": message})
        return payload, False
    except Exception:
        return {
            "_id": "demo-testimonial",
            "user_id": DEMO_USER["_id"],
            "user_name": DEMO_USER["name"],
            "message": message,
            "is_active": False,
            "created_at": "2026-04-13T10:00:00Z",
        }, True


def submit_enquiry(name: str, email: str, message: str) -> tuple[dict[str, Any], bool]:
    """Submit a public enquiry."""
    payload = {"name": name, "email": email, "message": message}
    try:
        response = _request("POST", "/api/enquiries", json=payload)
        return response, False
    except Exception:
        return {
            "_id": "demo-enquiry",
            "name": name,
            "email": email,
            "message": message,
            "created_at": "2026-04-13T10:00:00Z",
        }, True
