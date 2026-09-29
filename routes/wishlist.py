from flask import Blueprint, render_template, request, session, redirect, url_for
from database.db import conn, cursor

wishlist_bp = Blueprint("wishlist", __name__)


@wishlist_bp.route("/wishlist/<int:product_id>")
def wishlist(product_id):

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    # Check whether product is already in wishlist
    cursor.execute(
        """
        SELECT id
        FROM wishlist
        WHERE user_id = %s AND product_id = %s
        """,
        (user_id, product_id)
    )

    existing = cursor.fetchone()

    if existing:
        # Remove from wishlist
        cursor.execute(
            """
            DELETE FROM wishlist
            WHERE user_id = %s AND product_id = %s
            """,
            (user_id, product_id)
        )
    else:
        # Add to wishlist
        cursor.execute(
            """
            INSERT INTO wishlist (user_id, product_id)
            VALUES (%s, %s)
            """,
            (user_id, product_id)
        )

    conn.commit()

    return redirect(request.referrer or url_for("products.products"))


@wishlist_bp.route("/wishlist")
def view_wishlist():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    cursor.execute(
        """
        SELECT
            products.id,
            products.name,
            products.brand,
            products.price,
            products.skin_type,
            products.description
        FROM wishlist
        JOIN products
            ON wishlist.product_id = products.id
        WHERE wishlist.user_id = %s
        ORDER BY wishlist.created_at DESC
        """,
        (user_id,)
    )

    wishlist_items = cursor.fetchall()

    return render_template(
        "wishlist.html",
        wishlist_items=wishlist_items
    )