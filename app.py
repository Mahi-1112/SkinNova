from flask import Flask, render_template, request
from dotenv import load_dotenv
import os
import psycopg2

app = Flask(__name__)
load_dotenv()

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
    return render_template("index.html")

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