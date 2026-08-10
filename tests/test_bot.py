import sys
import os
import traceback 

# 1. On remonte d'un niveau (..) pour que Python trouve le dossier 'src' 
# à la racine de votre projet (D:\StageComar\chatbot_smsi)
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root) 

# 2. On importe get_answer depuis votre fichier src/rag/engine.py
from src.QnA_engine import get_answer
def main():
    print("****TEST DU CHATBOT****")
    question="Quelle est la politique de gestion des mots de passe ?"
    print(f"\n [Question posée]:{question}\n")
    try:
        answer,sources=get_answer(question)
        print("[Réponse] :")
        print(answer)
        print("[Sources utilisées] :")
        for i,doc in enumerate(sources,1):
            source_name=doc.metadata.get('source','Inconnu')
            print(f"{i}. Document : {os.path.basename(source_name)}")
    except Exception:
        print("\n===== ERREUR COMPLÈTE =====")
        traceback.print_exc()
if __name__=="__main__":
    main()
        