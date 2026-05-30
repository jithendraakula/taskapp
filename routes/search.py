from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, Note, Workspace, Discussion, SharedResource

search_bp = Blueprint("search", __name__)


# ─────────────────────────────────────────────
# GET /search?q=<keyword>&type=<notes|workspaces|all>
# Search across notes, workspaces, discussions, resources
#
# Examples:
#   /search?q=machine learning
#   /search?q=deep learning&type=notes
#   /search?q=AI&type=workspaces
# ─────────────────────────────────────────────
@search_bp.route("/search", methods=["GET"])
@jwt_required()
def search():
    current_user_id = int(get_jwt_identity())
    keyword = request.args.get("q", "").strip()
    search_type = request.args.get("type", "all")  # notes | workspaces | discussions | resources | all

    if not keyword:
        return jsonify({"error": "Query parameter 'q' is required. Example: /search?q=machine learning"}), 400

    if len(keyword) < 2:
        return jsonify({"error": "Search keyword must be at least 2 characters"}), 400

    # SQL LIKE pattern for partial matching
    pattern = f"%{keyword}%"
    results = {}

    # ── Search Notes ──────────────────────────────
    if search_type in ("notes", "all"):
        notes = Note.query.filter(
            Note.user_id == current_user_id,
            db.or_(
                Note.title.ilike(pattern),
                Note.content.ilike(pattern)
            )
        ).all()

        results["notes"] = [
            {
                "id": n.id,
                "title": n.title,
                # Show a small snippet of content around the match
                "snippet": n.content[:120] + "..." if n.content and len(n.content) > 120 else n.content,
                "workspace_id": n.workspace_id
            }
            for n in notes
        ]

    # ── Search Workspaces ─────────────────────────
    if search_type in ("workspaces", "all"):
        workspaces = Workspace.query.filter(
            Workspace.user_id == current_user_id,
            db.or_(
                Workspace.name.ilike(pattern),
                Workspace.description.ilike(pattern)
            )
        ).all()

        results["workspaces"] = [
            {"id": w.id, "name": w.name, "description": w.description}
            for w in workspaces
        ]

    # ── Search Discussions ────────────────────────
    if search_type in ("discussions", "all"):
        discussions = Discussion.query.filter(
            Discussion.user_id == current_user_id,
            Discussion.message.ilike(pattern)
        ).all()

        results["discussions"] = [
            {
                "id": d.id,
                "message": d.message[:120] + "..." if len(d.message) > 120 else d.message,
                "workspace_id": d.workspace_id,
                "created_at": d.created_at.strftime("%Y-%m-%d %H:%M:%S")
            }
            for d in discussions
        ]

    # ── Search Resources ──────────────────────────
    if search_type in ("resources", "all"):
        resources = SharedResource.query.filter(
            SharedResource.user_id == current_user_id,
            db.or_(
                SharedResource.title.ilike(pattern),
                SharedResource.description.ilike(pattern)
            )
        ).all()

        results["resources"] = [
            {"id": r.id, "title": r.title, "url": r.url, "resource_type": r.resource_type}
            for r in resources
        ]

    # Count total results
    total = sum(len(v) for v in results.values())

    return jsonify({
        "query":   keyword,
        "type":    search_type,
        "total":   total,
        "results": results
    }), 200
