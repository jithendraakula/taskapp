from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, Note, NoteVersion

versions_bp = Blueprint("versions", __name__)


# ─────────────────────────────────────────────
# GET /notes/<id>/versions
# Get all saved versions of a note
# ─────────────────────────────────────────────
@versions_bp.route("/notes/<int:note_id>/versions", methods=["GET"])
@jwt_required()
def get_versions(note_id):
    current_user_id = int(get_jwt_identity())

    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    versions = NoteVersion.query.filter_by(note_id=note_id)\
                                .order_by(NoteVersion.version_no.desc()).all()

    return jsonify({
        "note_id":  note_id,
        "note_title": note.title,
        "total_versions": len(versions),
        "versions": [
            {
                "version_no": v.version_no,
                "title":      v.title,
                "content":    v.content,
                "saved_by":   v.user_id,
                "saved_at":   v.saved_at.strftime("%Y-%m-%d %H:%M:%S")
            }
            for v in versions
        ]
    }), 200


# ─────────────────────────────────────────────
# POST /notes/<id>/versions
# Manually save a snapshot of the current note
# ─────────────────────────────────────────────
@versions_bp.route("/notes/<int:note_id>/versions", methods=["POST"])
@jwt_required()
def save_version(note_id):
    current_user_id = int(get_jwt_identity())

    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    # Calculate next version number
    last_version = NoteVersion.query.filter_by(note_id=note_id)\
                                    .order_by(NoteVersion.version_no.desc()).first()
    next_version = (last_version.version_no + 1) if last_version else 1

    version = NoteVersion(
        note_id=note_id,
        user_id=current_user_id,
        title=note.title,
        content=note.content,
        version_no=next_version
    )
    db.session.add(version)
    db.session.commit()

    return jsonify({
        "message":    f"Version {next_version} saved!",
        "version_no": next_version,
        "saved_at":   version.saved_at.strftime("%Y-%m-%d %H:%M:%S")
    }), 201


# ─────────────────────────────────────────────
# POST /notes/<id>/restore/<version_no>
# Restore a note to a previous version
# ─────────────────────────────────────────────
@versions_bp.route("/notes/<int:note_id>/restore/<int:version_no>", methods=["POST"])
@jwt_required()
def restore_version(note_id, version_no):
    current_user_id = int(get_jwt_identity())

    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    version = NoteVersion.query.filter_by(note_id=note_id, version_no=version_no).first()
    if not version:
        return jsonify({"error": f"Version {version_no} not found"}), 404

    # Save current state as a new version before restoring
    last = NoteVersion.query.filter_by(note_id=note_id)\
                            .order_by(NoteVersion.version_no.desc()).first()
    backup = NoteVersion(
        note_id=note_id,
        user_id=current_user_id,
        title=note.title,
        content=note.content,
        version_no=(last.version_no + 1) if last else 1
    )
    db.session.add(backup)

    # Restore the old version
    note.title   = version.title
    note.content = version.content
    db.session.commit()

    return jsonify({
        "message": f"Note restored to version {version_no}!",
        "note": {"id": note.id, "title": note.title}
    }), 200
