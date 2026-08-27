# Chatbot SMSI – Assistant Documentaire Intelligent
Chatbot basé sur une approche **RAG (Retrieval-Augmented Generation)** pour interroger et exploiter la base documentaire d'un **SMSI** (ISO/IEC 27001), avec des réponses sourcées.

## 🎯 Objectif
Permettre aux utilisateurs (RSSI, DPO, conformité, audit) de poser des questions en langage naturel sur la documentation SMSI et d'obtenir des réponses fiables, contextualisées et **sourcées**, tout en signalant les questions hors corpus.

## ✨ Fonctionnalités
- 💬 Chat en langage naturel sur le corpus SMSI
- 🔎 Recherche sémantique (embeddings + base vectorielle)
- 📚 Réponses sourcées (document / section)
- 📊 Tableau de bord des indicateurs d'usage
- 📝 Journalisation des échanges

## 🏗️ Architecture
React (frontend) ──► API Python/FastAPI ──► LangChain (RAG) ──► LLM
                              │                     │
                         PostgreSQL           FAISS / ChromaDB

## 🛠️ Stack technique

| Couche | Technologies |
|--------|--------------|
|Frontend| React        |
|Backend |Python, FastAPI|
|RAG     |LangChain / LlamaIndex |
|Base vectorielle|FAISS |
|Base de données|PostgreSQL|
|LLM     | ChatGroq (openai/gpt-oss-120b)|

## ⚙️ Installation
# Backend 
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
# Frontend
cd frontend
npm install
## Configuration (.env)
GROQ_API_KEY=xxxxx
DATABASE_URL=postgresql://user:password@localhost:5432/chatbot_smsi
JWT_SECRET_KEY=xxxxx

## Lancement

# Backend
uvicorn app.main:app --reload

# Frontend
npm start


## 📄 Licence

MIT
