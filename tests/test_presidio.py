import sys
print("1. Démarrage", flush=True)

import time
t0 = time.time()

from presidio_analyzer.nlp_engine import NlpEngineProvider
print(f"2. import NlpEngineProvider ({time.time()-t0:.1f}s)", flush=True)

t1 = time.time()
nlp_config = {
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "fr", "model_name": "fr_core_news_md"}],
}
nlp_engine = NlpEngineProvider(nlp_configuration=nlp_config).create_engine()
print(f"3. nlp_engine créé ({time.time()-t1:.1f}s)", flush=True)

t2 = time.time()
from presidio_analyzer import AnalyzerEngine
analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["fr"])
print(f"4. AnalyzerEngine créé ({time.time()-t2:.1f}s)", flush=True)

t3 = time.time()
results = analyzer.analyze(text="Jean Dupont habite à Paris, tel 06 12 34 56 78", language="fr")
print(f"5. analyze fait ({time.time()-t3:.1f}s)", flush=True)
print(results, flush=True)

t4 = time.time()
from presidio_anonymizer import AnonymizerEngine
anonymizer = AnonymizerEngine()
print(f"6. AnonymizerEngine créé ({time.time()-t4:.1f}s)", flush=True)