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