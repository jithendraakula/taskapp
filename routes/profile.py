from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User, Workspace, Note

profile_bp = Blueprint("profile", __name__)


# ─────────────────────────────────────────────
# GET /profile
# View your own profile + stats
# ─────────────────────────────────────────────
@profile_bp.route("/profile", methods=["GET"])
@jwt_required()
def get_profile():
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    # Count stats
    workspace_count = Workspace.query.filter_by(user_id=current_user_id).count()
    note_count      = Note.query.filter_by(user_id=current_user_id).count()

    return jsonify({
        "id":         user.id,
        "username":   user.username,
        "email":      user.email,
        "bio":        user.bio,
        "member_since": user.created_at.strftime("%Y-%m-%d"),
        "stats": {
            "workspaces": workspace_count,
            "notes":      note_count
        }
    }), 200


# ─────────────────────────────────────────────
# PUT /profile
# Update username, email, or bio
# Body: { "username":"", "email":"", "bio":"" }
# ─────────────────────────────────────────────
@profile_bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    # Check username isn't taken by someone else
    if data.get("username"):
        taken = User.query.filter_by(username=data["username"]).first()
        if taken and taken.id != current_user_id:
            return jsonify({"error": "Username already taken"}), 409
        user.username = data["username"]

    if data.get("email"):
        taken = User.query.filter_by(email=data["email"]).first()
        if taken and taken.id != current_user_id:
            return jsonify({"error": "Email already in use"}), 409
        user.email = data["email"]

    if data.get("bio") is not None:
        user.bio = data["bio"]

    db.session.commit()
    return jsonify({"message": "Profile updated!", "username": user.username}), 200


# ─────────────────────────────────────────────
# PUT /profile/password
# Change password
# Body: { "old_password":"", "new_password":"" }
# ─────────────────────────────────────────────
@profile_bp.route("/profile/password", methods=["PUT"])
@jwt_required()
def change_password():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()
    user = User.query.get(current_user_id)

    if not data or not data.get("old_password") or not data.get("new_password"):
        return jsonify({"error": "old_password and new_password are required"}), 400

    # Verify old password
    if not check_password_hash(user.password, data["old_password"]):
        return jsonify({"error": "Old password is incorrect"}), 401

    if len(data["new_password"]) < 6:
        return jsonify({"error": "New password must be at least 6 characters"}), 400

    user.password = generate_password_hash(data["new_password"])
    db.session.commit()
    return jsonify({"message": "Password changed successfully!"}), 200


# ─────────────────────────────────────────────
# GET /users/<id>
# View any user's public profile
# ─────────────────────────────────────────────
@profile_bp.route("/users/<int:user_id>", methods=["GET"])
@jwt_required()
def get_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify({
        "id":       user.id,
        "username": user.username,
        "bio":      user.bio,
        "member_since": user.created_at.strftime("%Y-%m-%d")
    }), 200
