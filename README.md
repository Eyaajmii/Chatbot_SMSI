# Projet Chatbot Intelligent SMSI

## 1. Présentation du Projet

Ce projet consiste à développer un **Proof of Concept (POC)** d’un chatbot intelligent capable d’interroger la base documentaire du **Système de Management de la Sécurité de l'Information (SMSI)** [3].

L'objectif est de faciliter l'accès aux politiques, procédures et règles de sécurité (ISO/IEC 27001) via une interaction en langage naturel, tout en garantissant des **réponses sourcées et vérifiables** [6, 7].

## 2. Architecture Technique (RAG)

Le chatbot utilise une architecture **RAG (Retrieval-Augmented Generation)** pour réduire les hallucinations et se fonder uniquement sur le corpus autorisé [7, 8] :

- **Ingestion :** Extraction (pypdf, python-docx) et nettoyage des documents anonymisés [2].
- **Indexation :** Découpage en segments et création d'embeddings stockés dans une base vectorielle **FAISS** [2].
- **Moteur RAG :** Orchestration via **LangChain** et génération via **Azure OpenAI** [9, 10].
- **Interface :** Application web légère développée avec **Streamlit** [9].

## 3. Structure du Projet

```text
PROJET_CHAT_SMSI/
├── corpus/        # Documents PDF/Word anonymisés
├── data/vector_store/  # Index vectoriel FAISS
├── src/                # Code source modulaire
│   ├── build_index.py    # Gestion de la base FAISS
│   ├── QnA_engine.py       # Logique RAG (LangChain)
│   ├── utils.py        #Journalisation minimale
├── app/                # Interface utilisateur (Streamlit)
└── logs/usage_logs.csv               # Traces des interactions (usage_logs.csv)
```
