# Logique RAG (LangChain)
import re
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate

# from langchain_openai import AzureChatOpenAI # a remplacer si cle fourni
from src import db_service
from src.config import VECTOR_STORE_DIR, EMBEDDING_MODEL

from dotenv import load_dotenv
import os

load_dotenv()
MESSAGE_HORS_SUJET = (
    "Je ne trouve pas d'information sur ce sujet dans les documents du corpus SMSI. "
    "Cette question sort du périmètre des documents de référence disponibles."
)
MESSAGE_GREETING = (
    "Bonjour, Je suis l'assistant documentaire SMSI. "
    "Je peux vous aider à trouver des informations dans les documents "
    "relatifs à la sécurité des systèmes d'information."
)
SEUIL_SCORE = 0.55  # POUR eviter de repondre hors corpus

PROMPT_TEMPLATE = """Tu es un assistant documentaire interne spécialisé UNIQUEMENT dans les documents de sécurité de l'information de l'entreprise (SMSI, ISO 27001, EBIOS RM, politiques et notes de service internes).

RÈGLES STRICTES À RESPECTER ABSOLUMENT :
1. Réponds UNIQUEMENT à partir des extraits de documents fournis dans le contexte ci-dessous.
2. Si le contexte ne permet pas de répondre à la question, réponds EXACTEMENT :
   "{message_hors_sujet}"
3. N'utilise JAMAIS tes connaissances générales, même si tu es certain de la réponse.
4. Ne réponds à aucune question qui ne concerne pas la sécurité de l'information de l'entreprise, même si elle semble anodine (culture générale, actualité, calculs, etc.).
Contexte (extraits des documents internes) :
{{context}}
Question : {{question}}
Réponse :""".format(
    message_hors_sujet=MESSAGE_HORS_SUJET
)

PROMPT = PromptTemplate(
    template=PROMPT_TEMPLATE, input_variables=["context", "question"]
)


def is_greeting(query: str) -> bool:
    query_normalized = query.lower().strip()
    greetings_pattern = (
        r"^(bonjour|bonsoir|salut|hello|hi|hey|" r"coucou|slt|bjr)[\s!,.?]*$"
    )
    return bool(re.match(greetings_pattern, query_normalized))

def get_answer(query, db=None, conversation_id=None, user_id=None):
    #greeting
    if is_greeting(query):
        res = MESSAGE_GREETING
        source_docs = []

        est_sourcee = False
        sans_reponse_fiable = False
        theme_deduit = "Salutation"
        if db is not None:
            if conversation_id is not None:
                db_service.add_message(
                    db,
                    conversation_id,
                    role="user",
                    contenu=query
                )

                db_service.add_message(
                    db,
                    conversation_id,
                    role="chatbot",
                    contenu=res,
                    source=""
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
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    # Chargement de la base vectorielle
    vectorstore = FAISS.load_local(
        VECTOR_STORE_DIR, embeddings, allow_dangerous_deserialization=True
    )
    # Recherche avec score AVANT de lancer le LLM pour filtrer le bruit
    resultats_scores = vectorstore.similarity_search_with_score(query, k=5)
    for doc, score in resultats_scores:
        print(f"[DEBUG] distance={score:.4f} source={doc.metadata.get('source')}")
    SEUIL_DISTANCE = 1.0  # à ajuster après avoir vu les vraies valeurs de distance
    resultats_pertinents = [
        doc for doc, score in resultats_scores if score <= SEUIL_DISTANCE
    ]

    if not resultats_pertinents:
        res = MESSAGE_HORS_SUJET
        source_docs = []
        sources = []
        est_sourcee = False
        sans_reponse_fiable = True
        theme_deduit = None

        if db is not None:
            if conversation_id is not None:
                db_service.add_message(db, conversation_id, role="user", contenu=query)
                db_service.add_message(
                    db, conversation_id, role="chatbot", contenu=res, source=""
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

    # Configuration LLM
    llm = ChatGroq(
        # model="llama-3.3-70b-versatile",
        model="openai/gpt-oss-120b",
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
        chain_type_kwargs={"prompt": PROMPT},
    )

    response = qa_chain.invoke({"query": query})
    # return response["result"], response["source_documents"]
    res = response["result"]
    source_docs = response["source_documents"]
    sources = sorted({doc.metadata.get("source", "inconnu") for doc in source_docs})

    if MESSAGE_HORS_SUJET.strip() in res.strip() or "je ne sais pas" in res.lower():
        source_docs = []
        sources = []
    else:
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
