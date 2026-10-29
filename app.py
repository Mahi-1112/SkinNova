import email

from flask import Flask, render_template, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import os

from database.db import conn, cursor
from routes.auth import auth_bp
from routes.profile import profile_bp
from routes.quiz import quiz_bp
from routes.products import products_bp
from routes.wishlist import wishlist_bp
from routes.cart import cart_bp
from routes.orders import orders_bp
from routes.admin import admin_bp
app = Flask(__name__)

app.register_blueprint(auth_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(quiz_bp)
app.register_blueprint(products_bp)
app.register_blueprint(wishlist_bp)
app.register_blueprint(cart_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(admin_bp)
load_dotenv()

app.secret_key = os.getenv("FLASK_SECRET_KEY")


@app.route("/")
def home():
    cursor.execute("""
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
        ORDER BY id
        LIMIT 4
    """)

    featured_products = cursor.fetchall()

    return render_template(
        "index.html",
        featured_products=featured_products
    )

@app.route("/normal")
def normal():
    return render_template("normal.html")

@app.route("/dry")
def dry():
    return render_template("dry.html")

@app.route("/oily")
def oily():
    return render_template("oily.html")

@app.route("/combination")
def combination():
    return render_template("combination.html")
    
    


@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/skintypes")
def skintypes():
    return render_template("skintypes.html")

#testconection to database 
@app.route("/testdb")
def testdb():
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    return str(products)

if __name__ == "__main__":
    app.run(debug=True)