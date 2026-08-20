"""Authentication blueprint — login & register for both customer & owner."""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from data_store import DataStore

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form.get("role", "customer")
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        store = DataStore.get_instance()
        user = store.authenticate(email, password)
        if not user:
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html", role=role)
        if user["role"] != role:
            flash(f"This account is registered as a {user['role']}, not a {role}.", "warning")
            return render_template("auth/login.html", role=role)
        session["uid"] = user["uid"]
        session["role"] = user["role"]
        session["name"] = user["name"]
        flash(f"Welcome back, {user['name']}!", "success")
        if role == "owner":
            return redirect(url_for("owner.dashboard"))
        return redirect(url_for("parking.browse"))
    return render_template("auth/login.html", role=request.args.get("role", "customer"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        phone = request.form["phone"].strip()
        password = request.form["password"]
        role = request.form.get("role", "customer")
        if len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
            return render_template("auth/register.html", role=role)
        store = DataStore.get_instance()
        try:
            user = store.add_user(name, email, phone, password, role)
        except ValueError as e:
            flash(str(e), "danger")
            return render_template("auth/register.html", role=role)
        session["uid"] = user["uid"]
        session["role"] = user["role"]
        session["name"] = user["name"]
        flash("Account created — welcome!", "success")
        if role == "owner":
            return redirect(url_for("owner.dashboard"))
        return redirect(url_for("parking.browse"))
    return render_template("auth/register.html", role=request.args.get("role", "customer"))


def require_login(role: str | None = None):
    """Decorator-like helper for routes that need authentication."""
    def deco(fn):
        from functools import wraps
        @wraps(fn)
        def wrapper(*a, **kw):
            if "uid" not in session:
                flash("Please log in first.", "warning")
                return redirect(url_for("auth.login"))
            if role and session.get("role") != role:
                flash("Insufficient permissions.", "danger")
                return redirect(url_for("home"))
            return fn(*a, **kw)
        return wrapper
    return deco
