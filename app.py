import email

from flask import Flask, render_template, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import os
import psycopg2

app = Flask(__name__)
load_dotenv()

app.secret_key = os.getenv("FLASK_SECRET_KEY")

#database connection
conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cursor = conn.cursor()


@app.route("/")
def home():
    cursor.execute("SELECT * FROM products LIMIT 4")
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

@app.route("/quiz")
def quiz():
    return render_template("quiz.html")

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return render_template("register.html")

    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    # Check required fields
    if not username or not email or not password or not confirm_password:
        return render_template(
            "register.html",
            error="All fields are required.",
            username=username,
            email=email
        )

    # Username validation
    if len(username) < 3:
        return render_template(
            "register.html",
            error="Username must be at least 3 characters long.",
            username=username,
            email=email
        )

    # Email validation
    if "@" not in email or "." not in email.split("@")[-1]:
        return render_template(
            "register.html",
            error="Please enter a valid email address.",
            username=username,
            email=email
        )

    # Password validation
    if len(password) < 8:
        return render_template(
        "register.html",
        error="Password must be at least 8 characters long.",
        username=username,
        email=email
        )

    if not any(char.isupper() for char in password):
        return render_template(
        "register.html",
        error="Password must contain at least one uppercase letter.",
        username=username,
        email=email
        )

    if not any(char.islower() for char in password):
        return render_template(
        "register.html",
        error="Password must contain at least one lowercase letter.",
        username=username,
        email=email
     )

    if not any(char.isdigit() for char in password):
        return render_template(
            "register.html",
            error="Password must contain at least one number.",
            username=username,
            email=email
        )
    

    if not any(not char.isalnum() for char in password):
        return render_template(
            "register.html",
            error="Password must contain at least one special character.",
            username=username,
            email=email
        )

    # Confirm password
    if password != confirm_password:
        return render_template(
            "register.html",
            error="Passwords do not match.",
            username=username,
            email=email
        )

    # Check whether email already exists
    cursor.execute(
        "SELECT id FROM users WHERE email = %s",
        (email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        return render_template(
            "register.html",
            error="An account with this email already exists.",
            username=username,
            email=email
        )

    # Check whether username already exists
    cursor.execute(
        "SELECT id FROM users WHERE username = %s",
        (username,)
    )

    existing_username = cursor.fetchone()

    if existing_username:
        return render_template(
            "register.html",
            error="This username is already taken. Please choose another.",
            username=username,
            email=email
        )

    # Hash the password
    hashed_password = generate_password_hash(password)

    # Insert the new user
    cursor.execute(
        """
        INSERT INTO users (username, email, password)
        VALUES (%s, %s, %s)
        """,
        (username, email, hashed_password)
    )

    conn.commit()

    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    # Check required fields
    if not email or not password:
        return render_template(
            "login.html",
            error="Email and password are required.",
            email=email
        )

    # Basic email validation
    if "@" not in email or "." not in email.split("@")[-1]:
        return render_template(
            "login.html",
            error="Please enter a valid email address.",
            email=email
        )

    # Find user
    cursor.execute(
    """
    SELECT id, username, email, password
    FROM users
    WHERE email = %s
    """,
    (email,)
)

    user = cursor.fetchone()

    # Invalid credentials
    if not user:
        return render_template(
            "login.html",
            error="Invalid email or password.",
            email=email
        )

    stored_password = user[3]

    # Check password
    if not check_password_hash(stored_password, password):
        return render_template(
            "login.html",
            error="Invalid email or password.",
            email=email
        )

    # Create session
    session["user_id"] = user[0]
    session["username"] = user[1]

    return redirect(url_for("home"))

@app.route("/logout")
def logout():

    session.clear()

    return "You have been logged out."

@app.route("/profile")
def profile():

    if "user_id" not in session:
        return "Please log in to view your profile."

    user_id = session["user_id"]

    cursor.execute(
        "SELECT * FROM users WHERE id = %s",
        (user_id,)
    )

    user = cursor.fetchone()
    
        # get allergies
    cursor.execute(
        """
        SELECT allergies.id, allergies.name
        FROM allergies
        JOIN user_allergies
            ON allergies.id = user_allergies.allergy_id
        WHERE user_allergies.user_id = %s
        """,
        (user_id,)
    )

    allergies = cursor.fetchall()

    # Get this user's assessment history
    cursor.execute(
        """
        SELECT
            id,
            skin_type,
            dry_score,
            oily_score,
            normal_score,
            combination_score,
            created_at
        FROM skin_assessments
        WHERE user_id = %s
        ORDER BY created_at DESC
        """,
        (user_id,)
    )

    assessments = cursor.fetchall()

    return render_template(       
        "profile.html",
        user=user,
        allergies=allergies,
        assessments=assessments
    )

@app.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():

    if "user_id" not in session:
        return "Please log in to edit your profile."

    user_id = session["user_id"]

    cursor.execute(
        "SELECT * FROM users WHERE id = %s",
        (user_id,)
    )

    user = cursor.fetchone()

    if user is None:
        session.clear()
        return "User not found."

    if request.method == "GET":
        return render_template("edit_profile.html", user=user)

    username = request.form.get("username")
    email = request.form.get("email")

    if not username or not email:
        return "Username and email are required."

    # Check whether another user already has this username
    cursor.execute(
        """
        SELECT id FROM users
        WHERE username = %s AND id != %s
        """,
        (username, user_id)
    )

    existing_username = cursor.fetchone()

    if existing_username:
        return "Username is already taken. Please choose another username."

    # Check whether another user already has this email
    cursor.execute(
        """
        SELECT id FROM users
        WHERE email = %s AND id != %s
        """,
        (email, user_id)
    )

    existing_email = cursor.fetchone()

    if existing_email:
        return "Email is already registered. Please use another email."

    # Update the user's profile
    cursor.execute(
        """
        UPDATE users
        SET username = %s, email = %s
        WHERE id = %s
        """,
        (username, email, user_id)
    )

    conn.commit()

    session["username"] = username

    return "Profile updated successfully."

@app.route("/edit-allergies", methods=["GET", "POST"])
def edit_allergies():

    if "user_id" not in session:
        return "Please log in to manage your allergies."

    user_id = session["user_id"]

    # Get all available allergies
    cursor.execute(
        "SELECT id, name FROM allergies ORDER BY name"
    )

    all_allergies = cursor.fetchall()

    # Get allergies already selected by this user
    cursor.execute(
        """
        SELECT allergy_id
        FROM user_allergies
        WHERE user_id = %s
        """,
        (user_id,)
    )

    selected_rows = cursor.fetchall()

    selected_allergies = [row[0] for row in selected_rows]

    if request.method == "GET":
        return render_template(
            "edit_allergies.html",
            all_allergies=all_allergies,
            selected_allergies=selected_allergies
        )

    selected_ids = request.form.getlist("allergies")

    # Remove previous selections
    cursor.execute(
        """
        DELETE FROM user_allergies
        WHERE user_id = %s
        """,
        (user_id,)
    )

    # Save new selections
    for allergy_id in selected_ids:

        cursor.execute(
            """
            INSERT INTO user_allergies (user_id, allergy_id)
            VALUES (%s, %s)
            """,
            (user_id, allergy_id)
        )

    conn.commit()

    return "Allergies updated successfully."

@app.route("/result", methods=["POST"])
def result():
    
    q1 = request.form.get("q1")
    q2 = request.form.get("q2")
    q3 = request.form.get("q3")
    q4 = request.form.get("q4")
    q5 = request.form.get("q5")
    q6 = request.form.get("q6")
    q7 = request.form.get("q7")
    q8 = request.form.get("q8")
    q9 = request.form.get("q9")
    q10 = request.form.get("q10")

    dry_score = 0
    oily_score = 0
    normal_score = 0
    combination_score = 0

    if q1 == "tight_dry":
        dry_score += 1
    elif q1 == "comfortable":
        normal_score += 1
    elif q1 == "oily_hour":
        oily_score += 1
    elif q1 == "dry_cheeks_oily_tzone":
        combination_score += 1

    if q2 == "never":
        dry_score += 1
    elif q2 == "slightly":
        normal_score += 1
    elif q2 == "very_oily":
        oily_score += 1
    elif q2 == "only_tzone":
        combination_score += 1

    if q3 == "always":
        dry_score += 1
    elif q3 == "sometimes":
        normal_score += 1
    elif q3 == "rarely":
        oily_score += 1
    elif q3 == "only_some_areas":
        combination_score += 1

    if q4 == "very_small":
        dry_score += 1
    elif q4 == "medium":
        normal_score += 1
    elif q4 == "large":
        oily_score += 1
    elif q4 == "large_nose_only":
        combination_score += 1

    if q5 == "never":
        normal_score += 1
    elif q5 == "occasionally":
        combination_score += 1
    elif q5 == "frequently":
        oily_score += 1
    elif q5 == "mostly_tzone":
        combination_score += 1

    if q6 == "never":
        dry_score += 1
    elif q6 == "sometimes":
        normal_score += 1
    elif q6 == "always":
        oily_score += 1
    elif q6 == "forehead_nose_only":
        combination_score += 1

    if q7 == "very_sensitive":
        dry_score += 1
    elif q7 == "slightly_sensitive":
        combination_score += 1
    elif q7 == "not_sensitive":
        normal_score += 1
    elif q7 == "occasionally_sensitive":
        combination_score += 1

    if q8 == "every_day":
        dry_score += 1
    elif q8 == "sometimes":
        normal_score += 1
    elif q8 == "rarely":
        oily_score += 1
    elif q8 == "only_winter":
        combination_score += 1

    if q9 == "becomes_dry":
        dry_score += 1
    elif q9 == "no_major_changes":
        normal_score += 1
    elif q9 == "becomes_oily":
        oily_score += 1
    elif q9 == "changes_by_area":
        combination_score += 1

    if q10 == "none":
        dry_score += 1
    elif q10 == "entire_face":
        oily_score += 1
    elif q10 == "forehead_nose":
        combination_score += 1
    elif q10 == "chin":
        combination_score += 1

    if dry_score >= oily_score and dry_score >= normal_score and dry_score >= combination_score:
        skin_type = "Dry Skin"
        summary = "Your skin tends to feel tight, dehydrated, or easily irritated, so hydration and barrier support should be your focus."
        tips = [
            "Choose a gentle, creamy cleanser.",
            "Layer hyaluronic acid and ceramides.",
            "Use a richer moisturizer and sunscreen daily."
        ]
    elif oily_score >= dry_score and oily_score >= normal_score and oily_score >= combination_score:
        skin_type = "Oily Skin"
        summary = "Your skin produces extra oil and may be more prone to shine, clogged pores, and breakouts."
        tips = [
            "Use a gel cleanser and lightweight moisturizer.",
            "Incorporate salicylic acid or niacinamide.",
            "Avoid heavy, pore-clogging products."
        ]
    elif combination_score >= dry_score and combination_score >= oily_score and combination_score >= normal_score:
        skin_type = "Combination Skin"
        summary = "Your skin is balanced in some areas and oilier in others, often with a shiny T-zone and drier cheeks."
        tips = [
            "Use lightweight hydration with targeted T-zone care.",
            "Multi-mask or zone-specific products can help.",
            "Keep your skincare routine balanced and non-stripping."
        ]
    else:
        skin_type = "Normal Skin"
        summary = "Your skin is well balanced with a healthy level of oil and hydration."
        tips = [
            "Cleanse your face twice daily.",
            "Moisturize every day.",
            "Always apply sunscreen before going outdoors."
        ]

   # Save the assessment result for the logged-in user
    if "user_id" in session:
        user_id = session["user_id"]

        cursor.execute(
        """
        INSERT INTO skin_assessments
        (
            user_id,
            skin_type,
            dry_score,
            oily_score,
            normal_score,
            combination_score
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            user_id,
            skin_type,
            dry_score,
            oily_score,
            normal_score,
            combination_score
        )
    )

    conn.commit()


    return render_template(
        "result.html",
        skin_type=skin_type,
        summary=summary,
        tips=tips,
        dry_score=dry_score,
        normal_score=normal_score,
        oily_score=oily_score,
        combination_score=combination_score
    )
    
    
@app.route("/products")
def products():
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    return render_template("products.html", products=products)

@app.route("/product/<int:product_id>")
def product_detail(product_id):

    cursor.execute(
        """
        SELECT
            id,
            name,
            brand,
            price,
            skin_type,
            description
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

@app.route("/wishlist/<int:product_id>")
def wishlist(product_id):

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("login"))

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

    return redirect(request.referrer or url_for("products"))

@app.route("/wishlist")
def view_wishlist():

    if "user_id" not in session:
        return redirect(url_for("login"))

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

# =========================
# CART
# =========================

@app.route("/cart")
def cart():

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("login"))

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


@app.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("login"))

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

    return redirect(url_for("cart"))


@app.route("/update-cart/<int:cart_id>", methods=["POST"])
def update_cart(cart_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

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

    return redirect(url_for("cart"))


@app.route("/remove-from-cart/<int:cart_id>", methods=["POST"])
def remove_from_cart(cart_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]

    cursor.execute(
        """
        DELETE FROM cart
        WHERE id = %s AND user_id = %s
        """,
        (cart_id, user_id)
    )

    conn.commit()

    return redirect(url_for("cart"))

@app.route("/checkout")
def checkout():

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("login"))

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
        return redirect(url_for("cart"))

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
@app.route("/place-order", methods=["POST"])
def place_order():

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("login"))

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
            return redirect(url_for("cart"))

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

@app.route("/orders")
def orders():

    if "user_id" not in session:
        return redirect(url_for("login"))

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

@app.route("/order/<int:order_id>")
def order_detail(order_id):

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("login"))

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
if __name__ == "__main__":
    app.run(debug=True)