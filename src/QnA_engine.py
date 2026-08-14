# Logique RAG (LangChain)
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA
from langchain_groq import ChatGroq

# from langchain_openai import AzureChatOpenAI # a remplacer si cle fourni
from src import db_service
from src.config import VECTOR_STORE_DIR, EMBEDDING_MODEL

from dotenv import load_dotenv
import os

load_dotenv()


def get_answer(query, db=None, conversation_id=None, user_id=None):
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    # Chargement de la base vectorielle
    vectorstore = FAISS.load_local(
        VECTOR_STORE_DIR, embeddings, allow_dangerous_deserialization=True
    )

    # Configuration LLM
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        groq_api_key=os.getenv("GROQ_API_KEY"),
        temperature=0,
    )
    # llm = AzureChatOpenAI(
    #    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    #    api_key=AZURE_OPENAI_API_KEY,
    #    azure_deployment=AZURE_OPENAI_DEPLOYMENT,
    #    api_version=AZURE_OPENAI_API_VERSION,
    #    temperature=0,
    # )
    # Chaîne RAG
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
        return_source_documents=True,
    )

    response = qa_chain.invoke({"query": query})
    # return response["result"], response["source_documents"]
    res = response["result"]
    source_docs = response["source_documents"]
    sources = sorted({doc.metadata.get("source", "inconnu") for doc in source_docs})
    est_sourcee = len(sources) > 0
    sans_reponse_fiable = not est_sourcee or "je ne sais pas" in res.lower()
    theme_deduit = os.path.basename(sources[0]) if sources else None
    if db is not None:
        if conversation_id is not None:
            db_service.add_message(db, conversation_id, role="user", contenu=query)
            db_service.add_message(
                db,
                conversation_id,
                role="chatbot",
                contenu=res,
                source=", ".join(sources),
            )
        db_service.log_evenement(
            db,
            question=query,
            reponse=res,
            theme_associe=theme_deduit,
            est_reponse_sourcee=est_sourcee,
            sans_reponse_fiable=sans_reponse_fiable,
            user_id=user_id,
        )

    return res, source_docs


if __name__ == "__main__":
    reponse, sources = get_answer(
        "Quelle est la politique de classification de l'information ?"
    )
    print(reponse)
