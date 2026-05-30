from flask import Flask
from flask_jwt_extended import JWTManager

from config import Config
from models import db

# Import all blueprints
from routes.auth       import auth_bp
from routes.workspace  import workspace_bp
from routes.notes      import notes_bp
from routes.discussion import discussion_bp
from routes.tags       import tags_bp
from routes.resources  import resources_bp
from routes.profile    import profile_bp
from routes.search     import search_bp
from routes.versions   import versions_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    JWTManager(app)

    # Register all blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(workspace_bp)
    app.register_blueprint(notes_bp)
    app.register_blueprint(discussion_bp)
    app.register_blueprint(tags_bp)
    app.register_blueprint(resources_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(versions_bp)

    with app.app_context():
        db.create_all()
        print("✅ All database tables created!")
        print("🚀 Server running at http://127.0.0.1:5000")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
