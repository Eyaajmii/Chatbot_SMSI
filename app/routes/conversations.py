from fastapi import APIRouter, Depends
from app.deps import get_db, get_current_user
from src import db_service

router = APIRouter(prefix="/conversations", tags=["conversations"])

@router.get("")
def list_conversations(db=Depends(get_db), user=Depends(get_current_user)):
    convs = db_service.get_user_conversation(db, user.id)
    return [{"id": c.id, "titre": c.titre, "date_creation": c.date_creation} for c in convs]

@router.post("")
def create_conversation(db=Depends(get_db), user=Depends(get_current_user)):
    conv = db_service.create_conversation(db, user_id=user.id, titre="Nouvelle Conversation")
    return {"id": conv.id, "titre": conv.titre}
@router.delete("/{conversation_id}/if-empty")
def delete_if_empty(conversation_id: str, db=Depends(get_db), user=Depends(get_current_user)):
    print(f"[DELETE if-empty] user={user.id} conversation_id={conversation_id}")
    supprime = db_service.supprimer_si_vide(db, conversation_id)
    print(f"[DELETE if-empty] résultat supprime={supprime}")
    return {"ok": True, "supprime": supprime}