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
    host="localhost",
    database="skinnova_db",
    user="postgres",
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

    username = request.form.get("username")
    email = request.form.get("email")
    password = request.form.get("password")

    # Basic validation
    if not username or not email or not password:
        return "All fields are required."

    # Check whether email already exists
    cursor.execute(
        "SELECT id FROM users WHERE email = %s",
        (email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        return "An account with this email already exists."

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

    return "Registration successful!"

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email")
    password = request.form.get("password")

    # Find the user by email
    cursor.execute(
        "SELECT id, username, email, password FROM users WHERE email = %s",
        (email,)
    )

    user = cursor.fetchone()

    # Check whether the user exists
    if not user:
        return "Invalid email or password."

    # Get the stored password hash
    stored_password = user[3]

    # Compare entered password with stored hash
    if not check_password_hash(stored_password, password):
        return "Invalid email or password."

    session["user_id"] = user[0]
    session["username"] = user[1]

    return f"Login successful! Welcome, {user[1]}"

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

if __name__ == "__main__":
    app.run(debug=True)