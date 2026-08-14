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
    conversation_id: int
    query: str

@router.post("")
def chat(payload: ChatRequest, db=Depends(get_db), user=Depends(get_current_user)):
    conv = db_service.get_conversation(db, payload.conversation_id)
    if conv and conv.titre == "Nouvelle Conversation":
        db_service.update_conversation_titre(db, payload.conversation_id, generer_titre(payload.query))

    answer, sources = get_answer(payload.query, db=db, conversation_id=payload.conversation_id, user_id=user.id)

    source_names = [os.path.basename(doc.metadata.get("source", "Inconnu")) for doc in sources]
    counts = Counter(source_names)

    log_interaction(payload.query, answer, str(source_names))

    return {
        "answer": answer,
        "sources": [{"nom": nom, "occurrences": n} for nom, n in counts.items()],
    }

@router.get("/{conversation_id}/messages")
def get_messages(conversation_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    historique = db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.id).all()
    return [{"role": m.role, "contenu": m.contenu, "source": getattr(m, "source", None)} for m in historique]