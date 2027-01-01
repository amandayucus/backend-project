from datetime import datetime, timedelta, timezone
import jwt
from flask import Blueprint, current_app, jsonify, request, g
from werkzeug.security import check_password_hash, generate_password_hash
from flask_jwt_extended import jwt_required, get_jwt_identity
from .models import User
from .extensions import db
from .auth_utils import require_auth

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}

    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not email:
        return jsonify({
            "code": "validation_error",
            "message": "Email is required"
        }), 400

    if not password or len(password) < 8:
        return jsonify({
            "code": "validation_error",
            "message": "Password must be at least 8 characters"
        }), 400

    existing = User.query.filter_by(email=email).first()
    if existing:
        return jsonify({
            "code": "email_already_registered",
            "message": "Email is already in use"
        }), 409

    user = User(
        email=email,
        password_hash=generate_password_hash(password),
        created_at=datetime.now(timezone.utc)
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.strftime("%Y-%m-%dT%H:%M:%SZ")
        if user.created_at else None
    }), 201

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}

    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "invalid credentials"}), 401

    payload = {
        "sub": str(user.id),
        "role": getattr(user, "role", "user"),
        "exp": datetime.now(timezone.utc) + current_app.config["JWT_ACCESS_TOKEN_EXPIRES"],
    }

    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm="HS256",
    )

    return jsonify({"access_token": token}), 200

@auth_bp.get("/protected-test")
@require_auth
def protected_test():
    user = User.query.get(g.current_user_id)
    if not user or user.role != "admin":
        return jsonify({"error": "admin only"}), 403

    return jsonify({
        "message": "you reached a protected route",
        "user_id": g.current_user_id,
    }), 200

@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({"error": "user not found"}), 404

    return jsonify({
        "id": user.id,
        "email": user.email,
        "role": getattr(user, "role", "user")
    }), 200

@auth_bp.route("/me", methods=["PATCH"])
@jwt_required()
def update_me():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({"error": "user not found"}), 404

    data = request.get_json(silent=True) or {}

    # Only allow email — ignore role, password_hash, id, everything else
    new_email = (data.get("email") or "").strip()

    if new_email:
        if new_email != user.email:
            # Don't let them take someone else's email
            existing = User.query.filter_by(email=new_email).first()
            if existing:
                return jsonify({
                    "code": "email_already_registered",
                    "message": "Email is already in use"
                }), 409
            user.email = new_email
            db.session.commit()

    return jsonify({
        "id": user.id,
        "email": user.email,
        "role": getattr(user, "role", "user")
    }), 200