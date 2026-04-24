# blueprints/profile.py
from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, url_for

from utils.api import ApiError, change_password, fetch_me, update_profile
from utils.decorators import login_required


profile_bp = Blueprint("profile", __name__)


@profile_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        form_type = request.form.get("form_type")

        if form_type == "profile":
            name = request.form.get("name", "").strip()
            phone = request.form.get("phone", "").strip()
            if not name:
                flash("Your name is required.", "error")
            elif phone and len(phone) < 7:
                flash("Please enter a valid phone number.", "error")
            else:
                try:
                    update_profile(name, phone)
                except ApiError as exc:
                    flash(str(exc), "error")
                else:
                    flash("Profile updated successfully.", "success")
            return redirect(url_for("profile.profile"))

        if form_type == "password":
            current_password = request.form.get("current_password", "")
            new_password = request.form.get("new_password", "")
            confirm_password = request.form.get("confirm_password", "")
            if not current_password or not new_password:
                flash("Please complete all password fields.", "error")
            elif new_password != confirm_password:
                flash("New passwords do not match.", "error")
            else:
                try:
                    success_message = change_password(current_password, new_password)
                except ApiError as exc:
                    flash(str(exc), "error")
                else:
                    flash(success_message, "success")
            return redirect(url_for("profile.profile"))

    try:
        user = fetch_me()
    except ApiError as exc:
        flash(str(exc), "error")
        return redirect(url_for("auth.login"))

    if not user:
        flash("Could not load profile details.", "error")
        return redirect(url_for("auth.login"))

    return render_template("profile/profile.html", user=user)
