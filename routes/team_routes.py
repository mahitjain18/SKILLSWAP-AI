from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.db import query, execute
from logic.matching import analyze_team, recommend_for_gaps
from logic.nlp_parser import extract_skills
from routes.helpers import login_required, current_user

team_bp = Blueprint("team", __name__)


@team_bp.route("/teams")
@login_required
def list_teams():
    user = current_user()
    teams = query(
        """SELECT t.* FROM teams t
           JOIN team_members tm ON tm.team_id = t.id
           WHERE tm.user_id = ?""",
        (user["id"],),
    )
    all_users = query("SELECT id, name FROM users WHERE id != ?", (user["id"],))
    return render_template("team_builder.html", teams=teams, all_users=all_users)


@team_bp.route("/teams/create", methods=["POST"])
@login_required
def create_team():
    user = current_user()
    name = request.form.get("team_name", "").strip() or "My Team"
    requirements = request.form.get("requirements", "").strip()

    team_id = execute(
        "INSERT INTO teams (name, project_requirements, created_by) VALUES (?, ?, ?)",
        (name, requirements, user["id"]),
    )
    execute(
        "INSERT INTO team_members (team_id, user_id, role) VALUES (?, ?, ?)",
        (team_id, user["id"], "Creator"),
    )

    member_ids = request.form.getlist("member_ids")
    for member_id in member_ids:
        execute(
            "INSERT INTO team_members (team_id, user_id, role) VALUES (?, ?, ?)",
            (team_id, member_id, "Member"),
        )

    flash("Team created!")
    return redirect(url_for("team.team_analysis", team_id=team_id))


@team_bp.route("/teams/<int:team_id>/analysis")
@login_required
def team_analysis(team_id):
    team = query("SELECT * FROM teams WHERE id = ?", (team_id,), one=True)
    required_skills = extract_skills(team["project_requirements"] or "")
    analysis = analyze_team(team_id, required_skills)
    member_ids = [m["id"] for m in analysis["members"]]
    recommendations = recommend_for_gaps(analysis["missing"], exclude_user_ids=member_ids)
    return render_template(
        "team_analysis.html", team=team, analysis=analysis,
        required_skills=required_skills, recommendations=recommendations,
    )
