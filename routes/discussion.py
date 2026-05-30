from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, Discussion, Workspace

discussion_bp = Blueprint("discussion", __name__)


# ─────────────────────────────────────────────
# POST /discussions
# Post a message in a workspace
# Body: { "workspace_id": 1, "message": "Hello team!" }
# ─────────────────────────────────────────────
@discussion_bp.route("/discussions", methods=["POST"])
@jwt_required()
def post_discussion():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or not data.get("workspace_id") or not data.get("message"):
        return jsonify({"error": "workspace_id and message are required"}), 400

    # Verify workspace exists (any user can post in any workspace they know)
    workspace = Workspace.query.get(data["workspace_id"])
    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    discussion = Discussion(
        message=data["message"],
        workspace_id=data["workspace_id"],
        user_id=current_user_id
    )

    db.session.add(discussion)
    db.session.commit()

    return jsonify({
        "message": "Discussion posted!",
        "discussion": {
            "id": discussion.id,
            "message": discussion.message,
            "workspace_id": discussion.workspace_id,
            "user_id": discussion.user_id,
            "created_at": discussion.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }
    }), 201


# ─────────────────────────────────────────────
# GET /discussions/<workspace_id>
# Get all discussions for a workspace
# ─────────────────────────────────────────────
@discussion_bp.route("/discussions/<int:workspace_id>", methods=["GET"])
@jwt_required()
def get_discussions(workspace_id):
    # Check workspace exists
    workspace = Workspace.query.get(workspace_id)
    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    # Get all messages in this workspace, ordered by time
    discussions = Discussion.query.filter_by(workspace_id=workspace_id)\
                                  .order_by(Discussion.created_at.asc()).all()

    result = []
    for d in discussions:
        result.append({
            "id": d.id,
            "message": d.message,
            "user_id": d.user_id,
            "created_at": d.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    return jsonify({
        "workspace_id": workspace_id,
        "discussions": result
    }), 200
