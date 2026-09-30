from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash
from database.db import conn


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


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

    cursor.close()

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_products=total_products,
        total_assessments=total_assessments,
        total_wishlist=total_wishlist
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


# =========================================================
# ADD PRODUCT
# =========================================================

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


# =========================================================
# EDIT PRODUCT
# =========================================================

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


# =========================================================
# DELETE PRODUCT
# =========================================================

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
# =========================
# USERS MANAGEMENT
# =========================

@admin_bp.route("/users")
def users():

    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            username,
            email,
            role
        FROM users
        ORDER BY id DESC
    """)

    users = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/users.html",
        users=users
    )
# =========================
# USER DETAILS
# =========================

@admin_bp.route("/users/<int:user_id>")
def user_detail(user_id):

    if session.get("admin_role") != "admin":
        return redirect(url_for("admin.login"))

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            username,
            email,
            role
        FROM users
        WHERE id = %s
    """, (user_id,))

    user = cursor.fetchone()

    cursor.close()

    if not user:
        return "User not found", 404

    return render_template(
        "admin/user_detail.html",
        user=user
    )