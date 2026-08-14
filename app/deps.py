#Les dépendances FastAPI pour récupérer db + user courant
from fastapi import Depends, HTTPException, Header
from jwt import ExpiredSignatureError, InvalidTokenError
from sqlalchemy.orm import Session

from database.database import get_session
from models.user import User
from src import auth


def get_db():
    db = get_session()
    try:
        yield db
    finally:
        db.close()


def get_current_user(authorization: str = Header(...), db: Session = Depends(get_db)) -> User:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token manquant ou mal formé")

    token = authorization.split(" ", 1)[1]

    try:
        payload = auth.decode_access_token(token)
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Session expirée, veuillez vous reconnecter")
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token invalide")

    user = db.query(User).filter(User.id == payload.get("sub")).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable")

    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "Administrateur":
        raise HTTPException(status_code=403, detail="Accès réservé aux administrateurs.")
    return user