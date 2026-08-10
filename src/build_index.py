# gestion de la base FAISS
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from config import CORPUS_DIR, VECTOR_STORE_DIR, EMBEDDING_MODEL
import os


def load_documents():

    documents = []

    for file in os.listdir(CORPUS_DIR):

        path = os.path.join(CORPUS_DIR, file)

        if file.endswith(".pdf"):
            loader = PyPDFLoader(path)

        elif file.endswith(".docx"):
            loader = Docx2txtLoader(path)

        elif file.endswith(".txt"):
            loader = TextLoader(path, encoding="utf-8")

        else:
            continue

        documents.extend(loader.load())

    return documents


def build_vector_store():
    docs = load_documents()
    print(f"{len(docs)} pages chargées")
    # Decouper en segments
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    doc = text_splitter.split_documents(docs)
    # Creer les embeddings et la base FAISS
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    vector_store = FAISS.from_documents(doc, embeddings)
    # 4. Sauvegarder localement
    vector_store.save_local(VECTOR_STORE_DIR)
    print("Indexation terminée et sauvegardée dans data/vector_store/")

if __name__ == "__main__":
    build_vector_store()
