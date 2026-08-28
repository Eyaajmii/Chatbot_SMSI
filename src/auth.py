#Authentification sans mot de passe 
import os
import datetime

import jwt
from dotenv import load_dotenv
from sqlalchemy.orm import Session

from models.user import User

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-moi-en-production")
ALGORITHM = "HS256"
TOKEN_EXPIRATION_HOURS = 8


def get_or_create_user(db: Session, nom_utilisateur: str, service: str = None, role: str = "Utilisateur") -> User:
    user = db.query(User).filter(User.nom_utilisateur == nom_utilisateur).first()
    if user is None:
        user = User(nom_utilisateur=nom_utilisateur, service=service, role=role)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def create_access_token(user: User) -> str:
    now = datetime.datetime.utcnow()
    payload = {
        "sub": user.id,
        "nom_utilisateur": user.nom_utilisateur,
        "role": user.role,
        "iat": now,
        "exp": now + datetime.timedelta(hours=TOKEN_EXPIRATION_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])


def login(db: Session, nom_utilisateur: str, service: str = None, role: str = "Utilisateur") -> dict:
    user = get_or_create_user(db, nom_utilisateur, service, role)
    token = create_access_token(user)
    return {
        "token": token,
        "user_id": user.id,
        "nom_utilisateur": user.nom_utilisateur,
        "role": user.role,
    }


def is_admin(decoded_token: dict) -> bool:  # Proteger des routes
    return decoded_token.get("role") == "Administrateur"
