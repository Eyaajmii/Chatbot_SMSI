import os

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from src.config import EMBEDDING_MODEL, VECTOR_STORE_DIR


def update_faiss(chunks, source):

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )

    # Vérifier si FAISS existe déjà
    if os.path.exists(VECTOR_STORE_DIR):

        vectorstore = FAISS.load_local(
            VECTOR_STORE_DIR,
            embeddings,
            allow_dangerous_deserialization=True
        )


        vectorstore.add_texts(
            texts=chunks,
            metadatas=[
                {
                    "source": source,
                }
                for _ in chunks
            ]
        )


    else:

        vectorstore = FAISS.from_texts(
            texts=chunks,
            embedding=embeddings,
            metadatas=[
                {
                    "source": source
                }
                for _ in chunks
            ]
        )


    vectorstore.save_local(
        VECTOR_STORE_DIR
    )