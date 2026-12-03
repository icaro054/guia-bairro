from flask_jwt_extended import create_access_token

from app.extensions import db
from app.repositories.auth_repository import create_user_with_establishment, get_user_by_email


class ValidationError(ValueError):
    pass


class DuplicateEmailError(ValueError):
    pass


class InvalidCredentialsError(ValueError):
    pass


def register_user(data):
    required = ("name", "email", "password", "role")
    if not isinstance(data, dict) or any(not data.get(field) for field in required):
        raise ValidationError("name, email, password e role são obrigatórios.")

    role = str(data["role"]).upper()
    if role not in ("USER", "MERCHANT"):
        raise ValidationError("role deve ser USER ou MERCHANT.")
    if len(str(data["password"])) < 6:
        raise ValidationError("A senha deve ter pelo menos 6 caracteres.")

    email = str(data["email"]).strip().lower()
    if get_user_by_email(email):
        raise DuplicateEmailError("Este e-mail já está cadastrado.")

    establishment_data = data.get("establishment")
    if establishment_data is None:
        establishment_data = {
            "name": data.get("establishment_name"),
            "category": data.get("category"),
            "address": data.get("address"),
            "phone": data.get("phone"),
            "opening_hours": data.get("opening_hours"),
            "description": data.get("description"),
        }

    if role == "MERCHANT":
        required_store = ("name", "category", "address", "phone", "opening_hours")
        if not isinstance(establishment_data, dict) or any(not establishment_data.get(field) for field in required_store):
            raise ValidationError("Dados básicos da loja são obrigatórios.")

    clean_data = {
        "name": str(data["name"]),
        "email": email,
        "password": str(data["password"]),
        "role": role,
    }

    try:
        user = create_user_with_establishment(clean_data, establishment_data)
    except Exception:
        db.session.rollback()
        raise

    return user


def login_user(email, password):
    if not email or not password:
        raise InvalidCredentialsError("E-mail e senha são obrigatórios.")

    user = get_user_by_email(str(email).strip())
    if not user or not user.check_password(str(password)):
        raise InvalidCredentialsError("E-mail ou senha inválidos.")

    token = create_access_token(identity=user.id, additional_claims={"role": user.role})
    return token, user
