import jwt
from flask import current_app, g, jsonify, request
from functools import wraps


def require_auth(view_fn):
    @wraps(view_fn)
    def wrapper(*args, **kwargs):
        # Case 1: No Authorization header at all
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return jsonify({"error": "missing Authorization header"}), 401

        # Case 2: Not in the form Bearer <token>
        parts = auth_header.split()
        if len(parts) != 2 or parts[0] != "Bearer":
            return jsonify({"error": "invalid Authorization header format"}), 401

        token = parts[1]

        # Case 3: Invalid or expired token
        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"],
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "invalid token"}), 401

        # Success: stash user id for the view to use
        g.current_user_id = int(payload["sub"])

        return view_fn(*args, **kwargs)

    return wrapper