# gestion de la base FAISS
import json
import time
import os

from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

#from anonymizer import anonymize_documents
from config import CORPUS_DIR, VECTOR_STORE_DIR, EMBEDDING_MODEL


def load_documents():
    if not os.path.isdir(CORPUS_DIR):
        raise FileNotFoundError(f"CORPUS_DIR introuvable : {CORPUS_DIR}")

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
    t0 = time.time()
    documents = load_documents()
    print(f"{len(documents)} pages chargées ({time.time() - t0:.1f}s)")

    t1 = time.time()
    #documents = anonymize_documents(documents)
    print(f"Anonymisation terminée ({time.time() - t1:.1f}s)") 

    #save_anonymized_corpus(documents)

    t2 = time.time()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = text_splitter.split_documents(documents)
    print(f"Split terminé, {len(chunks)} chunks ({time.time() - t2:.1f}s)")

    t3 = time.time()
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    print(f"Modèle d'embedding chargé ({time.time() - t3:.1f}s)")

    t4 = time.time()
    vector_store = FAISS.from_documents(chunks, embeddings)
    print(f"Indexation FAISS terminée ({time.time() - t4:.1f}s)")

    vector_store.save_local(VECTOR_STORE_DIR)
    print(f"Terminé, sauvegardé dans {VECTOR_STORE_DIR} (total {time.time() - t0:.1f}s)")


if __name__ == "__main__":
    build_vector_store()