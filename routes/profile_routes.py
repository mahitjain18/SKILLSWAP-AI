from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.db import query, execute
from logic.skill_normalizer import normalize_skill
from routes.helpers import login_required, current_user

profile_bp = Blueprint("profile", __name__)


def get_or_create_skill_id(name):
    normalized = normalize_skill(name)
    existing = query("SELECT id FROM skills WHERE name = ?", (normalized,), one=True)
    if existing:
        return existing["id"]
    return execute("INSERT INTO skills (name) VALUES (?)", (normalized,))


@profile_bp.route("/profile")
@login_required
def view_profile():
    user = current_user()
    have = query(
        """SELECT s.name, us.level FROM user_skills us
           JOIN skills s ON us.skill_id = s.id
           WHERE us.user_id = ? AND us.type = 'have'""",
        (user["id"],),
    )
    can_teach = query(
        """SELECT s.name FROM user_skills us JOIN skills s ON us.skill_id = s.id
           WHERE us.user_id = ? AND us.type = 'can_teach'""",
        (user["id"],),
    )
    want_to_learn = query(
        """SELECT s.name FROM user_skills us JOIN skills s ON us.skill_id = s.id
           WHERE us.user_id = ? AND us.type = 'want_to_learn'""",
        (user["id"],),
    )
    # profile completion: how many of 6 key fields + at least one skill are filled
    fields = [user["bio"], user["college"], user["branch"], user["experience"], user["availability"]]
    filled = sum(1 for f in fields if f) + (1 if have else 0)
    completion = round((filled / 6) * 100)

    return render_template(
        "profile.html", user=user, have=have, can_teach=can_teach,
        want_to_learn=want_to_learn, completion=completion,
    )


@profile_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    user = current_user()

    if request.method == "POST":
        execute(
            """UPDATE users SET college=?, branch=?, bio=?, experience=?, availability=?
               WHERE id=?""",
            (
                request.form.get("college", "").strip(),
                request.form.get("branch", "").strip(),
                request.form.get("bio", "").strip(),
                request.form.get("experience", "").strip(),
                request.form.get("availability", "").strip(),
                user["id"],
            ),
        )

        # Clear and re-insert skills each save (simplest approach for beginners)
        execute("DELETE FROM user_skills WHERE user_id = ?", (user["id"],))

        def save_skill_list(raw_text, type_):
            if not raw_text:
                return
            for chunk in raw_text.split(","):
                name = chunk.strip()
                if not name:
                    continue
                skill_id = get_or_create_skill_id(name)
                execute(
                    "INSERT INTO user_skills (user_id, skill_id, level, type) VALUES (?,?,?,?)",
                    (user["id"], skill_id, "Intermediate", type_),
                )

        save_skill_list(request.form.get("have_skills", ""), "have")
        save_skill_list(request.form.get("can_teach", ""), "can_teach")
        save_skill_list(request.form.get("want_to_learn", ""), "want_to_learn")

        flash("Profile updated!")
        return redirect(url_for("profile.view_profile"))

    return render_template("profile_edit.html", user=user)
