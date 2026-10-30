from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    session,
    redirect,
    url_for
)

from database.db import conn, cursor

orders_bp = Blueprint("orders", __name__)


# -------------------------------------------------
# MONEY HELPER
# -------------------------------------------------

def money(value):
    return Decimal(str(value or 0)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


# -------------------------------------------------
# COUPON VALIDATION FOR CHECKOUT
# -------------------------------------------------

def check_checkout_coupon(code, user_id, subtotal):

    cursor.execute(
        """
        SELECT
            code,
            discount_type,
            discount_value,
            minimum_order,
            max_discount,
            expiry_date,
            first_order_only,
            is_active
        FROM coupons
        WHERE UPPER(code) = %s
        """,
        ((code or "").strip().upper(),)
    )

    coupon = cursor.fetchone()

    if not coupon:
        return False, "Coupon is no longer valid.", Decimal("0.00"), None

    (
        coupon_code,
        discount_type,
        discount_value,
        minimum_order,
        max_discount,
        expiry_date,
        first_order_only,
        is_active
    ) = coupon

    if not is_active:
        return False, "This coupon is inactive.", Decimal("0.00"), None

    if expiry_date and datetime.now() > expiry_date:
        return False, "This coupon has expired.", Decimal("0.00"), None

    if subtotal < money(minimum_order):
        return (
            False,
            f"Minimum order amount is ₹{money(minimum_order):.2f}.",
            Decimal("0.00"),
            None
        )

    if first_order_only:
        cursor.execute(
            "SELECT COUNT(*) FROM orders WHERE user_id = %s",
            (user_id,)
        )

        if cursor.fetchone()[0] > 0:
            return (
                False,
                "This coupon is valid only for your first order.",
                Decimal("0.00"),
                None
            )

    value = money(discount_value)

    if discount_type == "percentage":

        discount = money(
            subtotal * value / Decimal("100")
        )

        if max_discount is not None:
            discount = min(discount, money(max_discount))

    elif discount_type == "fixed":
        discount = value

    else:
        return False, "Invalid coupon configuration.", Decimal("0.00"), None

    discount = min(discount, subtotal)

    return True, "Coupon applied successfully.", discount, coupon_code


# -------------------------------------------------
# CHECKOUT PAGE
# -------------------------------------------------

@orders_bp.route("/checkout")
def checkout():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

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
        """,
        (user_id,)
    )

    cart_items = cursor.fetchall()

    if not cart_items:
        return redirect(url_for("cart.cart"))

    subtotal = sum(
        (
            money(item[3]) * int(item[4] or 0)
            for item in cart_items
        ),
        Decimal("0.00")
    )

    discount = Decimal("0.00")
    coupon_code = session.get("coupon_code")
    coupon_message = None

    if coupon_code:

        valid, message, discount, verified_code = check_checkout_coupon(
            coupon_code,
            user_id,
            subtotal
        )

        if valid:
            coupon_code = verified_code

        else:
            session.pop("coupon_code", None)
            coupon_code = None
            discount = Decimal("0.00")
            coupon_message = message

    final_total = max(
        Decimal("0.00"),
        subtotal - discount
    )

    return render_template(
        "checkout.html",
        cart_items=cart_items,
        total=subtotal,
        subtotal=subtotal,
        discount=discount,
        final_total=final_total,
        coupon_code=coupon_code,
        coupon_message=coupon_message
    )


# -------------------------------------------------
# PLACE ORDER
# -------------------------------------------------

@orders_bp.route("/place-order", methods=["POST"])
def place_order():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    try:

        # Get the latest cart data from the database.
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

        if not cart_items:
            return redirect(url_for("cart.cart"))

        # Calculate the original subtotal.
        subtotal = sum(
            (
                money(item[1]) * int(item[2] or 0)
                for item in cart_items
            ),
            Decimal("0.00")
        )

        # Validate the selected coupon again.
        discount = Decimal("0.00")
        coupon_code = session.get("coupon_code")

        if coupon_code:

            valid, message, discount, verified_code = check_checkout_coupon(
                coupon_code,
                user_id,
                subtotal
            )

            if not valid:
                session.pop("coupon_code", None)
                session["coupon_message"] = message
                session["coupon_message_type"] = "error"

                return redirect(url_for("cart.cart"))

            coupon_code = verified_code

        # Calculate the final payable amount.
        final_total = max(
            Decimal("0.00"),
            subtotal - discount
        )

        # Create the order and save coupon details.
        cursor.execute(
            """
            INSERT INTO orders
                (user_id, subtotal, discount_amount,
                 coupon_code, total_amount, status)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                user_id,
                subtotal,
                discount,
                coupon_code,
                final_total,
                "Pending"
            )
        )

        order_id = cursor.fetchone()[0]

        # Add each product to order_items.
        for item in cart_items:

            product_id = item[0]
            price = money(item[1])
            quantity = int(item[2])

            cursor.execute(
                """
                INSERT INTO order_items
                    (order_id, product_id, quantity, price)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    order_id,
                    product_id,
                    quantity,
                    price
                )
            )

        # Clear the customer's cart.
        cursor.execute(
            "DELETE FROM cart WHERE user_id = %s",
            (user_id,)
        )

        conn.commit()

        # Remove the applied coupon after successful order placement.
        session.pop("coupon_code", None)

        return render_template(
            "order_confirmation.html",
            order_id=order_id,
            total=final_total,
            subtotal=subtotal,
            discount=discount,
            coupon_code=coupon_code
        )

    except Exception as e:

        conn.rollback()

        print("Order placement error:", e)

        return "Something went wrong while placing your order. Please try again.", 500


# -------------------------------------------------
# ORDER HISTORY
# -------------------------------------------------

@orders_bp.route("/orders")
def order_history():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    cursor.execute(
        """
        SELECT id, total_amount, status, created_at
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


# -------------------------------------------------
# ORDER DETAILS
# -------------------------------------------------

@orders_bp.route("/order/<int:order_id>")
def order_detail(order_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    cursor.execute(
        """
        SELECT id, total_amount, status, created_at
        FROM orders
        WHERE id = %s AND user_id = %s
        """,
        (order_id, user_id)
    )

    order = cursor.fetchone()

    if order is None:
        return "Order not found.", 404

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
        """,
        (order_id,)
    )

    order_items = cursor.fetchall()

    return render_template(
        "order_detail.html",
        order=order,
        order_items=order_items
    )