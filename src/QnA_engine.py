# Logique RAG (LangChain)
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA
from langchain_groq import ChatGroq
# from langchain_openai import AzureChatOpenAI # a remplacer si cle fourni
from src.config import VECTOR_STORE_DIR, EMBEDDING_MODEL

from dotenv import load_dotenv
import os
load_dotenv()

def get_answer(query):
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
    return response["result"], response["source_documents"]


if __name__ == "__main__":
    get_answer()
