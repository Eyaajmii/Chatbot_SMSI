import streamlit as st
import os

from src.config import CORPUS_DIR
from src.doc_loader import (
    load_pdf,
    load_document,
    load_txt,
    split_text
)

from src.update_index import update_faiss


st.title("Documents SMSI")


file = st.file_uploader(
    "Ajouter un document",
    type=["pdf", "docx", "txt"]
)


if file:

    if st.button("Importer"):

        path = os.path.join(
            CORPUS_DIR,
            file.name
        )


        # Sauvegarde dans corpus/
        with open(path, "wb") as f:
            f.write(file.getbuffer())


        # Choisir le loader selon le type
        extension = file.name.split(".")[-1].lower()


        if extension == "pdf":
            text = load_pdf(path)

        elif extension == "docx":
            text = load_document(path)

        elif extension == "txt":
            text = load_txt(path)


        # Découpage du texte
        chunks = split_text(text)


        # Ajout dans FAISS
        update_faiss(
            chunks,
            source=file.name
        )


        st.success(
            f"{file.name} ajouté et index FAISS mis à jour"
        )