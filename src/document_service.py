import os
import logging

from sqlalchemy.orm import Session

from src import db_service
from src.update_index import delete_from_faiss

logger = logging.getLogger(__name__)


class DocumentNotFoundError(Exception):
    pass


def delete_document(db: Session, document_id: str) -> dict:
    #Supprime un document partout où il existe : FAISS, PostgreSQL, disque
    doc = db_service.get_documents(db, document_id)
    if doc is None:
        raise DocumentNotFoundError(f"Document {document_id} introuvable")

    vector_ids = list(doc.vector_ids or [])
    chemin_fichier = doc.chemin_fichier
    nom_fichier = doc.nom_fichier

    nb_vecteurs_supprimes = 0
    try:
        nb_vecteurs_supprimes = delete_from_faiss(vector_ids)
    except Exception as exc:
        logger.error(f"Échec suppression FAISS pour le document {document_id}: {exc}")
        raise
    fichier_supprime = False
    if chemin_fichier and os.path.exists(chemin_fichier):
        try:
            os.remove(chemin_fichier)
            fichier_supprime = True
        except OSError as exc:
            logger.warning(f"Impossible de supprimer le fichier {chemin_fichier}: {exc}")
    db_service.delete_documents_record(db, document_id)

    return {
        "document_id": document_id,
        "nom_fichier": nom_fichier,
        "vecteurs_supprimes": nb_vecteurs_supprimes,
        "fichier_supprime": fichier_supprime,
    }