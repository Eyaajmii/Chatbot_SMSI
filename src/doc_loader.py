import os
import shutil
import PyPDF2
from docx import Document
from sqlalchemy.orm import Session

from src.config import CORPUS_DIR
from src import db_service
from src.update_index import update_faiss
from src.pdf_converter import convertir_texte_en_pdf
from src import document_service
#from src.anonymizer import anonymize_text
def load_document(file_path):
    extension = os.path.splitext(file_path)[1].lower()
    if extension == ".pdf":
        return load_pdf(file_path)
    elif extension == ".docx":
        return load_docx(file_path)
    elif extension == ".txt":
        return load_txt(file_path)
    else:
        raise Exception(
            "Format non supporté"
        )

def load_pdf(path):

    reader = PyPDF2.PdfReader(path)

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text
def load_docx(path):

    doc = Document(path)

    text = ""

    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"


    return text

def load_txt(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        return file.read()
    
def split_text(text):
    chunk_size = 1000
    overlap = 100

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunks.append(
            text[start:end]
        )

        start += chunk_size - overlap


    return chunks

#Ajouter docs dans la base
def ajouter_document(db: Session, uploaded_file_path: str, nom_fichier: str) -> Document:
    os.makedirs(CORPUS_DIR, exist_ok=True)
 
    extension = os.path.splitext(nom_fichier)[1].lower()
 
    texte_add= load_document(uploaded_file_path)
    
    # Anonymisation avant l'indexation
    #resultat_anonymisation = anonymize_text(texte_add)
    #texte_anonymise = resultat_anonymisation["anonymized_text"]
 
    if extension in (".docx", ".txt"):
        nom_final = os.path.splitext(nom_fichier)[0] + ".pdf"
        destination = os.path.join(CORPUS_DIR, nom_final)
        convertir_texte_en_pdf(texte_add, destination)
    elif extension == ".pdf":
        nom_final = nom_fichier
        destination = os.path.join(CORPUS_DIR, nom_final)
        shutil.copy(uploaded_file_path, destination)
    else:
        raise Exception("Format non supporté (formats acceptés : .pdf, .docx, .txt)")
 
    #chunks = split_text(texte_anonymise)
    #vector_ids = update_faiss(chunks, source=nom_final)
 
    return db_service.add_document(
        db,
        nom_fichier=nom_final,
        chemin_fichier=destination,
        #vector_ids=vector_ids,
    )
 
 
def liste_docs(db: Session, statut: str = None):
    if os.path.isdir(CORPUS_DIR):
        noms_en_base = {d.nom_fichier for d in db_service.get_documents(db)}
        for nom_fichier in os.listdir(CORPUS_DIR):
            chemin = os.path.join(CORPUS_DIR, nom_fichier)
            if os.path.isfile(chemin) and nom_fichier not in noms_en_base:
                db_service.add_document(db, nom_fichier=nom_fichier, chemin_fichier=chemin)
 
    return db_service.get_documents(db)
 
def supprimer_document(db: Session, document_id: str) -> dict:
    return document_service.delete_document(db, document_id)