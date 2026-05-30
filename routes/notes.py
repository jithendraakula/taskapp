from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

from models import db, Note, Workspace, NoteVersion

notes_bp = Blueprint("notes", __name__)


# ─────────────────────────────────────────────
# POST /notes
# Create a note — also auto-saves version 1
# Body: { "title":"", "content":"", "workspace_id":1 }
# ─────────────────────────────────────────────
@notes_bp.route("/notes", methods=["POST"])
@jwt_required()
def create_note():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or not data.get("title") or not data.get("workspace_id"):
        return jsonify({"error": "title and workspace_id are required"}), 400

    workspace = Workspace.query.filter_by(id=data["workspace_id"], user_id=current_user_id).first()
    if not workspace:
        return jsonify({"error": "Workspace not found or not yours"}), 404

    note = Note(
        title=data["title"],
        content=data.get("content", ""),
        workspace_id=data["workspace_id"],
        user_id=current_user_id
    )
    db.session.add(note)
    db.session.flush()  # get note.id before commit

    # Auto-save version 1 on creation
    v1 = NoteVersion(note_id=note.id, user_id=current_user_id,
                     title=note.title, content=note.content, version_no=1)
    db.session.add(v1)
    db.session.commit()

    return jsonify({
        "message": "Note created!",
        "note": {
            "id": note.id, "title": note.title,
            "content": note.content, "workspace_id": note.workspace_id,
            "tags": []
        }
    }), 201


# ─────────────────────────────────────────────
# GET /notes
# Get all notes (optionally filter by workspace)
# /notes?workspace_id=1
# ─────────────────────────────────────────────
@notes_bp.route("/notes", methods=["GET"])
@jwt_required()
def get_notes():
    current_user_id = int(get_jwt_identity())
    workspace_id = request.args.get("workspace_id")

    query = Note.query.filter_by(user_id=current_user_id)
    if workspace_id:
        query = query.filter_by(workspace_id=int(workspace_id))

    notes = query.order_by(Note.updated_at.desc()).all()

    return jsonify({
        "notes": [
            {
                "id": n.id, "title": n.title,
                "content": n.content, "workspace_id": n.workspace_id,
                "tags": [{"id": t.id, "name": t.name} for t in n.tags],
                "created_at": n.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "updated_at": n.updated_at.strftime("%Y-%m-%d %H:%M:%S")
            }
            for n in notes
        ]
    }), 200


# ─────────────────────────────────────────────
# GET /notes/<id>
# ─────────────────────────────────────────────
@notes_bp.route("/notes/<int:note_id>", methods=["GET"])
@jwt_required()
def get_single_note(note_id):
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    return jsonify({
        "id": note.id, "title": note.title, "content": note.content,
        "workspace_id": note.workspace_id,
        "tags": [{"id": t.id, "name": t.name} for t in note.tags],
        "version_count": len(note.versions),
        "created_at": note.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        "updated_at": note.updated_at.strftime("%Y-%m-%d %H:%M:%S")
    }), 200


# ─────────────────────────────────────────────
# PUT /notes/<id>
# Update note — auto-saves new version
# ─────────────────────────────────────────────
@notes_bp.route("/notes/<int:note_id>", methods=["PUT"])
@jwt_required()
def update_note(note_id):
    current_user_id = int(get_jwt_identity())
    data = request.get_json()
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    if data.get("title"):          note.title = data["title"]
    if data.get("content") is not None: note.content = data["content"]
    note.updated_at = datetime.utcnow()

    # Auto-save version on every update
    last = NoteVersion.query.filter_by(note_id=note_id)\
                            .order_by(NoteVersion.version_no.desc()).first()
    new_v = NoteVersion(
        note_id=note_id, user_id=current_user_id,
        title=note.title, content=note.content,
        version_no=(last.version_no + 1) if last else 1
    )
    db.session.add(new_v)
    db.session.commit()

    return jsonify({"message": "Note updated!", "id": note.id,
                    "version_saved": new_v.version_no}), 200


# ─────────────────────────────────────────────
# DELETE /notes/<id>
# ─────────────────────────────────────────────
@notes_bp.route("/notes/<int:note_id>", methods=["DELETE"])
@jwt_required()
def delete_note(note_id):
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    # Delete all versions first
    NoteVersion.query.filter_by(note_id=note_id).delete()
    db.session.delete(note)
    db.session.commit()
    return jsonify({"message": "Note and all its versions deleted!"}), 200
