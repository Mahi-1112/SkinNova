from flask import Blueprint, render_template, request, session, redirect, url_for
from database.db import conn, cursor

cart_bp = Blueprint("cart", __name__)


@cart_bp.route("/cart")
def cart():

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    # Get cart items with product information
    cursor.execute(
        """
        SELECT
            cart.id,
            products.name,
            products.brand,
            products.price,
            cart.quantity,
            products.id
        FROM cart
        JOIN products
            ON cart.product_id = products.id
        WHERE cart.user_id = %s
        ORDER BY cart.id DESC
        """,
        (user_id,)
    )

    cart_items = cursor.fetchall()

    # Calculate total
    total = sum(
        float(item[3]) * item[4]
        for item in cart_items
    )

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )


@cart_bp.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    # Check whether product already exists in cart
    cursor.execute(
        """
        SELECT id, quantity
        FROM cart
        WHERE user_id = %s AND product_id = %s
        """,
        (user_id, product_id)
    )

    existing_item = cursor.fetchone()

    if existing_item:

        # Increase quantity
        cursor.execute(
            """
            UPDATE cart
            SET quantity = quantity + 1
            WHERE id = %s
            """,
            (existing_item[0],)
        )

    else:

        # Add new product
        cursor.execute(
            """
            INSERT INTO cart
            (user_id, product_id, quantity)
            VALUES (%s, %s, %s)
            """,
            (user_id, product_id, 1)
        )

    conn.commit()

    return redirect(url_for("cart.cart"))


@cart_bp.route("/update-cart/<int:cart_id>", methods=["POST"])
def update_cart(cart_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    quantity = request.form.get("quantity")

    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        return "Invalid quantity."

    if quantity < 1:
        quantity = 1

    cursor.execute(
        """
        UPDATE cart
        SET quantity = %s
        WHERE id = %s AND user_id = %s
        """,
        (quantity, cart_id, user_id)
    )

    conn.commit()

    return redirect(url_for("cart.cart"))


@cart_bp.route("/remove-from-cart/<int:cart_id>", methods=["POST"])
def remove_from_cart(cart_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    cursor.execute(
        """
        DELETE FROM cart
        WHERE id = %s AND user_id = %s
        """,
        (cart_id, user_id)
    )

    conn.commit()

    return redirect(url_for("cart.cart"))