from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash
from database.db import conn

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# =========================================================
# ADMIN LOGIN
# =========================================================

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


# =========================================================
# ADMIN DASHBOARD
# =========================================================

@admin_bp.route("/dashboard")
def dashboard():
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


# =========================================================
# ADMIN LOGOUT
# =========================================================

@admin_bp.route("/logout")
def logout():
    session.pop("admin_id", None)
    session.pop("admin_username", None)
    session.pop("admin_role", None)

    return redirect(url_for("admin.login"))


# =========================================================
# ORDERS
# =========================================================

@admin_bp.route("/orders")
def orders():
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


@admin_bp.route("/orders/<int:order_id>")
def order_detail(order_id):
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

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

    if not order:
        cursor.close()
        return "Order not found", 404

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


@admin_bp.route("/orders/<int:order_id>/status", methods=["POST"])
def update_order_status(order_id):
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

    return redirect(
        url_for("admin.order_detail", order_id=order_id)
    )


# =========================================================
# ASSESSMENTS
# =========================================================

@admin_bp.route("/assessments")
def assessments():
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            sa.id,
            u.username,
            u.email,
            sa.skin_type,
            sa.dry_score,
            sa.oily_score,
            sa.normal_score,
            sa.combination_score,
            sa.created_at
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


# =========================================================
# ALLERGY MANAGEMENT
# =========================================================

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


@admin_bp.route("/users/<int:user_id>/allergies")
def user_allergies(user_id):
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    # Get user information
    cursor.execute(
        """
        SELECT id, username, email, role
        FROM users
        WHERE id = %s
        """,
        (user_id,)
    )

    user = cursor.fetchone()

    if not user:
        cursor.close()
        return redirect(url_for("admin.users"))

    # Get only this user's allergies
    cursor.execute(
        """
        SELECT a.name
        FROM user_allergies ua
        JOIN allergies a
            ON ua.allergy_id = a.id
        WHERE ua.user_id = %s
        ORDER BY a.name
        """,
        (user_id,)
    )

    user_allergies = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin/user_allergies.html",
        user=user,
        user_allergies=user_allergies
    )


# =========================================================
# RECOMMENDATIONS
# =========================================================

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


# =========================================================
# PRODUCTS MANAGEMENT
# =========================================================

@admin_bp.route("/products")
def products():
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            name,
            brand,
            price,
            skin_type,
            category,
            stock,
            image
        FROM products
        ORDER BY id DESC
        """
    )

    products = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/product.html",
        products=products
    )


@admin_bp.route("/products/add", methods=["GET", "POST"])
def add_product():
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    if request.method == "POST":
        name = request.form.get("name")
        brand = request.form.get("brand")
        price = request.form.get("price")
        skin_type = request.form.get("skin_type")
        description = request.form.get("description")
        category = request.form.get("category")
        ingredients = request.form.get("ingredients")
        image = request.form.get("image")
        stock = request.form.get("stock")

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO products
            (
                name,
                brand,
                price,
                skin_type,
                description,
                category,
                ingredients,
                image,
                stock
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                name,
                brand,
                price,
                skin_type,
                description,
                category,
                ingredients,
                image,
                stock
            )
        )

        conn.commit()
        cursor.close()

        return redirect(url_for("admin.products"))

    return render_template("admin/product_form.html")


@admin_bp.route("/products/edit/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form.get("name")
        brand = request.form.get("brand")
        price = request.form.get("price")
        skin_type = request.form.get("skin_type")
        description = request.form.get("description")
        category = request.form.get("category")
        ingredients = request.form.get("ingredients")
        image = request.form.get("image")
        stock = request.form.get("stock")

        cursor.execute(
            """
            UPDATE products
            SET
                name = %s,
                brand = %s,
                price = %s,
                skin_type = %s,
                description = %s,
                category = %s,
                ingredients = %s,
                image = %s,
                stock = %s
            WHERE id = %s
            """,
            (
                name,
                brand,
                price,
                skin_type,
                description,
                category,
                ingredients,
                image,
                stock,
                product_id
            )
        )

        conn.commit()
        cursor.close()

        return redirect(url_for("admin.products"))

    cursor.execute(
        """
        SELECT
            id,
            name,
            brand,
            price,
            skin_type,
            description,
            category,
            ingredients,
            image,
            stock
        FROM products
        WHERE id = %s
        """,
        (product_id,)
    )

    product = cursor.fetchone()
    cursor.close()

    if not product:
        return "Product not found", 404

    return render_template(
        "admin/product_form.html",
        product=product
    )


@admin_bp.route("/products/delete/<int:product_id>", methods=["POST"])
def delete_product(product_id):
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM products
        WHERE id = %s
        """,
        (product_id,)
    )

    conn.commit()
    cursor.close()

    return redirect(url_for("admin.products"))


# =========================================================
# USERS MANAGEMENT
# =========================================================

@admin_bp.route("/users")
def users():
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            username,
            email,
            role
        FROM users
        ORDER BY id DESC
        """
    )

    users = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/users.html",
        users=users
    )


@admin_bp.route("/users/<int:user_id>")
def user_detail(user_id):
    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            username,
            email,
            role
        FROM users
        WHERE id = %s
        """,
        (user_id,)
    )

    user = cursor.fetchone()
    cursor.close()

    if not user:
        return "User not found", 404

    return render_template(
        "admin/user_detail.html",
        user=user
    )
# =========================================================
# COUPON MANAGEMENT
# =========================================================

from decimal import Decimal, InvalidOperation
from datetime import datetime, time


def admin_coupon_access():
    return session.get("admin_role") == "admin"


def get_coupon_form_data():

    code = request.form.get("code", "").strip().upper()
    discount_type = request.form.get("discount_type", "").strip()
    discount_value = request.form.get("discount_value", "").strip()
    minimum_order = request.form.get("minimum_order", "0").strip()
    max_discount = request.form.get("max_discount", "").strip()
    expiry_date = request.form.get("expiry_date", "").strip()

    first_order_only = request.form.get("first_order_only") == "on"
    is_active = request.form.get("is_active") == "on"

    if not code:
        raise ValueError("Coupon code is required.")

    if not code.replace("_", "").isalnum():
        raise ValueError("Use only letters, numbers and underscores in coupon codes.")

    if discount_type not in ["percentage", "fixed"]:
        raise ValueError("Select a valid discount type.")

    try:
        discount_value = Decimal(discount_value)
        minimum_order = Decimal(minimum_order)

        if max_discount:
            max_discount = Decimal(max_discount)
        else:
            max_discount = None

    except InvalidOperation:
        raise ValueError("Enter valid numeric discount and order amounts.")

    if discount_value <= 0:
        raise ValueError("Discount value must be greater than zero.")

    if minimum_order < 0:
        raise ValueError("Minimum order cannot be negative.")

    if max_discount is not None and max_discount <= 0:
        raise ValueError("Maximum discount must be greater than zero.")

    if discount_type == "percentage" and discount_value > 100:
        raise ValueError("Percentage discount cannot exceed 100%.")

    if discount_type == "fixed" and max_discount is not None:
        raise ValueError("Maximum discount is only applicable to percentage coupons.")

    if discount_type == "fixed":
        max_discount = None

    if expiry_date:
        try:
            expiry_date = datetime.fromisoformat(expiry_date)

            # If the browser submits a date without a time,
            # make the coupon valid until the end of that day.
            if expiry_date.time() == time.min:
                expiry_date = expiry_date.replace(
                    hour=23,
                    minute=59,
                    second=59
                )

        except ValueError:
            raise ValueError("Enter a valid expiry date.")

    else:
        expiry_date = None

    return (
        code,
        discount_type,
        discount_value,
        minimum_order,
        max_discount,
        expiry_date,
        first_order_only,
        is_active
    )


def render_coupon_page(editing_coupon=None, message=None, message_type="error"):

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            code,
            discount_type,
            discount_value,
            minimum_order,
            max_discount,
            expiry_date,
            first_order_only,
            is_active
        FROM coupons
        ORDER BY id DESC
        """
    )

    coupons = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/coupons.html",
        coupons=coupons,
        editing_coupon=editing_coupon,
        message=message,
        message_type=message_type
    )


# ---------------------------------------------------------
# VIEW COUPONS AND CREATE COUPON
# ---------------------------------------------------------

@admin_bp.route("/coupons", methods=["GET", "POST"])
def coupons():

    if not admin_coupon_access():
        return redirect(url_for("admin.login"))

    if request.method == "POST":

        cursor = conn.cursor()

        try:
            data = get_coupon_form_data()

            cursor.execute(
                "SELECT id FROM coupons WHERE UPPER(code) = %s",
                (data[0],)
            )

            if cursor.fetchone():
                cursor.close()
                return render_coupon_page(
                    message="A coupon with this code already exists."
                )

            cursor.execute(
                """
                INSERT INTO coupons (
                    code,
                    discount_type,
                    discount_value,
                    minimum_order,
                    max_discount,
                    expiry_date,
                    first_order_only,
                    is_active
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                data
            )

            conn.commit()
            cursor.close()

            return render_coupon_page(
                message="Coupon created successfully!",
                message_type="success"
            )

        except ValueError as e:
            conn.rollback()
            cursor.close()

            return render_coupon_page(
                message=str(e)
            )

        except Exception as e:
            conn.rollback()
            cursor.close()

            print("Coupon creation error:", e)

            return render_coupon_page(
                message="Something went wrong while creating the coupon."
            )

    return render_coupon_page()


# ---------------------------------------------------------
# EDIT COUPON
# ---------------------------------------------------------

@admin_bp.route("/coupons/edit/<int:coupon_id>", methods=["GET", "POST"])
def edit_coupon(coupon_id):

    if not admin_coupon_access():
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            code,
            discount_type,
            discount_value,
            minimum_order,
            max_discount,
            expiry_date,
            first_order_only,
            is_active
        FROM coupons
        WHERE id = %s
        """,
        (coupon_id,)
    )

    editing_coupon = cursor.fetchone()
    cursor.close()

    if not editing_coupon:
        return "Coupon not found.", 404

    if request.method == "POST":

        cursor = conn.cursor()

        try:
            data = get_coupon_form_data()

            cursor.execute(
                """
                SELECT id
                FROM coupons
                WHERE UPPER(code) = %s AND id != %s
                """,
                (data[0], coupon_id)
            )

            if cursor.fetchone():
                cursor.close()

                return render_coupon_page(
                    editing_coupon=editing_coupon,
                    message="Another coupon already uses this code."
                )

            cursor.execute(
                """
                UPDATE coupons
                SET
                    code = %s,
                    discount_type = %s,
                    discount_value = %s,
                    minimum_order = %s,
                    max_discount = %s,
                    expiry_date = %s,
                    first_order_only = %s,
                    is_active = %s
                WHERE id = %s
                """,
                data + (coupon_id,)
            )

            conn.commit()
            cursor.close()

            return redirect(url_for("admin.coupons"))

        except ValueError as e:
            conn.rollback()
            cursor.close()

            return render_coupon_page(
                editing_coupon=editing_coupon,
                message=str(e)
            )

        except Exception as e:
            conn.rollback()
            cursor.close()

            print("Coupon update error:", e)

            return render_coupon_page(
                editing_coupon=editing_coupon,
                message="Something went wrong while updating the coupon."
            )

    return render_coupon_page(editing_coupon=editing_coupon)


# ---------------------------------------------------------
# ACTIVATE / DEACTIVATE COUPON
# ---------------------------------------------------------

@admin_bp.route("/coupons/toggle/<int:coupon_id>", methods=["POST"])
def toggle_coupon(coupon_id):

    if not admin_coupon_access():
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE coupons
        SET is_active = NOT is_active
        WHERE id = %s
        """,
        (coupon_id,)
    )

    conn.commit()
    cursor.close()

    return redirect(url_for("admin.coupons"))


# ---------------------------------------------------------
# DELETE COUPON
# ---------------------------------------------------------

@admin_bp.route("/coupons/delete/<int:coupon_id>", methods=["POST"])
def delete_coupon(coupon_id):

    if not admin_coupon_access():
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM coupons
        WHERE id = %s
        """,
        (coupon_id,)
    )

    conn.commit()
    cursor.close()

    return redirect(url_for("admin.coupons"))
