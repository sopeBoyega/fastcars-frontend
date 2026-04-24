# utils/api.py
from __future__ import annotations

import os
import re
from datetime import date
from typing import Any

import requests
from flask import current_app, session

DEFAULT_API_URL = "http://fastcars-backend.onrender.com"


class ApiError(Exception):
    """Raised when an API request fails."""

    def __init__(self, message: str, *, status_code: int | None = None, payload: Any = None) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.payload = payload

    def __str__(self) -> str:
        return self.message


def get_api_url() -> str:
    return (current_app.config.get("API_URL") or os.getenv("API_URL", DEFAULT_API_URL)).rstrip("/")


def get_auth_headers() -> dict[str, str]:
    token = session.get("token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def normalize_email(value: str) -> str:
    return value.strip().lower()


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


def _handle_response(response: requests.Response) -> Any:
    if response.ok:
        if response.content:
            return response.json()
        return None
    try:
        payload = response.json()
    except ValueError:
        payload = None
    raise ApiError(
        _extract_detail(payload) or f"Request failed with status {response.status_code}.",
        status_code=response.status_code,
        payload=payload,
    )


def _request(
    method: str,
    path: str,
    *,
    auth: bool = False,
    params: dict[str, Any] | None = None,
    json: dict[str, Any] | None = None,
    data: dict[str, Any] | None = None,
    files: dict[str, Any] | None = None,
) -> Any:
    headers = get_auth_headers() if auth else {}
    try:
        response = requests.request(
            method,
            f"{get_api_url()}{path}",
            params=params,
            json=json,
            data=data,
            files=files,
            headers=headers,
            timeout=8,
        )
    except requests.RequestException as exc:
        raise ApiError("Unable to reach the FAST CARS service right now. Please try again.") from exc
    return _handle_response(response)


def _request_first_success(
    method: str,
    paths: list[str],
    *,
    auth: bool = False,
    params: dict[str, Any] | None = None,
    json: dict[str, Any] | None = None,
    data: dict[str, Any] | None = None,
    files: dict[str, Any] | None = None,
) -> Any:
    headers = get_auth_headers() if auth else {}
    last_error: ApiError | None = None
    for path in paths:
        try:
            response = requests.request(
                method,
                f"{get_api_url()}{path}",
                params=params,
                json=json,
                data=data,
                files=files,
                headers=headers,
                timeout=8,
            )
        except requests.RequestException as exc:
            raise ApiError("Unable to reach the FAST CARS service right now. Please try again.") from exc

        if response.ok:
            return _handle_response(response)
        if response.status_code not in {404, 405}:
            try:
                _handle_response(response)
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
    return {
        "id": _resolve_id(booking),
        "car_id": booking.get("car_id") or "",
        "customer": booking.get("customer") or booking.get("user_name") or "",
        "booking_ref": booking.get("booking_ref") or booking.get("reference") or "",
        "car_name": booking.get("car_name") or booking.get("car") or "",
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


def fetch_cars(filters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    filters = filters or {}
    params = {
        "category": None if filters.get("category") in (None, "All") else filters.get("category"),
        "brand_id": None if filters.get("brand_id") in (None, "All") else filters.get("brand_id"),
        "status_filter": filters.get("status_filter", "active"),
    }
    payload = _request("GET", "/api/cars/", params=params)
    return [_normalize_car(item) for item in payload]


def fetch_car(car_id: str) -> dict[str, Any] | None:
    payload = _request("GET", f"/api/cars/{car_id}")
    return _normalize_car(payload) if payload else None


def fetch_me() -> dict[str, Any] | None:
    payload = _request_first_success("GET", ["/api/users/me", "/api/auth/me"], auth=True)
    user = _normalize_user(payload)
    session["user"] = user
    return user


def register_user(payload: dict[str, Any]) -> dict[str, Any]:
    request_payload = dict(payload)
    request_payload["email"] = normalize_email(str(request_payload.get("email", "")))
    return _request("POST", "/api/auth/register", json=request_payload)


def verify_registration_otp(email: str, otp: str) -> dict[str, Any]:
    return _request(
        "POST",
        "/api/auth/register/verify-otp",
        json={"email": normalize_email(email), "otp": otp.strip()},
    )


def resend_registration_otp(email: str) -> dict[str, Any]:
    return _request(
        "POST",
        "/api/auth/register/resend-otp",
        json={"email": normalize_email(email)},
    )


def login_user(email: str, password: str) -> dict[str, Any]:
    return _request("POST", "/api/auth/login", json={"email": normalize_email(email), "password": password})


def persist_login(auth_payload: dict[str, Any]) -> None:
    token = auth_payload.get("access_token") or auth_payload.get("token")
    session["token"] = token
    session["user"] = fetch_me()


def forgot_password(email: str) -> str:
    payload = _request("POST", "/api/auth/forgot-password", json={"email": normalize_email(email)})
    return payload.get("message", "If that email is registered, a reset link has been sent.")


def reset_password(token: str, new_password: str) -> str:
    payload = _request("POST", "/api/auth/reset-password", json={"token": token, "new_password": new_password})
    return payload.get("message", "Password reset successful.")


def update_profile(name: str, phone: str) -> dict[str, Any]:
    response = _request("PATCH", "/api/users/me", auth=True, json={"name": name, "phone": phone})
    user = _normalize_user(response)
    session["user"] = user
    return user or {}


def change_password(current_password: str, new_password: str) -> str:
    response = _request(
        "PATCH",
        "/api/users/me/password",
        auth=True,
        json={"current_password": current_password, "new_password": new_password},
    )
    return response.get("message", "Password changed successfully.")


def get_current_user() -> dict[str, Any] | None:
    return session.get("user")


def is_authenticated() -> bool:
    return bool(session.get("token"))


def logout() -> None:
    session.clear()


def estimate_booking_total(start_date: date, end_date: date, daily_rate: float) -> tuple[int, float]:
    days = max((end_date - start_date).days + 1, 1)
    return days, days * daily_rate


def create_booking(car_id: str, start_date: date, end_date: date) -> dict[str, Any]:
    payload = {"car_id": car_id, "start_date": start_date.isoformat(), "end_date": end_date.isoformat()}
    booking = _request("POST", "/api/bookings/", auth=True, json=payload)
    return _normalize_booking(booking)


def fetch_my_bookings() -> list[dict[str, Any]]:
    payload = _request("GET", "/api/bookings/me", auth=True)
    return [_normalize_booking(item) for item in payload]


def fetch_testimonials() -> list[dict[str, Any]]:
    payload = _request("GET", "/api/testimonials/")
    return [_normalize_testimonial(item) for item in payload]


def submit_testimonial(message: str) -> dict[str, Any]:
    payload = _request("POST", "/api/testimonials/", auth=True, json={"message": message})
    return _normalize_testimonial(payload)


def submit_enquiry(name: str, email: str, phone: str, message: str) -> dict[str, Any]:
    return _request(
        "POST",
        "/api/enquiries",
        json={"name": name, "email": normalize_email(email), "phone": phone, "message": message},
    )


def subscribe_to_newsletter(email: str) -> dict[str, Any]:
    return _request_first_success(
        "POST",
        ["/api/newsletter/subscribe", "/api/subscribe"],
        json={"email": normalize_email(email)},
    )
