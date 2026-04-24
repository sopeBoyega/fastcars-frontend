# app.py
from __future__ import annotations

import os
from datetime import date, datetime

from dotenv import load_dotenv
from flask import Flask, redirect, session, url_for

DEFAULT_API_URL = "http://fastcars-backend.onrender.com"


def _format_date(value: object) -> str:
    if value in (None, ""):
        return "-"

    text = str(value).strip()
    if not text:
        return "-"

    normalized = text.replace("Z", "+00:00")
    for parser in (datetime.fromisoformat, date.fromisoformat):
        try:
            parsed = parser(normalized)
            if isinstance(parsed, datetime):
                return parsed.strftime("%b %d, %Y")
            return parsed.strftime("%b %d, %Y")
        except ValueError:
            continue
    return text


def create_app() -> Flask:
    load_dotenv()

    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "fastcars-frontend-secret")
    app.config["API_URL"] = os.getenv("API_URL", DEFAULT_API_URL).rstrip("/")
    app.jinja_env.filters["pretty_date"] = _format_date

    from blueprints.auth import auth_bp
    from blueprints.bookings import bookings_bp
    from blueprints.cars import cars_bp
    from blueprints.contact import contact_bp
    from blueprints.profile import profile_bp
    from blueprints.testimonials import testimonials_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(cars_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(testimonials_bp)
    app.register_blueprint(contact_bp)

    @app.context_processor
    def inject_globals() -> dict[str, object]:
        return {
            "current_year": datetime.utcnow().year,
            "current_user": session.get("user"),
            "today_iso": date.today().isoformat(),
        }

    @app.get("/")
    def index() -> object:
        return redirect(url_for("cars.listing"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
