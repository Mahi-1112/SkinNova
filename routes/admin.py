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

    # Basic counts
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM skin_assessments")
    total_assessments = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM wishlist")
    total_wishlist = cursor.fetchone()[0]

    # Order statistics
    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COALESCE(SUM(total_amount), 0) FROM orders "
        "WHERE status != 'Cancelled'"
    )
    total_revenue = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM orders WHERE status = 'Pending'"
    )
    pending_orders = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM orders WHERE status = 'Delivered'"
    )
    delivered_orders = cursor.fetchone()[0]

    # Recent orders
    cursor.execute(
        """
        SELECT o.id, u.username, o.total_amount,
               o.status, o.created_at
        FROM orders o
        JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC
        LIMIT 5
        """
    )
    recent_orders = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_products=total_products,
        total_assessments=total_assessments,
        total_wishlist=total_wishlist,
        total_orders=total_orders,
        total_revenue=total_revenue,
        pending_orders=pending_orders,
        delivered_orders=delivered_orders,
        recent_orders=recent_orders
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

# =========================
# Admin Order List
# =========================
@admin_bp.route("/orders")
def orders():

    # Protect admin orders page
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            o.id,
            u.username,
            u.email,
            o.total_amount,
            o.status,
            o.created_at
        FROM orders o
        JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC
        """
    )

    orders = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/orders.html",
        orders=orders
    )
    
# =========================
# Admin Order Details
# =========================
@admin_bp.route("/orders/<int:order_id>")
def order_detail(order_id):

    # Protect admin order details page
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    # Get order + customer details
    cursor.execute(
        """
        SELECT
            o.id,
            o.total_amount,
            o.status,
            o.created_at,
            u.username,
            u.email
        FROM orders o
        JOIN users u ON o.user_id = u.id
        WHERE o.id = %s
        """,
        (order_id,)
    )

    order = cursor.fetchone()

    # Order does not exist
    if not order:
        cursor.close()
        return "Order not found", 404

    # Get products inside the order
    cursor.execute(
        """
        SELECT
            p.name,
            p.brand,
            oi.quantity,
            oi.price
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = %s
        """,
        (order_id,)
    )

    items = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/order_detail.html",
        order=order,
        items=items
    )
    
# =========================
# Admin Update Order Status
# =========================
@admin_bp.route("/orders/<int:order_id>/status", methods=["POST"])
def update_order_status(order_id):

    # Protect admin route
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    status = request.form.get("status")

    allowed_statuses = [
        "Pending",
        "Processing",
        "Shipped",
        "Delivered",
        "Cancelled"
    ]

    if status not in allowed_statuses:
        return "Invalid order status", 400

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE orders
        SET status = %s
        WHERE id = %s
        """,
        (status, order_id)
    )

    conn.commit()
    cursor.close()

    return redirect(url_for("admin.order_detail", order_id=order_id))


@admin_bp.route("/assessments")
def assessments():
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT sa.id, u.username, u.email, sa.skin_type,
               sa.dry_score, sa.oily_score, sa.normal_score,
               sa.combination_score, sa.created_at
        FROM skin_assessments sa
        JOIN users u ON sa.user_id = u.id
        ORDER BY sa.created_at DESC
        """
    )

    assessments = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/assessments.html",
        assessments=assessments
    )


# =========================
# Admin Assessment Details
# =========================
@admin_bp.route("/assessments/<int:assessment_id>")
def assessment_detail(assessment_id):
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            sa.id,
            sa.skin_type,
            sa.dry_score,
            sa.oily_score,
            sa.normal_score,
            sa.combination_score,
            sa.created_at,
            u.username,
            u.email
        FROM skin_assessments sa
        JOIN users u ON sa.user_id = u.id
        WHERE sa.id = %s
        """,
        (assessment_id,)
    )

    assessment = cursor.fetchone()
    cursor.close()

    if not assessment:
        return "Assessment not found", 404

    return render_template(
        "admin/assessment_detail.html",
        assessment=assessment
    )

# =========================
# Admin Allergy Management
# =========================
@admin_bp.route("/allergies")
def allergies():
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            a.id,
            a.name,
            COUNT(ua.user_id) AS user_count
        FROM allergies a
        LEFT JOIN user_allergies ua
            ON a.id = ua.allergy_id
        GROUP BY a.id, a.name
        ORDER BY a.name
        """
    )

    allergies = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/allergies.html",
        allergies=allergies
    )


# =========================
# Add Allergy
# =========================
@admin_bp.route("/allergies/add", methods=["POST"])
def add_allergy():
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    name = request.form.get("name", "").strip()

    if not name:
        return redirect(url_for("admin.allergies"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id
        FROM allergies
        WHERE LOWER(name) = LOWER(%s)
        """,
        (name,)
    )

    existing = cursor.fetchone()

    if not existing:
        cursor.execute(
            """
            INSERT INTO allergies (name)
            VALUES (%s)
            """,
            (name,)
        )
        conn.commit()

    cursor.close()

    return redirect(url_for("admin.allergies"))

# =========================
# Admin User Allergy List
# =========================
@admin_bp.route("/user-allergies")
def user_allergies():
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            u.username,
            u.email,
            a.name
        FROM user_allergies ua
        JOIN users u
            ON ua.user_id = u.id
        JOIN allergies a
            ON ua.allergy_id = a.id
        ORDER BY u.username, a.name
        """
    )

    user_allergies = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/user_allergies.html",
        user_allergies=user_allergies
    )

# =========================
# Admin Recommendations
# =========================
@admin_bp.route("/recommendations")
def recommendations():
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            name,
            brand,
            category,
            skin_type,
            price,
            stock
        FROM products
        ORDER BY skin_type, name
        """
    )

    recommendations = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/recommendations.html",
        recommendations=recommendations
    )
    
    
