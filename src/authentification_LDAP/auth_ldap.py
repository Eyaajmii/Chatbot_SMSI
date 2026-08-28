"""
import os
import datetime

import jwt
from dotenv import load_dotenv
from sqlalchemy.orm import Session

from models.user import User
from src import ldap_service
from src.ldap_service import LdapAuthError, LdapUser

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-moi-en-production")
ALGORITHM = "HS256"
TOKEN_EXPIRATION_HOURS = 8


def sync_user_from_ldap(db: Session, ldap_user: LdapUser) -> User:
    #Crée l'utilisateur s'il n'existe pas encore en base, ou met à jour
    #ses infos (dont le rôle) s'il existe déjà.

    #Le rôle est resynchronisé à CHAQUE connexion : si un admin retire
    #quelqu'un du groupe LDAP correspondant, le changement est reflété
    #automatiquement dès son prochain login, sans intervention manuelle
    #coté base de données.
    user = db.query(User).filter(User.nom_utilisateur == ldap_user.username).first()

    if user is None:
        user = User(
            nom_utilisateur=ldap_user.username,
            service=ldap_user.service,
            role=ldap_user.role,
        )
        db.add(user)
    else:
        user.service = ldap_user.service
        user.role = ldap_user.role  #re-sync le role à chaque login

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


def login(db: Session, nom_utilisateur: str, mot_de_passe: str) -> dict:
    ldap_user = ldap_service.authenticate(nom_utilisateur.strip(), mot_de_passe)

    user = sync_user_from_ldap(db, ldap_user)
    token = create_access_token(user)

    return {
        "token": token,
        "user_id": user.id,
        "nom_utilisateur": user.nom_utilisateur,
        "role": user.role,
    }


def is_admin(decoded_token: dict) -> bool:  # Protéger des routes
    return decoded_token.get("role") == "Administrateur"
"""