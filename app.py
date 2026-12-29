"""Start the website with: python app.py"""

import secrets
from datetime import datetime

from flask import Flask, Response, abort, flash, redirect, render_template, request, session, url_for

import time_store as store


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(DATABASE=store.DEFAULT_DB, OLD_CSV=store.OLD_CSV,
                      SECRET_KEY=secrets.token_hex(32), SESSION_COOKIE_SAMESITE="Lax")
    app.config.update(test_config or {})
    store.init_db(app.config["DATABASE"], app.config["OLD_CSV"])

    @app.get("/")
    def home():
        session.setdefault("token", secrets.token_urlsafe(32))
        return render_template("index.html", shifts=store.get_shifts(app.config["DATABASE"]),
                               names=store.employee_names(), token=session["token"])

    @app.post("/clock")
    def clock():
        # The hidden token stops other websites from submitting this form.
        if not session.get("token") or request.form.get("token") != session["token"]:
            abort(400, "Please refresh the page and try again.")
        name = request.form.get("employee", "").strip()[:60]
        time_now = datetime.now().strftime("%I:%M %p")
        try:
            if request.form.get("action") == "in":
                store.clock_in(name, app.config["DATABASE"])
                flash(f"{name} clocked in at {time_now}.", "success")
            elif request.form.get("action") == "out":
                hours = store.clock_out(name, app.config["DATABASE"])
                flash(f"{name} clocked out at {time_now} ({hours} hours).", "success")
            else:
                abort(400)
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("home"))

    @app.get("/export")
    def export():
        text = store.to_csv(store.get_shifts(app.config["DATABASE"]))
        return Response(text, mimetype="text/csv", headers={
            "Content-Disposition": "attachment; filename=employee_timesheet.csv"})

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
