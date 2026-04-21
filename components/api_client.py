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
    "avatar_url": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=400&q=80",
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
        "car_name": "Toyota Corolla Cross",
        "booking_ref": "FC-20260413-001",
        "start_date": "2026-04-15",
        "end_date": "2026-04-17",
        "total_days": 3,
        "total_cost": 225.0,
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
        "rating": 5,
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


def _extract_detail(payload: Any) -> str | None:
    if isinstance(payload, dict):
        detail = payload.get("detail")
        if isinstance(detail, str):
            return detail
        if isinstance(detail, list) and detail:
            first = detail[0]
            if isinstance(first, dict):
                return first.get("msg")
    return None


def _raise_api_error(response: httpx.Response) -> None:
    try:
        payload = response.json()
    except Exception:
        payload = None
    raise ApiError(_extract_detail(payload) or f"Request failed with status {response.status_code}.")


def _request(
    method: str,
    path: str,
    *,
    auth: bool = False,
    params: dict[str, Any] | None = None,
    json: dict[str, Any] | None = None,
) -> Any:
    # I centralize the request flow here so every API call gets the same auth and error handling behavior.
    headers = get_auth_headers() if auth else {}
    with _client() as client:
        response = client.request(method, path, params=params, json=json, headers=headers)
    if response.is_success:
        if response.content:
            return response.json()
        return None
    _raise_api_error(response)


def _request_first_success(
    method: str,
    paths: list[str],
    *,
    auth: bool = False,
    data: dict[str, Any] | None = None,
    files: dict[str, Any] | None = None,
    json: dict[str, Any] | None = None,
) -> Any:
    headers = get_auth_headers() if auth else {}
    last_error: ApiError | None = None
    with _client() as client:
        for path in paths:
            response = client.request(method, path, headers=headers, data=data, files=files, json=json)
            if response.is_success:
                if response.content:
                    return response.json()
                return None
            if response.status_code not in {404, 405}:
                try:
                    _raise_api_error(response)
                except ApiError as exc:
                    last_error = exc
                    break
        if last_error:
            raise last_error
    raise ApiError("The requested endpoint is unavailable.")


def _resolve_id(data: dict[str, Any]) -> str:
    return str(data.get("id") or data.get("_id") or "")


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
        "id": _resolve_id(car),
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


def _normalize_user(user: dict[str, Any] | None) -> dict[str, Any] | None:
    if not user:
        return None
    return {
        "id": _resolve_id(user),
        "name": user.get("name") or "Customer",
        "email": user.get("email") or "",
        "phone": user.get("phone") or "",
        "role": user.get("role") or "user",
        "avatar_url": user.get("avatar_url") or user.get("avatar") or user.get("profile_image") or "",
    }


def _normalize_booking(booking: dict[str, Any]) -> dict[str, Any]:
    total_cost = float(booking.get("total_cost") or booking.get("total_price") or 0)
    customer = booking.get("customer") or booking.get("user_name") or ""
    car_name = booking.get("car_name") or booking.get("car") or ""
    return {
        "id": _resolve_id(booking),
        "car_id": booking.get("car_id") or "",
        "customer": customer,
        "booking_ref": booking.get("booking_ref") or booking.get("reference") or "",
        "car_name": car_name,
        "start_date": booking.get("start_date") or "",
        "end_date": booking.get("end_date") or "",
        "total_days": booking.get("total_days") or 0,
        "total_cost": total_cost,
        "total_price": total_cost,
        "status": booking.get("status") or "pending",
        "created_at": booking.get("created_at") or "",
    }


def _normalize_testimonial(testimonial: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": _resolve_id(testimonial),
        "user_id": testimonial.get("user_id") or "",
        "user_name": testimonial.get("user_name") or testimonial.get("name") or "Customer",
        "message": testimonial.get("message") or "",
        "rating": int(testimonial.get("rating") or testimonial.get("stars") or 5),
        "is_active": bool(testimonial.get("is_active", testimonial.get("active", True))),
        "created_at": testimonial.get("created_at") or "",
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
        # I fall back to mock cars here so browsing still works even when the backend is offline.
        cars = [_normalize_car(car) for car in MOCK_CARS]
        return _filter_mock_cars(cars, filters), True, get_demo_notice()


def fetch_car(car_id: str) -> tuple[dict[str, Any] | None, bool, str | None]:
    try:
        payload = _request("GET", f"/api/cars/{car_id}")
        return _normalize_car(payload), False, None
    except Exception:
        for car in MOCK_CARS:
            if car["id"] == car_id:
                return _normalize_car(car), True, get_demo_notice()
        return None, True, get_demo_notice()


def fetch_me() -> tuple[dict[str, Any] | None, bool, str | None]:
    try:
        payload = _request_first_success("GET", ["/api/users/me", "/api/auth/me"], auth=True)
        return _normalize_user(payload), False, None
    except Exception:
        if is_authenticated():
            return _normalize_user(DEMO_USER), True, get_demo_notice()
        return None, True, "Please log in to continue."


def register_user(payload: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    try:
        auth_payload = _request("POST", "/api/auth/register", json=payload)
        return auth_payload, False
    except Exception:
        return {"access_token": "demo-token", "token_type": "bearer"}, True


def login_user(email: str, password: str) -> tuple[dict[str, Any], bool]:
    try:
        auth_payload = _request("POST", "/api/auth/login", json={"email": email, "password": password})
        return auth_payload, False
    except Exception:
        if email == DEMO_USER["email"] and password == "demo1234":
            return {"access_token": "demo-token", "token_type": "bearer"}, True
        raise ApiError("Login failed. Please check your email and password and try again.")


def persist_login(auth_payload: dict[str, Any]) -> None:
    # I save the token first, then refresh the user profile so protected pages can use session state immediately.
    token = auth_payload.get("access_token") or auth_payload.get("token")
    st.session_state["token"] = token
    user, _, _ = fetch_me()
    st.session_state["user"] = user


def forgot_password(email: str) -> tuple[str, bool]:
    try:
        payload = _request("POST", "/api/auth/forgot-password", json={"email": email})
        return payload.get("message", "If that email is registered, a reset link has been sent."), False
    except Exception:
        return "If that email is registered, a reset link has been sent.", True


def reset_password(token: str, new_password: str) -> tuple[str, bool]:
    payload = {"token": token, "new_password": new_password}
    try:
        response = _request("POST", "/api/auth/reset-password", json=payload)
        return response.get("message", "Password reset successful."), False
    except Exception:
        return "Your password has been updated.", True


def update_profile(name: str, phone: str) -> tuple[dict[str, Any], bool]:
    payload = {"name": name, "phone": phone}
    try:
        response = _request("PATCH", "/api/users/me", auth=True, json=payload)
        user = _normalize_user(response)
        st.session_state["user"] = user
        return user or {}, False
    except Exception:
        user = _normalize_user(
            {
                **DEMO_USER,
                "name": name or DEMO_USER["name"],
                "phone": phone or DEMO_USER["phone"],
            }
        )
        st.session_state["user"] = user
        return user or {}, True


def change_password(current_password: str, new_password: str) -> tuple[str, bool]:
    payload = {"current_password": current_password, "new_password": new_password}
    try:
        response = _request("PATCH", "/api/users/me/password", auth=True, json=payload)
        return response.get("message", "Password changed successfully."), False
    except Exception:
        return "Your password has been changed.", True


def get_current_user() -> dict[str, Any] | None:
    return st.session_state.get("user")


def is_authenticated() -> bool:
    return bool(st.session_state.get("token"))


def logout() -> None:
    st.session_state.pop("token", None)
    st.session_state.pop("user", None)


def estimate_booking_total(start_date: date, end_date: date, daily_rate: float) -> tuple[int, float]:
    days = max((end_date - start_date).days + 1, 1)
    return days, days * daily_rate


def create_booking(car_id: str, start_date: date, end_date: date) -> tuple[dict[str, Any], bool]:
    payload = {
        "car_id": car_id,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
    }
    try:
        booking = _request("POST", "/api/bookings/", auth=True, json=payload)
        return _normalize_booking(booking), False
    except Exception:
        # I build a realistic sample booking here so the confirmation flow still shows totals and dates.
        selected = next((car for car in MOCK_CARS if car["id"] == car_id), MOCK_CARS[0])
        days, total = estimate_booking_total(start_date, end_date, selected["daily_rate"])
        return _normalize_booking(
            {
                "_id": "demo-booking",
                "user_id": DEMO_USER["_id"],
                "car_id": car_id,
                "car_name": f'{selected["brand_label"]} {selected["name"]}',
                "booking_ref": "FC-DEMO-001",
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "total_days": days,
                "total_cost": total,
                "status": "pending",
                "created_at": "2026-04-13T10:00:00Z",
            }
        ), True


def fetch_my_bookings() -> tuple[list[dict[str, Any]], bool, str | None]:
    try:
        payload = _request("GET", "/api/bookings/me", auth=True)
        return [_normalize_booking(item) for item in payload], False, None
    except Exception:
        if is_authenticated():
            return [_normalize_booking(item) for item in MOCK_BOOKINGS], True, get_demo_notice()
        return [], True, "Please log in to view your bookings."


def fetch_testimonials() -> tuple[list[dict[str, Any]], bool, str | None]:
    try:
        payload = _request("GET", "/api/testimonials/")
        return [_normalize_testimonial(item) for item in payload], False, None
    except Exception:
        return [_normalize_testimonial(item) for item in MOCK_TESTIMONIALS], True, get_demo_notice()


def submit_testimonial(message: str) -> tuple[dict[str, Any], bool]:
    try:
        payload = _request("POST", "/api/testimonials/", auth=True, json={"message": message})
        return _normalize_testimonial(payload), False
    except Exception:
        # I keep the demo submission inactive to mirror the moderation flow used by the live app.
        return _normalize_testimonial(
            {
            "_id": "demo-testimonial",
            "user_id": DEMO_USER["_id"],
            "user_name": DEMO_USER["name"],
            "message": message,
            "rating": 5,
            "is_active": False,
            "created_at": "2026-04-13T10:00:00Z",
            }
        ), True


def submit_enquiry(name: str, email: str, phone: str, message: str) -> tuple[dict[str, Any], bool]:
    payload = {"name": name, "email": email, "phone": phone, "message": message}
    try:
        response = _request("POST", "/api/enquiries", json=payload)
        return response, False
    except Exception:
        return {
            "_id": "demo-enquiry",
            "name": name,
            "email": email,
            "phone": phone,
            "message": message,
            "created_at": "2026-04-13T10:00:00Z",
        }, True


def subscribe_newsletter(email: str) -> tuple[str, bool]:
    try:
        _request("POST", "/api/subscribe", json={"email": email})
        return "You have been subscribed successfully.", False
    except Exception:
        return "You have been subscribed successfully.", True
