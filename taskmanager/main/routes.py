import math
from flask import request, jsonify, g
from . import main
from ..extensions import db
from ..models import Booking, Event
from ..auth_utils import require_auth

@main.route("/bookings", methods=["POST"])
@require_auth
def create_booking():
    data = request.get_json() or {}
    event_id = data.get("event_id")

    if not event_id:
        return jsonify({"error": "event_id is required"}), 400

    event = Event.query.get(event_id)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    booking = Booking(
        user_id=g.current_user_id,  # owner from token, never from client
        event_id=event_id,
    )
    db.session.add(booking)
    db.session.commit()

    return jsonify({
        "id": booking.id,
        "user_id": booking.user_id,
        "event_id": booking.event_id,
        "created_at": booking.created_at.isoformat(),
    }), 201

    

@main.route("/bookings", methods=["GET"])
@require_auth
def list_bookings():
    # --- Parse + validate query params ---
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 10))
    except (TypeError, ValueError):
        return jsonify({"error": "page and per_page must be integers"}), 400

    if page < 1:
        return jsonify({"error": "page must be >= 1"}), 400

    if per_page < 1:
        return jsonify({"error": "per_page must be >= 1"}), 400

    # Enforce max: clamp, don't error
    per_page = min(per_page, 50)

    # --- Scope FIRST, then paginate ---
    query = (
        Booking.query
        .filter_by(user_id=g.current_user_id)
        .order_by(Booking.id)
    )

    total = query.count()
    pages = math.ceil(total / per_page) if total > 0 else 0

    bookings = (
        query
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return jsonify({
        "items": [
            {
                "id": b.id,
                "user_id": b.user_id,
                "event_id": b.event_id,
                "created_at": b.created_at.isoformat() if b.created_at else None,
            }
            for b in bookings
        ],
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }), 200

@main.route("/bookings/<int:booking_id>", methods=["GET"])
@require_auth
def get_booking(booking_id):
    booking = Booking.query.get(booking_id)

    if not booking or booking.user_id != g.current_user_id:
        return jsonify({"error": "Booking not found"}), 404

    return jsonify({
        "id": booking.id,
        "user_id": booking.user_id,
        "event_id": booking.event_id,
        "created_at": booking.created_at.isoformat() if booking.created_at else None,
    }), 200

@main.route("/bookings/<int:booking_id>", methods=["DELETE"])
@require_auth
def delete_booking(booking_id):
    booking = Booking.query.get(booking_id)

    if not booking or booking.user_id != g.current_user_id:
        return jsonify({"error": "Booking not found"}), 404

    db.session.delete(booking)
    db.session.commit()

    return "", 204

@main.route("/bookings/<int:booking_id>", methods=["PATCH"])
@require_auth
def update_booking(booking_id):
    booking = Booking.query.get(booking_id)

    if not booking or booking.user_id != g.current_user_id:
        return jsonify({"error": "Booking not found"}), 404

    data = request.get_json() or {}
    event_id = data.get("event_id")

    if not event_id or not isinstance(event_id, int):
        return jsonify({"error": "event_id is required and must be an integer"}), 400

    event = Event.query.get(event_id)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    booking.event_id = event_id
    db.session.commit()

    return jsonify({
        "id": booking.id,
        "user_id": booking.user_id,
        "event_id": booking.event_id,
        "created_at": booking.created_at.isoformat() if booking.created_at else None,
    }), 200

