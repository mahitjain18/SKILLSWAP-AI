from flask import Blueprint, render_template
from logic.matching import find_skillswaps, get_user_skills
from routes.helpers import login_required, current_user

skillswap_bp = Blueprint("skillswap", __name__)


@skillswap_bp.route("/skillswap")
@login_required
def skillswap():
    user = current_user()
    can_teach = get_user_skills(user["id"], "can_teach")
    want_to_learn = get_user_skills(user["id"], "want_to_learn")
    matches = find_skillswaps(user["id"])
    return render_template(
        "skillswap.html", can_teach=can_teach, want_to_learn=want_to_learn, matches=matches,
    )
