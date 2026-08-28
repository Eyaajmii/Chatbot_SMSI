import os

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from src.config import EMBEDDING_MODEL, VECTOR_STORE_DIR


def update_faiss(chunks, source) -> list[str]:
    """Ajoute les chunks au vectorstore FAISS. Retourne les vector_ids créés."""
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

    if os.path.exists(VECTOR_STORE_DIR):
        vectorstore = FAISS.load_local(
            VECTOR_STORE_DIR, embeddings, allow_dangerous_deserialization=True
        )
        metadatas = [{"source": source} for _ in chunks]
        vector_ids = vectorstore.add_texts(texts=chunks, metadatas=metadatas)
    else:
        metadatas = [{"source": source} for _ in chunks]
        vectorstore = FAISS.from_texts(texts=chunks, embedding=embeddings, metadatas=metadatas)
        vector_ids = list(vectorstore.index_to_docstore_id.values())

    vectorstore.save_local(VECTOR_STORE_DIR)
    return vector_ids


def delete_from_faiss(vector_ids: list[str]) -> int:
    """Supprime des vecteurs précis. Retourne le nombre supprimé."""
    if not vector_ids or not os.path.exists(VECTOR_STORE_DIR):
        return 0

    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    vectorstore = FAISS.load_local(
        VECTOR_STORE_DIR, embeddings, allow_dangerous_deserialization=True
    )

    success = vectorstore.delete(vector_ids)
    if success:
        vectorstore.save_local(VECTOR_STORE_DIR)
        return len(vector_ids)
    return 0