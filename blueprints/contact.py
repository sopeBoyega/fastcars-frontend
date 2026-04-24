# blueprints/contact.py
from __future__ import annotations

from flask import Blueprint, flash, render_template, request

from utils.api import ApiError, get_current_user, submit_enquiry


contact_bp = Blueprint("contact", __name__)


@contact_bp.route("/contact", methods=["GET", "POST"])
def contact():
    user = get_current_user() or {}

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not phone or not message:
            flash("Name, email, phone, and message are required.", "error")
        else:
            try:
                submit_enquiry(name, email, phone, message)
            except ApiError as exc:
                flash(str(exc), "error")
            else:
                flash("Enquiry sent successfully.", "success")
                flash("Our team will respond using the contact details you provided.", "info")

    return render_template("contact/contact.html", user=user)
