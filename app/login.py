from fastapi import APIRouter, Depends
from pydantic import BaseModel
from requests import Session
from database.database import get_session
from src import db_service
from models.user import User
from src import auth
#from src.authentification_LDAP.ldap_service import LdapAuthError #Si le travail est changé en LDAP
from app.deps import get_current_user, get_db

router = APIRouter(prefix="/auth", tags=["auth"])

class LoginRequest(BaseModel):
    nom_utilisateur: str
    service: str | None = None #A supprime pour LDAP
    est_admin: bool = False #A supprime pour LDAP
    #mot_de_passe: str 

@router.post("/login")
def login(payload: LoginRequest, db=Depends(get_db)):
    role = "Administrateur" if payload.est_admin else "Utilisateur"
    session_info = auth.login(db, payload.nom_utilisateur.strip(), service=payload.service, role=role)
    return session_info  # { token, user_id, nom_utilisateur, role }
"""
#LDAP
@router.post("/login")
def login(payload: LoginRequest, db=Depends(get_db)):
    try:
        session_info = auth.login(
            db,
            nom_utilisateur=payload.nom_utilisateur,
            mot_de_passe=payload.mot_de_passe,
        )
    except LdapAuthError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
 
    return session_info  # { token, user_id, nom_utilisateur, role }
"""
@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {
        "user_id": user.id,
        "nom_utilisateur": user.nom_utilisateur,
        "role": user.role,
    }
@router.post("/logout")
def logout(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    nombre_supprime = db_service.supprimer_si_vide(
        db=db,
        user_id=user.id
    )

    print(
        f"[LOGOUT] {nombre_supprime} conversation(s) vide(s) "
        f"supprimée(s) pour l'utilisateur {user.id}"
    )

    # Ici tu continues ta logique actuelle de logout
    return {
        "message": "Déconnexion réussie",
        "conversations_vides_supprimees": nombre_supprime
    }