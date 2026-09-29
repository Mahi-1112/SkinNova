from flask import Blueprint, render_template, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import conn, cursor

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return render_template("register.html")

    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    # Required fields
    if not username or not email or not password or not confirm_password:
        return render_template(
            "register.html",
            error="All fields are required.",
            username=username,
            email=email
        )

    # Username validation
    if len(username) < 3:
        return render_template(
            "register.html",
            error="Username must be at least 3 characters long.",
            username=username,
            email=email
        )

    # Email validation
    if "@" not in email or "." not in email.split("@")[-1]:
        return render_template(
            "register.html",
            error="Please enter a valid email address.",
            username=username,
            email=email
        )

    # Password validation
    if len(password) < 8:
        return render_template(
            "register.html",
            error="Password must be at least 8 characters long.",
            username=username,
            email=email
        )

    if not any(char.isupper() for char in password):
        return render_template(
            "register.html",
            error="Password must contain at least one uppercase letter.",
            username=username,
            email=email
        )

    if not any(char.islower() for char in password):
        return render_template(
            "register.html",
            error="Password must contain at least one lowercase letter.",
            username=username,
            email=email
        )

    if not any(char.isdigit() for char in password):
        return render_template(
            "register.html",
            error="Password must contain at least one number.",
            username=username,
            email=email
        )

    if not any(not char.isalnum() for char in password):
        return render_template(
            "register.html",
            error="Password must contain at least one special character.",
            username=username,
            email=email
        )

    # Confirm password
    if password != confirm_password:
        return render_template(
            "register.html",
            error="Passwords do not match.",
            username=username,
            email=email
        )

    # Check email
    cursor.execute(
        "SELECT id FROM users WHERE email = %s",
        (email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        return render_template(
            "register.html",
            error="An account with this email already exists.",
            username=username,
            email=email
        )

    # Check username
    cursor.execute(
        "SELECT id FROM users WHERE username = %s",
        (username,)
    )

    existing_username = cursor.fetchone()

    if existing_username:
        return render_template(
            "register.html",
            error="This username is already taken. Please choose another.",
            username=username,
            email=email
        )

    # Hash password
    hashed_password = generate_password_hash(password)

    cursor.execute(
        """
        INSERT INTO users (username, email, password)
        VALUES (%s, %s, %s)
        """,
        (username, email, hashed_password)
    )

    conn.commit()

    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    # Required fields
    if not email or not password:
        return render_template(
            "login.html",
            error="Email and password are required.",
            email=email
        )

    # Email validation
    if "@" not in email or "." not in email.split("@")[-1]:
        return render_template(
            "login.html",
            error="Please enter a valid email address.",
            email=email
        )

    cursor.execute(
        """
        SELECT id, username, email, password
        FROM users
        WHERE email = %s
        """,
        (email,)
    )

    user = cursor.fetchone()

    if not user:
        return render_template(
            "login.html",
            error="Invalid email or password.",
            email=email
        )

    stored_password = user[3]

    if not check_password_hash(stored_password, password):
        return render_template(
            "login.html",
            error="Invalid email or password.",
            email=email
        )

    session["user_id"] = user[0]
    session["username"] = user[1]

    return redirect(url_for("home"))


@auth_bp.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))