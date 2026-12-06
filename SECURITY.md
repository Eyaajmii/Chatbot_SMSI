# 🛡️ Politique de Sécurité (`SECURITY.md`)

Ce document décrit les mesures de sécurité mises en place dans le cadre du **Proof of Concept (PoC) Chatbot SMSI** ainsi que les règles de protection des données et de signalement des vulnérabilités.

---

## 🔒 1. Protection des données et confidentialité

Conformément aux exigences de sécurité de l'information (norme **ISO/IEC 27001**) et aux politiques internes de **COMAR Assurances / Hayett** :

- **Exclusion des documents sensibles :** Aucun document interne (notes de service, politiques, chartes) ni aucun index vectoriel pré-généré n'est stocké dans ce dépôt Git (`corpus/`, `data/corpus_anonymized/` et `data/vector_store/faiss_index/` sont volontairement exclus).
- **Anonymisation préalable :** Les données traitées en local suivent un processus d'anonymisation avant toute indexation vectorielle.
- **Clés et secrets :** Aucune clé API (`GROQ_API_KEY`), identifiant de base de données (`DATABASE_URL`) ou clé secrète (`JWT_SECRET_KEY`) ne doit être versionné. L'utilisation d'un fichier `.env` local non suivi par Git est obligatoire.

---

## 🏗️ 2. Mesures de sécurité applicative

- **Authentification & Contrôle d'accès :** Les échanges avec l'API sont sécurisés par jetons **JWT (JSON Web Tokens)**.
- **Prévention des hallucinations (Grounding RAG) :** Le modèle est contraint de répondre uniquement à partir du contexte extrait de la base documentaire SMSI et de signaler explicitement les questions hors périmètre.
- **Traçabilité et Audit :** Les requêtes et réponses sont journalisées pour permettre le suivi d'usage et l'audit de conformité, sans exposition de données personnelles sensibles.

---

## ⚙️ 3. Bonnes pratiques de déploiement local

Si vous déployez ce PoC dans un environnement de test ou de démonstration :
1. Utilisez des mots de passe forts pour la base de données **PostgreSQL**.
2. Générez une clé `JWT_SECRET_KEY` aléatoire et robuste.
3. Restreignez l'accès réseau aux ports de l'API (`8000`) et de la base de données (`5432`).
4. Assurez-vous que les dossiers `corpus/`, `data/` et le fichier `.env` figurent bien dans le fichier `.gitignore`.

---

## 🚨 4. Signalement d'une vulnérabilité

Ce projet étant une preuve de concept à usage interne et académique :
- **Ne publiez jamais de faille de sécurité publiquement** dans les *Issues* GitHub.
- Si vous identifiez une vulnérabilité ou une fuite potentielle de données sensibles, veuillez contacter directement le **Responsable de la Sécurité des Systèmes d'Information (RSSI)** de l'entreprise ou l'auteur du projet par canal interne sécurisé.

---

## 📅 Versions supportées

| Version | Statut | Support sécurité |
| :--- | :--- | :--- |
| `v1.0-poc` (actuelle) | Proof of Concept (Fin de stage) | ✅ Maintenue pour démonstration |
