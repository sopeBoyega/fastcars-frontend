# blueprints/testimonials.py
from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, url_for

from utils.api import ApiError, submit_testimonial, fetch_testimonials, is_authenticated
from utils.decorators import login_required


testimonials_bp = Blueprint("testimonials", __name__)


@testimonials_bp.route("/testimonials", methods=["GET", "POST"])
def testimonials():
    if request.method == "POST":
        return _submit_testimonial()

    try:
        testimonials_list = fetch_testimonials()
    except ApiError as exc:
        flash(str(exc), "error")
        testimonials_list = []

    return render_template(
        "testimonials/testimonials.html",
        testimonials=testimonials_list,
        is_authenticated=is_authenticated(),
    )


@login_required
def _submit_testimonial():
    message = request.form.get("message", "").strip()
    if not message:
        flash("Please enter a testimonial message.", "error")
        return redirect(url_for("testimonials.testimonials"))

    try:
        submit_testimonial(message)
    except ApiError as exc:
        flash(str(exc), "error")
    else:
        flash("Testimonial submitted for admin review.", "success")
        flash("Your feedback will appear after it has been reviewed and activated.", "info")
    return redirect(url_for("testimonials.testimonials"))
