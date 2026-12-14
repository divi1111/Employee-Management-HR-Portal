import os
from dotenv import load_dotenv
load_dotenv()
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_wtf.csrf import CSRFProtect
from api_client import APIClient, APIError

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv("FLASK_SECRET_KEY", ""),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "false").lower() == "true",
)
if not app.config["SECRET_KEY"]:
    raise RuntimeError("FLASK_SECRET_KEY is missing. Configure your .env file.")
csrf = CSRFProtect(app)

def api():
    return APIClient(session.get("token"))

def login_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("token"):
            return redirect(url_for("login"))
        try:
            session["user"] = api().get("/api/me")
        except APIError:
            session.clear()
            flash("Your session expired. Please log in again.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    from functools import wraps
    @wraps(fn)
    @login_required
    def wrapper(*args, **kwargs):
        if session.get("user", {}).get("role") != "admin":
            flash("Administrator access required.", "danger")
            return redirect(url_for("dashboard"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            result = APIClient().post("/api/login", json={
                "username": request.form.get("username", ""),
                "password": request.form.get("password", "")
            })
            session.clear()
            session["token"] = result["access_token"]
            session["user"] = APIClient(result["access_token"]).get("/api/me")
            return redirect(url_for("dashboard"))
        except APIError as exc:
            flash(str(exc), "danger")
    return render_template("login.html")

@app.get("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

@app.get("/dashboard")
@login_required
def dashboard():
    data = api().get("/api/dashboard")
    if data["role"] == "admin":
        return render_template("admin_dashboard.html", data=data)
    return render_template("employee_dashboard.html", data=data)

@app.get("/employees")
@admin_required
def employees():
    rows = api().get("/api/employees", params={"search": request.args.get("q", "")})
    return render_template("employees.html", employees=rows, query=request.args.get("q", ""))

@app.route("/employees/new", methods=["GET", "POST"])
@admin_required
def add_employee():
    if request.method == "POST":
        payload = {k: request.form.get(k, "") for k in
                   ["username", "password", "full_name", "email", "phone", "department", "job_title", "joining_date"]}
        try:
            api().post("/api/employees", json=payload)
            flash("Employee account created successfully.", "success")
            return redirect(url_for("employees"))
        except APIError as exc:
            flash(str(exc), "danger")
    return render_template("employee_form.html", employee=None)

@app.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_employee(employee_id):
    if request.method == "POST":
        payload = {k: request.form.get(k, "") for k in
                   ["full_name", "email", "phone", "department", "job_title", "joining_date"]}
        try:
            api().put(f"/api/employees/{employee_id}", json=payload)
            flash("Employee details updated.", "success")
            return redirect(url_for("employees"))
        except APIError as exc:
            flash(str(exc), "danger")
        employee = api().get("/api/employees/me/profile")
    return render_template("employee_form.html", employee=employee)

@app.post("/employees/<int:employee_id>/delete")
@admin_required
def delete_employee(employee_id):
    try:
        api().delete(f"/api/employees/{employee_id}")
        flash("Employee deleted.", "success")
    except APIError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("employees"))

@app.get("/leaves")
@login_required
def leaves():
    rows = api().get("/api/leaves")
    return render_template("leaves.html", leaves=rows, is_admin=session["user"]["role"] == "admin")

@app.post("/leaves/<int:leave_id>/status")
@admin_required
def leave_status(leave_id):
    try:
        api().patch(f"/api/leaves/{leave_id}/status", json={"status": request.form.get("status")})
        flash("Leave request reviewed.", "success")
    except APIError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("leaves"))

@app.route("/leaves/apply", methods=["GET", "POST"])
@login_required
def apply_leave():
    if request.method == "POST":
        payload = {k: request.form.get(k, "") for k in
                   ["leave_type", "start_date", "end_date", "reason"]}
        try:
            api().post("/api/leaves", json=payload)
            flash("Leave request submitted.", "success")
            return redirect(url_for("leaves"))
        except APIError as exc:
            flash(str(exc), "danger")
    return render_template("apply_leave.html", today=date.today().isoformat())

@app.get("/profile")
@login_required
def profile():
    user = session["user"]
    employee = None
    if user["role"] == "employee":
        employee = api().get("/api/employees/me/profile")
    else:
        employee = None
    return render_template("profile.html", user=user, employee=employee)

@app.errorhandler(APIError)
def handle_api_error(error):
    flash(str(error), "danger")
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
