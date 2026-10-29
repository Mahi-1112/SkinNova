from flask import Blueprint, render_template
from database.db import cursor

products_bp = Blueprint("products", __name__)


@products_bp.route("/products")
def products():

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    return render_template(
        "products.html",
        products=products
    )


@products_bp.route("/product/<int:product_id>")
def product_detail(product_id):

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

    if product is None:
        return "Product not found.", 404

    return render_template(
        "product_details.html",
        product=product
    )