from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, Workspace

workspace_bp = Blueprint("workspace", __name__)


# ─────────────────────────────────────────────
# POST /workspaces
# Create a new workspace (JWT required)
# Body: { "name": "", "description": "" }
# ─────────────────────────────────────────────
@workspace_bp.route("/workspaces", methods=["POST"])
@jwt_required()   # <-- This protects the route; user must send a valid JWT token
def create_workspace():
    current_user_id = int(get_jwt_identity())  # Get logged-in user's ID from token
    data = request.get_json()

    if not data or not data.get("name"):
        return jsonify({"error": "Workspace name is required"}), 400

    workspace = Workspace(
        name=data["name"],
        description=data.get("description", ""),
        user_id=current_user_id
    )

    db.session.add(workspace)
    db.session.commit()

    return jsonify({
        "message": "Workspace created!",
        "workspace": {
            "id": workspace.id,
            "name": workspace.name,
            "description": workspace.description
        }
    }), 201


# ─────────────────────────────────────────────
# GET /workspaces
# Get all workspaces belonging to logged-in user
# ─────────────────────────────────────────────
@workspace_bp.route("/workspaces", methods=["GET"])
@jwt_required()
def get_workspaces():
    current_user_id = int(get_jwt_identity())

    # Fetch only workspaces that belong to this user
    workspaces = Workspace.query.filter_by(user_id=current_user_id).all()

    result = []
    for ws in workspaces:
        result.append({
            "id": ws.id,
            "name": ws.name,
            "description": ws.description
        })

    return jsonify({"workspaces": result}), 200


# ─────────────────────────────────────────────
# GET /workspaces/<id>
# Get a single workspace by ID
# ─────────────────────────────────────────────
@workspace_bp.route("/workspaces/<int:workspace_id>", methods=["GET"])
@jwt_required()
def get_single_workspace(workspace_id):
    current_user_id = int(get_jwt_identity())

    workspace = Workspace.query.filter_by(id=workspace_id, user_id=current_user_id).first()

    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    return jsonify({
        "id": workspace.id,
        "name": workspace.name,
        "description": workspace.description
    }), 200


# ─────────────────────────────────────────────
# PUT /workspaces/<id>
# Update a workspace
# Body: { "name": "", "description": "" }
# ─────────────────────────────────────────────
@workspace_bp.route("/workspaces/<int:workspace_id>", methods=["PUT"])
@jwt_required()
def update_workspace(workspace_id):
    current_user_id = int(get_jwt_identity())
    data = request.get_json()

    workspace = Workspace.query.filter_by(id=workspace_id, user_id=current_user_id).first()

    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    # Update only the fields that were provided
    if data.get("name"):
        workspace.name = data["name"]
    if data.get("description") is not None:
        workspace.description = data["description"]

    db.session.commit()

    return jsonify({"message": "Workspace updated!", "id": workspace.id}), 200


# ─────────────────────────────────────────────
# DELETE /workspaces/<id>
# Delete a workspace
# ─────────────────────────────────────────────
@workspace_bp.route("/workspaces/<int:workspace_id>", methods=["DELETE"])
@jwt_required()
def delete_workspace(workspace_id):
    current_user_id = int(get_jwt_identity())

    workspace = Workspace.query.filter_by(id=workspace_id, user_id=current_user_id).first()

    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    db.session.delete(workspace)
    db.session.commit()

    return jsonify({"message": "Workspace deleted successfully!"}), 200
