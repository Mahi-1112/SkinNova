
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


# Make the cart quantity available to the shared navigation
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
        float(item[3] or 0) * int(item[4] or 0)
        for item in cart_items
    )

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )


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
