import sys
print("1. Démarrage", flush=True)

import time
t0 = time.time()

import spacy
print(f"2. spacy importé ({time.time()-t0:.1f}s)", flush=True)

t1 = time.time()
nlp = spacy.load("fr_core_news_md")
print(f"3. modèle chargé ({time.time()-t1:.1f}s)", flush=True)

t2 = time.time()
doc = nlp("Jean Dupont habite à Paris.")
print(f"4. traitement fait ({time.time()-t2:.1f}s)", flush=True)
print([(ent.text, ent.label_) for ent in doc.ents], flush=True)