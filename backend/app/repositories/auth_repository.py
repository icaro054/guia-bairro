from app.extensions import db
from app.models.establishment import Establishment
from app.models.user import User


def get_user_by_email(email):
    return User.query.filter_by(email=email.lower()).first()


def create_user_with_establishment(data, establishment_data=None):
    user = User(
        name=data["name"].strip(),
        email=data["email"].strip().lower(),
        role=data["role"],
    )
    user.set_password(data["password"])

    db.session.add(user)
    db.session.flush()

    establishment = None
    if data["role"] == "MERCHANT":
        establishment = Establishment(
            owner_id=user.id,
            name=establishment_data["name"].strip(),
            category=establishment_data["category"].strip(),
            description=establishment_data.get("description"),
            address=establishment_data["address"].strip(),
            phone=establishment_data["phone"].strip(),
            opening_hours=establishment_data["opening_hours"].strip(),
        )
        db.session.add(establishment)

    db.session.commit()
    return user
