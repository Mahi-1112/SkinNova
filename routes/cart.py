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

cart_bp = Blueprint("cart", __name__)


# -------------------------------------------------
# MONEY HELPER
# -------------------------------------------------

def money(value):
    return Decimal(str(value or 0)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


# -------------------------------------------------
# GET CART SUBTOTAL
# -------------------------------------------------

def get_cart_subtotal(user_id):

    cursor.execute(
        """
        SELECT
            COALESCE(SUM(products.price * cart.quantity), 0)
        FROM cart
        JOIN products
            ON cart.product_id = products.id
        WHERE cart.user_id = %s
        """,
        (user_id,)
    )

    result = cursor.fetchone()

    return money(result[0] if result else 0)


# -------------------------------------------------
# VALIDATE COUPON
# -------------------------------------------------

def validate_coupon(code, user_id, subtotal):

    code = (code or "").strip().upper()

    if not code:
        return False, "Please enter a coupon code.", Decimal("0.00"), None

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
        WHERE UPPER(code) = %s
        """,
        (code,)
    )

    coupon = cursor.fetchone()

    if coupon is None:
        return False, "Invalid coupon code.", Decimal("0.00"), None

    (
        coupon_id,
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
        return False, "This coupon is currently inactive.", Decimal("0.00"), None

    if expiry_date and datetime.now() > expiry_date:
        return False, "This coupon has expired.", Decimal("0.00"), None

    if subtotal < money(minimum_order):
        return (
            False,
            f"Minimum order amount for this coupon is ₹{money(minimum_order):.2f}.",
            Decimal("0.00"),
            None
        )

    if first_order_only:
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM orders
            WHERE user_id = %s
            """,
            (user_id,)
        )

        order_count = cursor.fetchone()[0]

        if order_count > 0:
            return (
                False,
                "This coupon is valid only for your first order.",
                Decimal("0.00"),
                None
            )

    value = money(discount_value)

    if discount_type == "percentage":
        discount = money(subtotal * value / Decimal("100"))

        if max_discount is not None:
            discount = min(discount, money(max_discount))

    elif discount_type == "fixed":
        discount = value

    else:
        return False, "Invalid coupon configuration.", Decimal("0.00"), None

    # A discount cannot exceed the order subtotal.
    discount = min(discount, subtotal)

    return True, "Coupon applied successfully!", discount, coupon_code


# -------------------------------------------------
# CART COUNT FOR NAVIGATION
# -------------------------------------------------

@cart_bp.app_context_processor
def inject_cart_item_count():

    cart_item_count = 0
    user_id = session.get("user_id")

    if user_id is not None:

        cursor.execute(
            """
            SELECT COALESCE(SUM(quantity), 0)
            FROM cart
            WHERE user_id = %s
            """,
            (user_id,)
        )

        result = cursor.fetchone()

        if result:
            cart_item_count = int(result[0] or 0)

    return {"cart_item_count": cart_item_count}


# -------------------------------------------------
# VIEW CART
# -------------------------------------------------

@cart_bp.route("/cart")
def cart():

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
            cart.quantity,
            products.id,
            products.image,
            products.stock
        FROM cart
        JOIN products
            ON cart.product_id = products.id
        WHERE cart.user_id = %s
        ORDER BY cart.id DESC
        """,
        (user_id,)
    )

    cart_items = cursor.fetchall()

    total = sum(
        (
            money(item[3]) * int(item[4] or 0)
            for item in cart_items
        ),
        Decimal("0.00")
    )

    discount = Decimal("0.00")
    coupon_code = session.get("coupon_code")
    coupon_message = session.pop("coupon_message", None)
    coupon_message_type = session.pop("coupon_message_type", "info")

    if coupon_code and cart_items:

        valid, message, discount, verified_code = validate_coupon(
            coupon_code,
            user_id,
            total
        )

        if valid:
            coupon_code = verified_code
        else:
            session.pop("coupon_code", None)
            coupon_code = None
            discount = Decimal("0.00")
            coupon_message = message
            coupon_message_type = "error"

    elif not cart_items:
        session.pop("coupon_code", None)
        coupon_code = None

    final_total = max(
        Decimal("0.00"),
        total - discount
    )

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total,
        discount=discount,
        final_total=final_total,
        coupon_code=coupon_code,
        coupon_message=coupon_message,
        coupon_message_type=coupon_message_type
    )


# -------------------------------------------------
# APPLY COUPON
# -------------------------------------------------

@cart_bp.route("/apply-coupon", methods=["POST"])
def apply_coupon():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    code = request.form.get("coupon_code", "").strip().upper()

    subtotal = get_cart_subtotal(user_id)

    if subtotal <= 0:
        session.pop("coupon_code", None)
        session["coupon_message"] = "Add products to your cart before applying a coupon."
        session["coupon_message_type"] = "error"

        return redirect(url_for("cart.cart"))

    valid, message, discount, verified_code = validate_coupon(
        code,
        user_id,
        subtotal
    )

    if valid:
        session["coupon_code"] = verified_code
        session["coupon_message"] = (
            f"{message} You saved ₹{discount:.2f}!"
        )
        session["coupon_message_type"] = "success"

    else:
        session.pop("coupon_code", None)
        session["coupon_message"] = message
        session["coupon_message_type"] = "error"

    return redirect(url_for("cart.cart"))


# -------------------------------------------------
# REMOVE COUPON
# -------------------------------------------------

@cart_bp.route("/remove-coupon", methods=["POST"])
def remove_coupon():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    session.pop("coupon_code", None)

    session["coupon_message"] = "Coupon removed."
    session["coupon_message_type"] = "info"

    return redirect(url_for("cart.cart"))


# -------------------------------------------------
# ADD TO CART
# -------------------------------------------------

@cart_bp.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    cursor.execute(
        """
        SELECT id, quantity
        FROM cart
        WHERE user_id = %s AND product_id = %s
        """,
        (user_id, product_id)
    )

    existing_item = cursor.fetchone()

    cursor.execute(
        "SELECT stock FROM products WHERE id = %s",
        (product_id,)
    )

    product = cursor.fetchone()

    if product is None:
        return "Product not found.", 404

    stock = int(product[0] or 0)

    if stock <= 0:
        return "This product is currently out of stock.", 400

    if existing_item:

        current_quantity = int(existing_item[1])

        if current_quantity >= stock:
            return "You cannot add more than the available stock.", 400

        cursor.execute(
            """
            UPDATE cart
            SET quantity = quantity + 1
            WHERE id = %s AND user_id = %s
            """,
            (existing_item[0], user_id)
        )

    else:

        cursor.execute(
            """
            INSERT INTO cart (user_id, product_id, quantity)
            VALUES (%s, %s, %s)
            """,
            (user_id, product_id, 1)
        )

    conn.commit()

    return redirect(url_for("cart.cart"))


# -------------------------------------------------
# UPDATE CART QUANTITY
# -------------------------------------------------

@cart_bp.route("/update-cart/<int:cart_id>", methods=["POST"])
def update_cart(cart_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    try:
        quantity = int(request.form.get("quantity", 1))
    except (TypeError, ValueError):
        return "Please enter a valid quantity.", 400

    if quantity < 1:
        quantity = 1

    cursor.execute(
        """
        SELECT products.stock
        FROM cart
        JOIN products ON cart.product_id = products.id
        WHERE cart.id = %s AND cart.user_id = %s
        """,
        (cart_id, user_id)
    )

    item = cursor.fetchone()

    if item is None:
        return "Cart item not found.", 404

    stock = int(item[0] or 0)

    if stock <= 0:
        return "This product is currently out of stock.", 400

    if quantity > stock:
        return f"Only {stock} item(s) are available.", 400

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


# -------------------------------------------------
# REMOVE CART ITEM
# -------------------------------------------------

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