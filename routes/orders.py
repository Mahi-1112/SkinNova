from flask import Blueprint, render_template, request, session, redirect, url_for
from database.db import conn, cursor

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/checkout")
def checkout():

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    # Get user's cart items
    cursor.execute(
        """
        SELECT
            cart.id,
            products.name,
            products.brand,
            products.price,
            cart.quantity
        FROM cart
        JOIN products
            ON cart.product_id = products.id
        WHERE cart.user_id = %s
        ORDER BY cart.id DESC
        """,
        (user_id,)
    )

    cart_items = cursor.fetchall()

    # Prevent checkout with an empty cart
    if not cart_items:
        return redirect(url_for("cart.cart"))

    # Calculate total
    total = sum(
        float(item[3]) * item[4]
        for item in cart_items
    )

    return render_template(
        "checkout.html",
        cart_items=cart_items,
        total=total
    )


@orders_bp.route("/place-order", methods=["POST"])
def place_order():

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    try:

        # Get user's cart with product information
        cursor.execute(
            """
            SELECT
                cart.product_id,
                products.price,
                cart.quantity
            FROM cart
            JOIN products
                ON cart.product_id = products.id
            WHERE cart.user_id = %s
            """,
            (user_id,)
        )

        cart_items = cursor.fetchall()

        # Cart must not be empty
        if not cart_items:
            return redirect(url_for("cart.cart"))

        # Calculate total
        total = sum(
            float(item[1]) * item[2]
            for item in cart_items
        )

        # Create order
        cursor.execute(
            """
            INSERT INTO orders
                (user_id, total_amount, status)
            VALUES
                (%s, %s, %s)
            RETURNING id
            """,
            (user_id, total, "Pending")
        )

        order_id = cursor.fetchone()[0]

        # Save every cart product into order_items
        for item in cart_items:

            product_id = item[0]
            price = item[1]
            quantity = item[2]

            cursor.execute(
                """
                INSERT INTO order_items
                    (order_id, product_id, quantity, price)
                VALUES
                    (%s, %s, %s, %s)
                """,
                (
                    order_id,
                    product_id,
                    quantity,
                    price
                )
            )

        # Clear user's cart
        cursor.execute(
            """
            DELETE FROM cart
            WHERE user_id = %s
            """,
            (user_id,)
        )

        conn.commit()

        # Show confirmation page
        return render_template(
            "order_confirmation.html",
            order_id=order_id,
            total=total
        )

    except Exception as e:

        conn.rollback()

        print("ORDER ERROR:", e)

        return "Something went wrong while placing your order.", 500


# =========================
# ORDER HISTORY
# =========================

@orders_bp.route("/orders")
def orders():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    cursor.execute(
        """
        SELECT
            id,
            total_amount,
            status,
            created_at
        FROM orders
        WHERE user_id = %s
        ORDER BY created_at DESC
        """,
        (user_id,)
    )

    orders = cursor.fetchall()

    return render_template(
        "orders.html",
        orders=orders
    )


@orders_bp.route("/order/<int:order_id>")
def order_detail(order_id):

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    # Get order information
    cursor.execute(
        """
        SELECT
            id,
            total_amount,
            status,
            created_at
        FROM orders
        WHERE id = %s AND user_id = %s
        """,
        (order_id, user_id)
    )

    order = cursor.fetchone()

    # Order not found
    if order is None:
        return "Order not found.", 404

    # Get products/items belonging to this order
    cursor.execute(
        """
        SELECT
            products.name,
            products.brand,
            order_items.quantity,
            order_items.price
        FROM order_items
        JOIN products
            ON order_items.product_id = products.id
        WHERE order_items.order_id = %s
        ORDER BY order_items.id
        """,
        (order_id,)
    )

    order_items = cursor.fetchall()

    return render_template(
        "order_detail.html",
        order=order,
        order_items=order_items
    )