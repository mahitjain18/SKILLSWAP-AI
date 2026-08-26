from flask import Flask, render_template, session
import config
from models.db import init_db, query
from routes.helpers import login_required, current_user
from routes.auth_routes import auth_bp
from routes.profile_routes import profile_bp
from routes.discover_routes import discover_bp
from routes.team_routes import team_bp
from routes.skillswap_routes import skillswap_bp
from routes.requests_routes import requests_bp
from logic.matching import find_skillswaps

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

app.register_blueprint(auth_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(discover_bp)
app.register_blueprint(team_bp)
app.register_blueprint(skillswap_bp)
app.register_blueprint(requests_bp)

# Create the database tables as soon as the app is imported (not just when
# run directly). This matters for hosting services like Render, which start
# the app through a production server (gunicorn) instead of "python app.py".
init_db()

# If the database has no users yet (first deploy, or a fresh restart on a
# host that resets storage), automatically load the demo accounts so the
# site isn't empty when judges open the link.
existing_users = query("SELECT id FROM users LIMIT 1")
if not existing_users:
    from seed_demo_data import seed
    seed()


@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()

    have_skills = query(
        """SELECT s.name FROM user_skills us JOIN skills s ON us.skill_id = s.id
           WHERE us.user_id = ? AND us.type = 'have'""",
        (user["id"],),
    )
    fields = [user["bio"], user["college"], user["branch"], user["experience"], user["availability"]]
    filled = sum(1 for f in fields if f) + (1 if have_skills else 0)
    completion = round((filled / 6) * 100)

    teams = query(
        """SELECT t.* FROM teams t JOIN team_members tm ON tm.team_id = t.id
           WHERE tm.user_id = ?""",
        (user["id"],),
    )

    swap_matches = find_skillswaps(user["id"], limit=3)

    pending_received = query(
        """SELECT r.*, u.name AS from_name FROM requests r
           JOIN users u ON r.from_user_id = u.id
           WHERE r.to_user_id = ? AND r.status = 'pending'
           ORDER BY r.created_at DESC""",
        (user["id"],),
    )

    return render_template(
        "dashboard.html", user=user, completion=completion,
        teams=teams, swap_matches=swap_matches, pending_received=pending_received,
    )


if __name__ == "__main__":
    app.run(debug=True)
    
