from flask import Blueprint, render_template, request, session,url_for, redirect

from database.db import conn, cursor

profile_bp = Blueprint("profile", __name__)


@profile_bp.route("/profile")
def profile():

    if "user_id" not in session:
        return "Please log in to view your profile."

    user_id = session["user_id"]

    cursor.execute(
        "SELECT * FROM users WHERE id = %s",
        (user_id,)
    )

    user = cursor.fetchone()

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


@profile_bp.route("/edit-profile", methods=["GET", "POST"])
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


@profile_bp.route("/edit-allergies", methods=["GET", "POST"])
def edit_allergies():

    if "user_id" not in session:
        return "Please log in to manage your allergies."

    user_id = session["user_id"]

    cursor.execute(
        "SELECT id, name FROM allergies ORDER BY name"
    )

    all_allergies = cursor.fetchall()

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

    cursor.execute(
        """
        DELETE FROM user_allergies
        WHERE user_id = %s
        """,
        (user_id,)
    )

    for allergy_id in selected_ids:

        cursor.execute(
            """
            INSERT INTO user_allergies (user_id, allergy_id)
            VALUES (%s, %s)
            """,
            (user_id, allergy_id)
        )

    conn.commit()

    return redirect(url_for("profile.profile"))