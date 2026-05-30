from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, SharedResource, Workspace

resources_bp = Blueprint("resources", __name__)


# ─────────────────────────────────────────────
# POST /resources
# Share a resource (link, paper, dataset) in a workspace
# Body: { "title":"", "url":"", "description":"", "resource_type":"link", "workspace_id":1 }
# ─────────────────────────────────────────────
@resources_bp.route("/resources", methods=["POST"])
@jwt_required()
def create_resource():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or not data.get("title") or not data.get("workspace_id"):
        return jsonify({"error": "title and workspace_id are required"}), 400

    # Verify workspace exists
    workspace = Workspace.query.get(data["workspace_id"])
    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    # Allowed resource types
    allowed_types = ["link", "dataset", "paper", "other"]
    rtype = data.get("resource_type", "link")
    if rtype not in allowed_types:
        return jsonify({"error": f"resource_type must be one of {allowed_types}"}), 400

    resource = SharedResource(
        title=data["title"],
        url=data.get("url", ""),
        description=data.get("description", ""),
        resource_type=rtype,
        workspace_id=data["workspace_id"],
        user_id=current_user_id
    )

    db.session.add(resource)
    db.session.commit()

    return jsonify({
        "message": "Resource shared!",
        "resource": {
            "id": resource.id,
            "title": resource.title,
            "url": resource.url,
            "resource_type": resource.resource_type,
            "workspace_id": resource.workspace_id
        }
    }), 201


# ─────────────────────────────────────────────
# GET /resources/<workspace_id>
# Get all resources for a workspace
# ─────────────────────────────────────────────
@resources_bp.route("/resources/<int:workspace_id>", methods=["GET"])
@jwt_required()
def get_resources(workspace_id):
    workspace = Workspace.query.get(workspace_id)
    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    # Optional filter by resource_type: /resources/1?type=paper
    rtype = request.args.get("type")
    query = SharedResource.query.filter_by(workspace_id=workspace_id)
    if rtype:
        query = query.filter_by(resource_type=rtype)

    resources = query.order_by(SharedResource.created_at.desc()).all()

    result = []
    for r in resources:
        result.append({
            "id": r.id,
            "title": r.title,
            "url": r.url,
            "description": r.description,
            "resource_type": r.resource_type,
            "shared_by": r.user_id,
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    return jsonify({"workspace_id": workspace_id, "resources": result}), 200


# ─────────────────────────────────────────────
# PUT /resources/<id>
# Update a resource
# ─────────────────────────────────────────────
@resources_bp.route("/resources/<int:resource_id>", methods=["PUT"])
@jwt_required()
def update_resource(resource_id):
    current_user_id = int(get_jwt_identity())
    data = request.get_json()

    resource = SharedResource.query.filter_by(id=resource_id, user_id=current_user_id).first()
    if not resource:
        return jsonify({"error": "Resource not found or not yours"}), 404

    if data.get("title"):        resource.title = data["title"]
    if data.get("url"):          resource.url = data["url"]
    if data.get("description"):  resource.description = data["description"]
    if data.get("resource_type"): resource.resource_type = data["resource_type"]

    db.session.commit()
    return jsonify({"message": "Resource updated!", "id": resource.id}), 200


# ─────────────────────────────────────────────
# DELETE /resources/<id>
# Delete a resource
# ─────────────────────────────────────────────
@resources_bp.route("/resources/<int:resource_id>", methods=["DELETE"])
@jwt_required()
def delete_resource(resource_id):
    current_user_id = int(get_jwt_identity())

    resource = SharedResource.query.filter_by(id=resource_id, user_id=current_user_id).first()
    if not resource:
        return jsonify({"error": "Resource not found or not yours"}), 404

    db.session.delete(resource)
    db.session.commit()
    return jsonify({"message": "Resource deleted!"}), 200
