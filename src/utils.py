# Journalisation minimale (CSV)
import pandas as pd
from datetime import datetime
from src.config import LOG_FILE
import os

def log_interaction(question, answer, sources):
    data = {
        'timestamp': [datetime.now()],
        'question': [question],
        'answer': [answer],
        'sources': [sources]
    }
    df = pd.DataFrame(data)
    df.to_csv(LOG_FILE, mode='a', index=False, header=not os.path.exists(LOG_FILE))
if __name__ == "__main__":
    log_interaction()
    
def generer_titre(query: str, max_len: int = 50) -> str:
    titre = query.strip()
    if len(titre) > max_len:
        titre = titre[:max_len].rsplit(" ", 1)[0] + "..."
    return titre