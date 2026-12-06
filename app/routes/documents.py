import os, tempfile, base64
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from app.deps import get_db, require_admin
from src.doc_loader import liste_docs, load_document, ajouter_document
from src import document_service
router = APIRouter(prefix="/documents", tags=["documents"])

@router.get("")
def list_documents(
    db=Depends(get_db),
    user=Depends(require_admin)
):
    docs = liste_docs(db)
    return [
        {
            "id": d.id,
            "nom_fichier": d.nom_fichier,
            "date_ajout": d.date_ajout
        }
        for d in docs
    ]
@router.get("/{doc_id}/preview")
def preview_document(doc_id: str, db=Depends(get_db)):
    docs = liste_docs(db)
    doc = next((d for d in docs if d.id == doc_id), None)
    if not doc or not os.path.exists(doc.chemin_fichier):
        raise HTTPException(404, "Fichier introuvable.")

    ext = os.path.splitext(doc.chemin_fichier)[1].lower()
    if ext == ".pdf":
        return FileResponse(doc.chemin_fichier, media_type="application/pdf")
    return {"contenu": load_document(doc.chemin_fichier)}

@router.post("")
def upload_document(file: UploadFile = File(...), db=Depends(get_db), user=Depends(require_admin)):
    suffixe = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffixe) as tmp:
        tmp.write(file.file.read())
        chemin_temporaire = tmp.name
    try:
        document = ajouter_document(db, chemin_temporaire, file.filename)
        return {"id": document.id, "nom_fichier": document.nom_fichier}
    finally:
        os.remove(chemin_temporaire)

@router.delete("/{document_id}")
def delete_document(document_id: str,db=Depends(get_db),):
        resultat = document_service.delete_document(db, document_id)
        return {"message": f"Document '{resultat['nom_fichier']}' supprimé avec succès",**resultat,}