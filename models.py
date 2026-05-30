from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


# ─────────────────────────────────────────────
# USER MODEL
# ─────────────────────────────────────────────
class User(db.Model):
    __tablename__ = "users"

    id         = db.Column(db.Integer, primary_key=True)
    username   = db.Column(db.String(80),  unique=True, nullable=False)
    email      = db.Column(db.String(120), unique=True, nullable=False)
    password   = db.Column(db.String(200), nullable=False)
    bio        = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    workspaces     = db.relationship("Workspace",     backref="owner",   lazy=True)
    notes          = db.relationship("Note",          backref="author",  lazy=True)
    discussions    = db.relationship("Discussion",    backref="poster",  lazy=True)
    shared_items   = db.relationship("SharedResource", backref="sharer", lazy=True)
    note_versions  = db.relationship("NoteVersion",   backref="editor",  lazy=True)

    def __repr__(self):
        return f"<User {self.username}>"


# ─────────────────────────────────────────────
# TAG MODEL
# Tags can be applied to notes and workspaces
# ─────────────────────────────────────────────
class Tag(db.Model):
    __tablename__ = "tags"

    id      = db.Column(db.Integer, primary_key=True)
    name    = db.Column(db.String(50), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    def __repr__(self):
        return f"<Tag {self.name}>"


# Many-to-many: notes ↔ tags
note_tags = db.Table("note_tags",
    db.Column("note_id", db.Integer, db.ForeignKey("notes.id"),  nullable=False),
    db.Column("tag_id",  db.Integer, db.ForeignKey("tags.id"),   nullable=False)
)

# Many-to-many: workspaces ↔ tags
workspace_tags = db.Table("workspace_tags",
    db.Column("workspace_id", db.Integer, db.ForeignKey("workspaces.id"), nullable=False),
    db.Column("tag_id",       db.Integer, db.ForeignKey("tags.id"),       nullable=False)
)


# ─────────────────────────────────────────────
# WORKSPACE MODEL
# ─────────────────────────────────────────────
class Workspace(db.Model):
    __tablename__ = "workspaces"

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    notes       = db.relationship("Note",           backref="workspace", lazy=True)
    discussions = db.relationship("Discussion",     backref="workspace", lazy=True)
    resources   = db.relationship("SharedResource", backref="workspace", lazy=True)
    tags        = db.relationship("Tag", secondary=workspace_tags, lazy="subquery",
                                  backref=db.backref("workspaces", lazy=True))

    def __repr__(self):
        return f"<Workspace {self.name}>"


# ─────────────────────────────────────────────
# NOTE MODEL
# ─────────────────────────────────────────────
class Note(db.Model):
    __tablename__ = "notes"

    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(200), nullable=False)
    content      = db.Column(db.Text, nullable=True)
    workspace_id = db.Column(db.Integer, db.ForeignKey("workspaces.id"), nullable=False)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"),      nullable=False)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Tags applied to this note
    tags     = db.relationship("Tag", secondary=note_tags, lazy="subquery",
                               backref=db.backref("notes", lazy=True))
    # Version history
    versions = db.relationship("NoteVersion", backref="note", lazy=True)

    def __repr__(self):
        return f"<Note {self.title}>"


# ─────────────────────────────────────────────
# NOTE VERSION MODEL
# Saves a snapshot every time a note is edited
# ─────────────────────────────────────────────
class NoteVersion(db.Model):
    __tablename__ = "note_versions"

    id         = db.Column(db.Integer, primary_key=True)
    note_id    = db.Column(db.Integer, db.ForeignKey("notes.id"),  nullable=False)
    user_id    = db.Column(db.Integer, db.ForeignKey("users.id"),  nullable=False)
    title      = db.Column(db.String(200), nullable=False)
    content    = db.Column(db.Text, nullable=True)
    version_no = db.Column(db.Integer, nullable=False, default=1)
    saved_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<NoteVersion note={self.note_id} v={self.version_no}>"


# ─────────────────────────────────────────────
# DISCUSSION MODEL
# ─────────────────────────────────────────────
class Discussion(db.Model):
    __tablename__ = "discussions"

    id           = db.Column(db.Integer, primary_key=True)
    message      = db.Column(db.Text, nullable=False)
    workspace_id = db.Column(db.Integer, db.ForeignKey("workspaces.id"), nullable=False)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"),      nullable=False)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Discussion {self.id}>"


# ─────────────────────────────────────────────
# SHARED RESOURCE MODEL
# Links (URLs/datasets) shared inside a workspace
# ─────────────────────────────────────────────
class SharedResource(db.Model):
    __tablename__ = "shared_resources"

    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(200), nullable=False)
    url          = db.Column(db.String(500), nullable=True)
    description  = db.Column(db.Text, nullable=True)
    resource_type = db.Column(db.String(50), default="link")  # link / dataset / paper / other
    workspace_id = db.Column(db.Integer, db.ForeignKey("workspaces.id"), nullable=False)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"),      nullable=False)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<SharedResource {self.title}>"
