from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.db import query, execute
from routes.helpers import login_required, current_user

requests_bp = Blueprint("requests", __name__)


@requests_bp.route("/invite/<int:to_user_id>", methods=["POST"])
@login_required
def send_invite(to_user_id):
    """Used by the 'Invite' button on the Match Results page."""
    user = current_user()
    if to_user_id == user["id"]:
        flash("You can't invite yourself.")
        return redirect(request.referrer or url_for("dashboard"))

    already = query(
        """SELECT id FROM requests
           WHERE from_user_id=? AND to_user_id=? AND request_type='invite' AND status='pending'""",
        (user["id"], to_user_id),
    )
    if already:
        flash("You've already invited this person — waiting for a response.")
        return redirect(request.referrer or url_for("dashboard"))

    to_user = query("SELECT name FROM users WHERE id = ?", (to_user_id,), one=True)
    message = request.form.get("message", "").strip()

    execute(
        """INSERT INTO requests (from_user_id, to_user_id, request_type, message)
           VALUES (?, ?, 'invite', ?)""",
        (user["id"], to_user_id, message),
    )
    flash(f"Invite sent to {to_user['name'] if to_user else 'user'}!")
    return redirect(request.referrer or url_for("dashboard"))


@requests_bp.route("/connect/<int:to_user_id>", methods=["POST"])
@login_required
def send_connect(to_user_id):
    """Used by the 'Connect' button on the SkillSwap page."""
    user = current_user()
    if to_user_id == user["id"]:
        flash("You can't connect with yourself.")
        return redirect(request.referrer or url_for("skillswap.skillswap"))

    already = query(
        """SELECT id FROM requests
           WHERE from_user_id=? AND to_user_id=? AND request_type='skillswap' AND status='pending'""",
        (user["id"], to_user_id),
    )
    if already:
        flash("You've already sent a SkillSwap request to this person.")
        return redirect(request.referrer or url_for("skillswap.skillswap"))

    to_user = query("SELECT name FROM users WHERE id = ?", (to_user_id,), one=True)
    they_teach_you = request.form.get("they_teach_you", "")
    you_teach_them = request.form.get("you_teach_them", "")
    message = f"They teach you: {they_teach_you} | You teach them: {you_teach_them}"

    execute(
        """INSERT INTO requests (from_user_id, to_user_id, request_type, message)
           VALUES (?, ?, 'skillswap', ?)""",
        (user["id"], to_user_id, message),
    )
    flash(f"SkillSwap request sent to {to_user['name'] if to_user else 'user'}!")
    return redirect(request.referrer or url_for("skillswap.skillswap"))


@requests_bp.route("/requests")
@login_required
def view_requests():
    """Notifications page: requests you've received and requests you've sent."""
    user = current_user()

    received = query(
        """SELECT r.*, u.name AS from_name FROM requests r
           JOIN users u ON r.from_user_id = u.id
           WHERE r.to_user_id = ? ORDER BY r.created_at DESC""",
        (user["id"],),
    )
    sent = query(
        """SELECT r.*, u.name AS to_name FROM requests r
           JOIN users u ON r.to_user_id = u.id
           WHERE r.from_user_id = ? ORDER BY r.created_at DESC""",
        (user["id"],),
    )
    return render_template("requests.html", received=received, sent=sent)


@requests_bp.route("/requests/<int:request_id>/accept", methods=["POST"])
@login_required
def accept_request(request_id):
    user = current_user()
    req = query(
        "SELECT * FROM requests WHERE id = ? AND to_user_id = ?", (request_id, user["id"]), one=True
    )
    if req:
        execute("UPDATE requests SET status='accepted' WHERE id=?", (request_id,))
        flash("Request accepted!")
    return redirect(url_for("requests.view_requests"))


@requests_bp.route("/requests/<int:request_id>/decline", methods=["POST"])
@login_required
def decline_request(request_id):
    user = current_user()
    req = query(
        "SELECT * FROM requests WHERE id = ? AND to_user_id = ?", (request_id, user["id"]), one=True
    )
    if req:
        execute("UPDATE requests SET status='declined' WHERE id=?", (request_id,))
        flash("Request declined.")
    return redirect(url_for("requests.view_requests"))
