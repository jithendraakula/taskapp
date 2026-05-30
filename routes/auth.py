from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token

from models import db, User

# Blueprint groups all auth routes under a common name
auth_bp = Blueprint("auth", __name__)


# ─────────────────────────────────────────────
# POST /register
# Creates a new user account
# Body: { "username": "", "email": "", "password": "" }
# ─────────────────────────────────────────────
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    # Basic validation: check all fields are provided
    if not data or not data.get("username") or not data.get("email") or not data.get("password"):
        return jsonify({"error": "username, email, and password are required"}), 400

    # Check if username or email already exists
    if User.query.filter_by(username=data["username"]).first():
        return jsonify({"error": "Username already taken"}), 409

    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already registered"}), 409

    # Hash the password before saving (NEVER store plain text passwords!)
    hashed_password = generate_password_hash(data["password"])

    # Create new user object
    new_user = User(
        username=data["username"],
        email=data["email"],
        password=hashed_password
    )

    # Save to database
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User registered successfully!", "user_id": new_user.id}), 201


# ─────────────────────────────────────────────
# POST /login
# Returns a JWT token if credentials are valid
# Body: { "email": "", "password": "" }
# ─────────────────────────────────────────────
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    # Basic validation
    if not data or not data.get("email") or not data.get("password"):
        return jsonify({"error": "email and password are required"}), 400

    # Find user by email
    user = User.query.filter_by(email=data["email"]).first()

    # Check if user exists AND password matches
    if not user or not check_password_hash(user.password, data["password"]):
        return jsonify({"error": "Invalid email or password"}), 401

    # Create JWT token — identity is stored as string (user id)
    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        "message": "Login successful!",
        "access_token": access_token,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }), 200
