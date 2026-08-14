# gestion de la base FAISS
import json
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from anonymizer import anonymize_documents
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


def save_anonymized_corpus(docs, output_dir="data/corpus_anonymized"):
    os.makedirs(output_dir, exist_ok=True)
    for i, doc in enumerate(docs):
        source = doc.metadata.get("source", f"doc_{i}")
        filename = os.path.basename(source).replace(".", "_") + f"_{i}.json"
        with open(os.path.join(output_dir, filename), "w", encoding="utf-8") as f:
            json.dump(
                {"metadata": doc.metadata, "content": doc.page_content},
                f,
                ensure_ascii=False,
                indent=2,
            )


def build_vector_store():
    docs = load_documents()
    print(f"{len(docs)} pages chargées")
    # --- Anonymisation AVANT tout traitement (split, embedding) ---
    docs = anonymize_documents(docs)
    print("Anonymisation terminée (PII + mots-clés entreprise masqués)")
    # Copie de contrôle pour audit / vérification manuelle
    save_anonymized_corpus(docs)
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
