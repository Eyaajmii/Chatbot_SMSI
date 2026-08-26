from fastapi import APIRouter, Depends
from pydantic import BaseModel
from database.database import get_session
from models.user import User
from src import auth
from app.deps import get_current_user, get_db

router = APIRouter(prefix="/auth", tags=["auth"])

class LoginRequest(BaseModel):
    nom_utilisateur: str
    service: str | None = None
    est_admin: bool = False

@router.post("/login")
def login(payload: LoginRequest, db=Depends(get_db)):
    role = "Administrateur" if payload.est_admin else "Utilisateur"
    session_info = auth.login(db, payload.nom_utilisateur.strip(), service=payload.service, role=role)
    return session_info  # { token, user_id, nom_utilisateur, role }

@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {
        "user_id": user.id,
        "nom_utilisateur": user.nom_utilisateur,
        "role": user.role,
    }
@router.post("/logout")
def logout(user: User = Depends(get_current_user), db=Depends(get_db)):
    #révoquer ou supprimer le token en base de données si nécessaire
    # auth.revoke_token(db, user.id) 
    return {"message": "Déconnexion réussie"}
  