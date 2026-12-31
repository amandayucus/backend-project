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
    bookings = Booking.query.filter_by(user_id=g.current_user_id).all()

    return jsonify([
        {
            "id": b.id,
            "user_id": b.user_id,
            "event_id": b.event_id,
            "created_at": b.created_at.isoformat() if b.created_at else None,
        }
        for b in bookings
    ]), 200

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