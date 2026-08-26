from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.deps import get_db, get_current_user
from src.QnA_engine import get_answer
from src.utils import log_interaction, generer_titre
from src import db_service
from models.message import Message
import os
from collections import Counter

router = APIRouter(prefix="/chat", tags=["chat"])

class ChatRequest(BaseModel):
    conversation_id: str
    query: str

@router.post("")
def chat(payload: ChatRequest, db=Depends(get_db), user=Depends(get_current_user)):
    conv = db_service.get_conversation(db, payload.conversation_id)
    if conv and conv.titre == "Nouvelle Conversation":
        db_service.update_conversation_titre(db, payload.conversation_id, generer_titre(payload.query))

    answer, sources = get_answer(payload.query, db=db, conversation_id=payload.conversation_id, user_id=user.id)

    """source_names = [os.path.basename(doc.metadata.get("source", "Inconnu")) for doc in sources]
    counts = Counter(source_names)

    log_interaction(payload.query, answer, str(source_names))"""
    sources_par_fichier = {}
    for doc in sources:
        nom = os.path.basename(doc.metadata.get("source", "Inconnu"))
        extrait = {
            "texte": doc.page_content.strip()[:500],
            "page": doc.metadata.get("page"),
        }
        if nom not in sources_par_fichier:
            sources_par_fichier[nom] = {"nom": nom, "extraits": []}
        sources_par_fichier[nom]["extraits"].append(extrait)

    sources_reponse = list(sources_par_fichier.values())

    log_interaction(payload.query, answer, str([s["nom"] for s in sources_reponse]))

    return {
        "answer": answer,
        #"sources": [{"nom": nom, "occurrences": n} for nom, n in counts.items()],
        "sources":sources_reponse,
    }

@router.get("/{conversation_id}/messages")
def get_messages(conversation_id: str, db=Depends(get_db), user=Depends(get_current_user)):
    historique = db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.date_creation.asc()).all()
    return [{"role": m.role, "contenu": m.contenu, "source": getattr(m, "source", None)} for m in historique]