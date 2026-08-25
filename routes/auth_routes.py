from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from models.db import query, execute

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        college = request.form.get("college", "").strip()
        branch = request.form.get("branch", "").strip()
        bio = request.form.get("bio", "").strip()
        experience = request.form.get("experience", "").strip()
        availability = request.form.get("availability", "").strip()

        if not name or not email or not password:
            flash("Name, email, and password are required.")
            return render_template("register.html")

        existing = query("SELECT id FROM users WHERE email = ?", (email,), one=True)
        if existing:
            flash("An account with that email already exists. Try logging in.")
            return render_template("register.html")

        password_hash = generate_password_hash(password)
        user_id = execute(
            """INSERT INTO users (name, email, password_hash, college, branch,
                                    bio, experience, availability)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, email, password_hash, college, branch, bio, experience, availability),
        )

        session["user_id"] = user_id
        flash("Account created! Let's add your skills.")
        return redirect(url_for("profile.edit_profile"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = query("SELECT * FROM users WHERE email = ?", (email,), one=True)
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Incorrect email or password.")
            return render_template("login.html")

        session["user_id"] = user["id"]
        flash(f"Welcome back, {user['name']}!")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You've been logged out.")
    return redirect(url_for("landing"))
