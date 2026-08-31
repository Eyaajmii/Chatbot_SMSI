from sqlalchemy import *
from sqlalchemy.orm import *
from models import *


def create_conversation(db:Session,user_id:str,titre:str="Nouvelle Conversation")->Conversation:
    conv=Conversation(user_id=user_id,titre=titre)
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv
def supprimer_si_vide(db: Session,user_id: str) -> int:
    conversations_vides = (
        db.query(Conversation)
        .outerjoin(
            Message,
            Message.conversation_id == Conversation.id
        )
        .filter(
            Conversation.user_id == user_id,
            Message.id.is_(None)
        )
        .all()
    )
    nombre_supprime = len(conversations_vides)

    for conversation in conversations_vides:
        db.delete(conversation)

    db.commit()
    return nombre_supprime
def get_conversation(db: Session, conversation_id: str) -> Conversation:
    return db.query(Conversation).filter(Conversation.id == conversation_id).first()
def update_conversation_titre(db: Session, conversation_id: str, titre: str) -> Conversation:
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if conv:
        conv.titre = titre
        db.commit()
        db.refresh(conv)
    return conv
def add_message(db:Session,conversation_id:str,role:str,contenu:str,source:str=None)->Message:
    msg=Message(conversation_id=conversation_id,role=role,contenu=contenu,source=source)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg

#GET HISTORIQUE
def get_user_conversation(db:Session,user_id:str):
    return(
        db.query(Conversation).filter(Conversation.user_id==user_id).order_by(Conversation.date_creation.desc()).all()
    )

def add_document(db:Session,nom_fichier:str,chemin_fichier:str=None,vector_ids: list = None,)->Document:
    doc=Document(nom_fichier=nom_fichier,chemin_fichier=chemin_fichier,vector_ids=vector_ids)
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc

def get_documents(db: Session):
    return (db.query(Document).order_by(Document.date_ajout.desc()).all())
def delete_documents_record(db:Session,document_id:str)->Document |None:
    doc = db.query(Document).filter(Document.id == document_id).first()
    if doc is None:
        return None

    doc_info = Document(
        id=doc.id,
        nom_fichier=doc.nom_fichier,
        chemin_fichier=doc.chemin_fichier,
        vector_ids=doc.vector_ids,
    )
 
    db.delete(doc)
    db.commit()
    return doc_info
def get_document(db: Session, document_id: str) -> Document | None:
    return db.query(Document).filter(Document.id == document_id).first()
def log_evenement(db:Session,question:str,reponse:str,theme_associe:str,est_reponse_sourcee: bool = False,sans_reponse_fiable: bool = False,user_id: str = None)->LogEvenement:
    lg=LogEvenement(question=question,reponse=reponse,theme_associe=theme_associe,est_reponse_sourcee = est_reponse_sourcee,sans_reponse_fiable = sans_reponse_fiable,user_id= user_id)
    db.add(lg)
    db.commit()
    db.refresh(lg)
    return lg

#DASHBOARD
def get_dashboard_stats(db: Session) -> dict:
    total_questions = db.query(func.count(LogEvenement.id)).scalar() or 0
 
    nb_sourcees = (
        db.query(func.count(LogEvenement.id))
        .filter(LogEvenement.est_reponse_sourcee.is_(True))
        .scalar()
        or 0
    )
 
    nb_sans_reponse = (
        db.query(func.count(LogEvenement.id))
        .filter(LogEvenement.sans_reponse_fiable.is_(True))
        .scalar()
        or 0
    )
 
    themes = (
        db.query(LogEvenement.theme_associe, func.count(LogEvenement.id).label("nb"))
        .filter(LogEvenement.theme_associe.isnot(None))
        .group_by(LogEvenement.theme_associe)
        .order_by(func.count(LogEvenement.id).desc())
        .limit(5)
        .all()
    )
    nb_docs = (db.query(func.count(Document.id)).scalar() or 0)
 
    return {
        "nombre_questions": total_questions,
        "taux_reponses_sourcees": (
            round(nb_sourcees / total_questions * 100, 1) if total_questions else 0
        ),
        "questions_sans_reponse_fiable": nb_sans_reponse,
        "themes_populaires": [{"theme": t, "nb": n} for t, n in themes],
        "nombre_documents":nb_docs
        
    }
