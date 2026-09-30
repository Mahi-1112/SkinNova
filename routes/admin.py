from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash
from database.db import conn

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# =========================
# Admin Login
# =========================
@admin_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, username, email, password, role
            FROM users
            WHERE LOWER(TRIM(email)) = %s
              AND role = 'admin'
            """,
            (email,)
        )

        admin = cursor.fetchone()
        cursor.close()

        # Check hashed password
        if admin and check_password_hash(admin[3], password):

            session["admin_id"] = admin[0]
            session["admin_username"] = admin[1]
            session["admin_role"] = admin[4]

            return redirect(url_for("admin.dashboard"))

        return render_template(
            "admin/login.html",
            error="Invalid admin email or password."
        )

    return render_template("admin/login.html")


# =========================
# Admin Dashboard
# =========================
@admin_bp.route("/dashboard")
def dashboard():

    # Protect admin dashboard
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM skin_assessments")
    total_assessments = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM wishlist")
    total_wishlist = cursor.fetchone()[0]

    cursor.close()

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_products=total_products,
        total_assessments=total_assessments,
        total_wishlist=total_wishlist
    )


# =========================
# Admin Logout
# =========================
@admin_bp.route("/logout")
def logout():

    session.pop("admin_id", None)
    session.pop("admin_username", None)
    session.pop("admin_role", None)

    return redirect(url_for("admin.login"))