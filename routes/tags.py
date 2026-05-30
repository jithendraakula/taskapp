from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, Tag, Note, Workspace

tags_bp = Blueprint("tags", __name__)


# ─────────────────────────────────────────────
# POST /tags
# Create a new tag
# Body: { "name": "machine-learning" }
# ─────────────────────────────────────────────
@tags_bp.route("/tags", methods=["POST"])
@jwt_required()
def create_tag():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or not data.get("name"):
        return jsonify({"error": "Tag name is required"}), 400

    # Tag names are unique — check if already exists
    existing = Tag.query.filter_by(name=data["name"].lower().strip()).first()
    if existing:
        return jsonify({"message": "Tag already exists", "tag": {"id": existing.id, "name": existing.name}}), 200

    tag = Tag(name=data["name"].lower().strip(), user_id=current_user_id)
    db.session.add(tag)
    db.session.commit()

    return jsonify({"message": "Tag created!", "tag": {"id": tag.id, "name": tag.name}}), 201


# ─────────────────────────────────────────────
# GET /tags
# Get all tags
# ─────────────────────────────────────────────
@tags_bp.route("/tags", methods=["GET"])
@jwt_required()
def get_tags():
    tags = Tag.query.all()
    return jsonify({"tags": [{"id": t.id, "name": t.name} for t in tags]}), 200


# ─────────────────────────────────────────────
# DELETE /tags/<id>
# Delete a tag
# ─────────────────────────────────────────────
@tags_bp.route("/tags/<int:tag_id>", methods=["DELETE"])
@jwt_required()
def delete_tag(tag_id):
    current_user_id = int(get_jwt_identity())
    tag = Tag.query.filter_by(id=tag_id, user_id=current_user_id).first()
    if not tag:
        return jsonify({"error": "Tag not found or not yours"}), 404
    db.session.delete(tag)
    db.session.commit()
    return jsonify({"message": "Tag deleted!"}), 200


# ─────────────────────────────────────────────
# POST /notes/<id>/tags
# Add a tag to a note
# Body: { "tag_id": 1 }
# ─────────────────────────────────────────────
@tags_bp.route("/notes/<int:note_id>/tags", methods=["POST"])
@jwt_required()
def add_tag_to_note(note_id):
    current_user_id = int(get_jwt_identity())
    data = request.get_json()

    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    tag = Tag.query.get(data.get("tag_id"))
    if not tag:
        return jsonify({"error": "Tag not found"}), 404

    if tag in note.tags:
        return jsonify({"message": "Tag already applied to this note"}), 200

    note.tags.append(tag)
    db.session.commit()
    return jsonify({"message": f"Tag '{tag.name}' added to note '{note.title}'"}), 200


# ─────────────────────────────────────────────
# DELETE /notes/<id>/tags/<tag_id>
# Remove a tag from a note
# ─────────────────────────────────────────────
@tags_bp.route("/notes/<int:note_id>/tags/<int:tag_id>", methods=["DELETE"])
@jwt_required()
def remove_tag_from_note(note_id, tag_id):
    current_user_id = int(get_jwt_identity())

    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    tag = Tag.query.get(tag_id)
    if not tag or tag not in note.tags:
        return jsonify({"error": "Tag not on this note"}), 404

    note.tags.remove(tag)
    db.session.commit()
    return jsonify({"message": "Tag removed from note"}), 200


# ─────────────────────────────────────────────
# POST /workspaces/<id>/tags
# Add a tag to a workspace
# Body: { "tag_id": 1 }
# ─────────────────────────────────────────────
@tags_bp.route("/workspaces/<int:workspace_id>/tags", methods=["POST"])
@jwt_required()
def add_tag_to_workspace(workspace_id):
    current_user_id = int(get_jwt_identity())
    data = request.get_json()

    workspace = Workspace.query.filter_by(id=workspace_id, user_id=current_user_id).first()
    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    tag = Tag.query.get(data.get("tag_id"))
    if not tag:
        return jsonify({"error": "Tag not found"}), 404

    if tag in workspace.tags:
        return jsonify({"message": "Tag already on workspace"}), 200

    workspace.tags.append(tag)
    db.session.commit()
    return jsonify({"message": f"Tag '{tag.name}' added to workspace '{workspace.name}'"}), 200
