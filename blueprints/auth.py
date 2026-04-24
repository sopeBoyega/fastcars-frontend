# blueprints/auth.py
from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from utils.api import (
    ApiError,
    forgot_password,
    login_user,
    logout,
    normalize_email,
    persist_login,
    register_user,
    resend_registration_otp,
    reset_password,
    verify_registration_otp,
)


auth_bp = Blueprint("auth", __name__)
VERIFY_EMAIL_MESSAGE = "Please verify your email before logging in"
PENDING_VERIFICATION_EMAIL_KEY = "pending_verification_email"
PENDING_VERIFICATION_EXPIRES_KEY = "pending_verification_expires_in_minutes"
PENDING_VERIFICATION_NEXT_KEY = "pending_verification_next"


def _requested_next() -> str | None:
    target = request.args.get("next", "").strip()
    return target or None


def _redirect_target() -> str:
    return _requested_next() or url_for("cars.listing")


def _verification_redirect_target() -> str:
    return session.get(PENDING_VERIFICATION_NEXT_KEY) or url_for("cars.listing")


def _pending_verification_email() -> str:
    return session.get(PENDING_VERIFICATION_EMAIL_KEY, "").strip()


def _pending_verification_expires_in_minutes() -> int | None:
    expires_in_minutes = session.get(PENDING_VERIFICATION_EXPIRES_KEY)
    return expires_in_minutes if isinstance(expires_in_minutes, int) else None


def _store_pending_verification(
    email: str,
    *,
    next_url: str | None = None,
    expires_in_minutes: int | None = None,
) -> str:
    normalized = normalize_email(email)
    session[PENDING_VERIFICATION_EMAIL_KEY] = normalized
    if next_url:
        session[PENDING_VERIFICATION_NEXT_KEY] = next_url
    else:
        session.pop(PENDING_VERIFICATION_NEXT_KEY, None)
    if isinstance(expires_in_minutes, int):
        session[PENDING_VERIFICATION_EXPIRES_KEY] = expires_in_minutes
    else:
        session.pop(PENDING_VERIFICATION_EXPIRES_KEY, None)
    return normalized


def _clear_pending_verification() -> None:
    session.pop(PENDING_VERIFICATION_EMAIL_KEY, None)
    session.pop(PENDING_VERIFICATION_EXPIRES_KEY, None)
    session.pop(PENDING_VERIFICATION_NEXT_KEY, None)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if "token" in session:
        return redirect(url_for("cars.listing"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("Name, email, and password are required.", "error")
        elif password != confirm_password:
            flash("Passwords do not match.", "error")
        else:
            try:
                registration_payload = register_user(
                    {"name": name, "email": email, "phone": phone, "password": password}
                )
            except ApiError as exc:
                flash(str(exc), "error")
            else:
                registration_data = registration_payload if isinstance(registration_payload, dict) else {}
                verification_email = _store_pending_verification(
                    registration_data.get("email") or email,
                    next_url=_requested_next(),
                    expires_in_minutes=registration_data.get("expires_in_minutes"),
                )
                flash(
                    registration_data.get("message", "Verification code sent to your email."),
                    "success",
                )
                flash(f"Enter the code we sent to {verification_email}.", "info")
                return redirect(url_for("auth.verify_registration"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "token" in session:
        return redirect(url_for("cars.listing"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter both your email and password.", "error")
        else:
            try:
                auth_payload = login_user(email, password)
                persist_login(auth_payload)
            except ApiError as exc:
                if exc.status_code == 403 and str(exc) == VERIFY_EMAIL_MESSAGE:
                    verification_email = _store_pending_verification(email, next_url=_redirect_target())
                    flash("Verify your email to finish signing in.", "info")
                    flash(f"Enter the code sent to {verification_email}.", "info")
                    return redirect(url_for("auth.verify_registration"))
                flash(str(exc), "error")
            else:
                _clear_pending_verification()
                flash("Login successful.", "success")
                return redirect(_redirect_target())

    return render_template("auth/login.html")


@auth_bp.route("/register/verify", methods=["GET", "POST"])
def verify_registration():
    if "token" in session:
        return redirect(url_for("cars.listing"))

    pending_email = _pending_verification_email()
    if request.method == "POST":
        action = request.form.get("action", "verify").strip().lower()
        email = pending_email or normalize_email(request.form.get("email", ""))

        if not email:
            flash("Start with registration so we know where to send your verification code.", "error")
            return redirect(url_for("auth.register"))

        if action == "resend":
            try:
                resend_payload = resend_registration_otp(email)
            except ApiError as exc:
                flash(str(exc), "error")
            else:
                resend_data = resend_payload if isinstance(resend_payload, dict) else {}
                verification_email = _store_pending_verification(
                    resend_data.get("email") or email,
                    next_url=session.get(PENDING_VERIFICATION_NEXT_KEY),
                    expires_in_minutes=resend_data.get("expires_in_minutes"),
                )
                flash(
                    resend_data.get("message", "A fresh verification code has been sent."),
                    "success",
                )
                flash(f"Check {verification_email} for the new code.", "info")
                return redirect(url_for("auth.verify_registration"))
        else:
            otp = request.form.get("otp", "").strip()
            if not otp:
                flash("Enter the verification code sent to your email.", "error")
            else:
                try:
                    auth_payload = verify_registration_otp(email, otp)
                    persist_login(auth_payload)
                except ApiError as exc:
                    flash(str(exc), "error")
                else:
                    redirect_target = _verification_redirect_target()
                    _clear_pending_verification()
                    flash("Email verified. Your account is ready.", "success")
                    return redirect(redirect_target)

        pending_email = _pending_verification_email()

    if not pending_email:
        flash("Register first so we can send you a verification code.", "info")
        return redirect(url_for("auth.register"))

    return render_template(
        "auth/verify_otp.html",
        pending_email=pending_email,
        expires_in_minutes=_pending_verification_expires_in_minutes(),
    )


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password_view():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        if not email:
            flash("Please enter your email address.", "error")
        else:
            try:
                message = forgot_password(email)
            except ApiError as exc:
                flash(str(exc), "error")
            else:
                flash(message, "success")
                flash("Check your email for the secure reset link.", "info")
                return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html")


@auth_bp.route("/reset-password", methods=["GET", "POST"])
def reset_password_view():
    token = request.args.get("token", "").strip()

    if request.method == "POST":
        token = request.form.get("token", "").strip()
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not token:
            flash("A reset token is required.", "error")
        elif len(new_password) < 8:
            flash("Your new password must be at least 8 characters long.", "error")
        elif len(new_password.encode("utf-8")) > 72:
            flash("Your new password must not be longer than 72 bytes.", "error")
        elif new_password != confirm_password:
            flash("Passwords do not match.", "error")
        else:
            try:
                message = reset_password(token, new_password)
            except ApiError as exc:
                flash(str(exc), "error")
            else:
                flash(message, "success")
                return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html", token=token)


@auth_bp.get("/logout")
def logout_view():
    logout()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))
