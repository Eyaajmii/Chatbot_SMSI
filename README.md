# 🛡️ Chatbot SMSI – Assistant Documentaire Intelligent

Assistant conversationnel basé sur une architecture **RAG (Retrieval-Augmented Generation)** conçu pour interroger et exploiter la base documentaire d'un **Système de Management de la Sécurité de l'Information (SMSI – ISO/IEC 27001)** avec des réponses fiables et sourcées.

---

## 🎯 Objectif du projet

Permettre aux équipes opérationnelles et de gouvernance (**RSSI, DPO, Conformité, Audit**) de poser des questions en langage naturel sur le corpus documentaire interne et d'obtenir des réponses :
- **Contextualisées et exactes**, basées uniquement sur les documents officiels.
- **Sourcées**, avec citation précise du document et de la section de référence.
- **Sécurisées**, avec détection et signalement automatique des questions hors périmètre (évitant les hallucinations).

---

## ✨ Fonctionnalités principales

- 💬 **Interface conversationnelle intuitive** en langage naturel sur le corpus SMSI.
- 🔍 **Recherche sémantique avancée** par embeddings et indexation vectorielle.
- 📚 **Traçabilité des sources** pour chaque réponse générée.
- 📊 **Tableau de bord analytique** des indicateurs d'usage et des requêtes fréquentes.
- 📝 **Journalisation complète** des échanges pour le suivi et l'audit.

---

## 🏗️ Architecture technique

```text
React (Frontend) ──► API Python / FastAPI ──► Pipeline RAG (LangChain) ──► LLM (Groq)
                              │                          │
                         PostgreSQL                 Index FAISS
```

### Stack technologique

| Couche | Technologies |
| :--- | :--- |
| **Frontend** | React |
| **Backend** | Python, FastAPI |
| **Orchestration RAG** | LangChain / LlamaIndex |
| **Base vectorielle** | FAISS |
| **Base de données** | PostgreSQL |
| **Modèle de langage (LLM)** | ChatGroq (`openai/gpt-oss-120b`) |

---

## ⚠️ Confidentialité & Données exclues du dépôt

> **Note importante relative à la sécurité des données :**  
> Pour des raisons strictes de confidentialité et de protection des données d'entreprise, les répertoires suivants ont été **volontairement supprimés et exclus** de ce dépôt GitHub :
> - `corpus/` : Documents sources internes (notes de service, politiques de sécurité, chartes).
> - `data/corpus_anonymized/` : Versions prétraitées et anonymisées des documents.
> - `data/vector_store/faiss_index/` : Base vectorielle pré-calculée (embeddings FAISS).

Pour exécuter le projet en local, vous devrez fournir votre propre jeu de documents et régénérer l'index vectoriel (voir étape d'indexation ci-dessous).

---

## 🚀 Installation et configuration

### 1. Cloner le dépôt
```bash
git clone https://github.com
cd Proof-of-Concept-de-chatbot-SMSI
```

### 2. Installation du Backend
```bash
# Création et activation de l'environnement virtuel
python -m venv venv
source venv/bin/activate        # Sous Linux/macOS
# venv\Scripts\activate         # Sous Windows

# Installation des dépendances et migration de la base de données
pip install -r requirements.txt
alembic upgrade head
```

### 3. Installation du Frontend
```bash
cd frontend
npm install
cd ..
```

### 4. Configuration des variables d'environnement
Créez un fichier `.env` à la racine du projet et renseignez les paramètres suivants :
```env
GROQ_API_KEY=votre_cle_api_groq
DATABASE_URL=postgresql://user:password@localhost:5432/chatbot_smsi
JWT_SECRET_KEY=votre_cle_secrete_jwt
```

### 5. Préparation des données et construction de l'index FAISS
1. Créez l'arborescence requise et déposez vos documents PDF dans le dossier `corpus/` :
   ```bash
   mkdir -p corpus data/corpus_anonymized data/vector_store/faiss_index
   ```
2. Lancez le script de génération de la base vectorielle :
   ```bash
   python src/build_index.py
   ```

---

## ▶️ Lancement de l'application

### Démarrer le serveur Backend (FastAPI)
```bash
uvicorn app.main:app --reload
```
*L'API et sa documentation interactive (Swagger) seront accessibles sur `http://localhost:8000/docs`.*

### Démarrer l'interface Frontend (React)
```bash
cd frontend
npm start
```
*L'application web sera accessible sur `http://localhost:3000`.*

---

## 🔒 Propriété intellectuelle & Confidentialité

Ce projet a été développé dans le cadre d'un **Projet de Fin d'Études / Stage** au sein de **COMAR Assurances / Hayett**.

- **Droits d'auteur :** L'ensemble du code source, de l'architecture et des travaux associés est la propriété exclusive de l'entreprise d'accueil.
- **Usage :** Ce dépôt constitue une preuve de concept (*Proof of Concept*) destinée uniquement à un usage interne et académique (évaluation et soutenance). Toute reproduction, distribution ou exploitation commerciale sans autorisation écrite préalable est strictement interdite.
