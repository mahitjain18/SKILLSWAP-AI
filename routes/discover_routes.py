from flask import Blueprint, render_template, request, session
from logic.nlp_parser import parse_request
from logic.matching import find_matches
from routes.helpers import login_required, current_user

discover_bp = Blueprint("discover", __name__)


@discover_bp.route("/discover", methods=["GET", "POST"])
@login_required
def discover():
    if request.method == "POST":
        text = request.form.get("request_text", "")
        parsed = parse_request(text)
        return render_template("discover.html", parsed=parsed, submitted=True)
    return render_template("discover.html", parsed=None, submitted=False)


@discover_bp.route("/match-results", methods=["POST"])
@login_required
def match_results():
    user = current_user()
    text = request.form.get("request_text", "")
    parsed = parse_request(text)
    matches = find_matches(user["id"], parsed["skills"], parsed["level"])
    return render_template(
        "match_results.html", parsed=parsed, matches=matches,
    )
