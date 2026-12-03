from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models.user import User
from app.services.auth_service import (
    DuplicateEmailError,
    InvalidCredentialsError,
    ValidationError,
    login_user,
    register_user,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    try:
        user = register_user(data)
        return jsonify({"message": "Cadastro realizado com sucesso.", "user": user.to_dict(True)}), 201
    except DuplicateEmailError as exc:
        return jsonify({"message": str(exc)}), 409
    except ValidationError as exc:
        return jsonify({"message": str(exc)}), 400
    except Exception:
        return jsonify({"message": "Não foi possível concluir o cadastro."}), 400


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    try:
        token, user = login_user(data.get("email"), data.get("password"))
        return jsonify({
            "access_token": token,
            "user": user.to_dict(True),
        }), 200
    except InvalidCredentialsError as exc:
        return jsonify({"message": str(exc)}), 401


@auth_bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, get_jwt_identity())
    if not user:
        return jsonify({"message": "Usuário não encontrado."}), 404
    return jsonify({"user": user.to_dict(True)}), 200
