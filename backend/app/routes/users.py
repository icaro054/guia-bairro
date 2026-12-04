from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models.user import User
from app.services.user_service import get_public_profile, update_profile

users_bp = Blueprint("users", __name__, url_prefix="/api/users")


@users_bp.get("/<user_id>")
@jwt_required()
def public_profile(user_id):
    user = get_public_profile(user_id)
    if not user:
        return jsonify({"message": "Usuário não encontrado."}), 404
    return jsonify({"user": user.to_dict(False)}), 200


@users_bp.put("/me")
@jwt_required()
def edit_profile():
    user = db.session.get(User, get_jwt_identity())
    if not user:
        return jsonify({"message": "Usuário não encontrado."}), 404

    try:
        updated = update_profile(user, request.get_json(silent=True) or {})
        return jsonify({"user": updated.to_dict(True)}), 200
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400
