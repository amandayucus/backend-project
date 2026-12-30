from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, current_app, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db
from .models import User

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

    # --- this part must be indented INSIDE login, after the 401 check ---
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