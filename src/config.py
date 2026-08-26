#Parametre globaux
import os
# Chemins
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS_DIR = os.path.join(BASE_DIR, "corpus")
CORPUS_Exemple = os.path.join(BASE_DIR, "exemple_corpus")

VECTOR_STORE_DIR = os.path.join(BASE_DIR, "data", "vector_store", "faiss_index")
LOG_FILE = os.path.join(BASE_DIR, "logs", "usage_logs.csv")

# Paramètres Modèles
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100

#AZURE OPENIA
#AZURE_OPENAI_ENDPOINT = "https://xxx.openai.azure.com/"
#AZURE_OPENAI_API_KEY = "xxxxxxxx"
#AZURE_OPENAI_DEPLOYMENT = "gpt-4o-mini"
#AZURE_OPENAI_API_VERSION = "2024-02-15-preview"
DB_PATH=os.path.join(BASE_DIR,"database","chatbot.db")
#LDAP CONFIGURATION
# LDAP_SERVER = "ldaps://"
# LDAP_DOMAIN = "comar.tn"
# LDAP_BASE_DN = "OU=Utilisateurs,DC=comar,DC=tn"