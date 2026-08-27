import re
from collections import defaultdict
from pathlib import Path
import spacy
from presidio_analyzer import (
    AnalyzerEngine,
    Pattern,
    PatternRecognizer,
    RecognizerRegistry,
)
from presidio_analyzer.nlp_engine import NlpEngineProvider

KEYWORDS_FILE = Path(__file__).parent / "company_keywords.txt"


def _load_company_keywords():
    if not KEYWORDS_FILE.exists():
        return []
    with open(KEYWORDS_FILE, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]


_COMPANY_KEYWORDS_SORTED = sorted(_load_company_keywords(), key=len, reverse=True)
_KEYWORDS_PATTERN = (
    re.compile(
        "|".join(re.escape(k) for k in _COMPANY_KEYWORDS_SORTED), flags=re.IGNORECASE
    )
    if _COMPANY_KEYWORDS_SORTED
    else None
)


def mask_company_keywords(text: str) -> str:
    if not _KEYWORDS_PATTERN:
        return text
    return _KEYWORDS_PATTERN.sub("[ENTREPRISE]", text)



print("Chargement du modèle spaCy léger (fr_core_news_sm)...")


_NLP = spacy.load("fr_core_news_sm", disable=["tok2vec", "parser", "attribute_ruler", "lemmatizer"])

configuration = {
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "fr", "model_name": "fr_core_news_sm"}],
}
provider = NlpEngineProvider(nlp_configuration=configuration)
nlp_engine = provider.create_engine()

registry = RecognizerRegistry(supported_languages=["fr"])
try:
    registry.load_predefined_recognizers(languages=["fr"], nlp_engine=nlp_engine)
except TypeError:
    registry.load_predefined_recognizers(nlp_engine=nlp_engine)
    registry.supported_languages = ["fr"]


email_recognizer = PatternRecognizer(
    supported_entity="EMAIL_ADDRESS",
    patterns=[
        Pattern(
            name="email",
            regex=r"\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[A-Za-z]{2,}\b",
            score=0.85,
        )
    ],
    supported_language="fr",
)

phone_recognizer = PatternRecognizer(
    supported_entity="PHONE_NUMBER",
    patterns=[
        Pattern(
            name="phone_fr",
            regex=r"(?:(?:\+|00)33[\s.\-]?|0)[1-9](?:[\s.\-]?\d{2}){4}",
            score=0.7,
        )
    ],
    supported_language="fr",
)

iban_recognizer = PatternRecognizer(
    supported_entity="IBAN_CODE",
    patterns=[
        Pattern(name="iban_fr", regex=r"\bFR\d{2}[\sA-Z0-9]{20,27}\b", score=0.85)
    ],
    supported_language="fr",
)

siret_recognizer = PatternRecognizer(
    supported_entity="FR_SIRET",
    patterns=[
        Pattern(name="siret", regex=r"\b\d{3}\s?\d{3}\s?\d{3}\s?\d{5}\b", score=0.75)
    ],
    supported_language="fr",
)

for recognizer in [email_recognizer, phone_recognizer, iban_recognizer, siret_recognizer]:
    registry.add_recognizer(recognizer)

analyzer = AnalyzerEngine(
    registry=registry,
    nlp_engine=nlp_engine,
    supported_languages=["fr"],
)

ENTITY_MAP = {
    "PERSON": "PERSON",
    "EMAIL_ADDRESS": "EMAIL_ADDRESS",
    "PHONE_NUMBER": "PHONE_NUMBER",
    "LOCATION": "LOCATION",
    "IBAN_CODE": "IBAN_CODE",
    "FR_SIRET": "FR_SIRET",
}

print("Modèle et analyzer prêts.")



def add_lowercase_person_boost(text, results):
    occupied = [(r.start, r.end) for r in results]
    extra = []
    

    for ent in _NLP(text).ents:
        if ent.label_ in {"PER", "PERSON"}:
            s, e = ent.start_char, ent.end_char
            overlaps = any(not (e <= os_ or s >= oe) for os_, oe in occupied)
            if not overlaps:
                class SimpleResult:
                    def __init__(self, start, end, entity_type, score):
                        self.start = start
                        self.end = end
                        self.entity_type = entity_type
                        self.score = score
                extra.append(SimpleResult(s, e, "PERSON", 0.55))
    return list(results) + extra


def stable_placeholder(entity_type, index):
    return f"[{entity_type}_{index:03d}]"


def anonymize_text(text, language="fr", boost_lowercase_person=True):
    if language != "fr":
        language = "fr"

    text = mask_company_keywords(text)

    # Détection PII via Presidio
    results = analyzer.analyze(text=text, language=language)

    if boost_lowercase_person:
        results = add_lowercase_person_boost(text, results)

    results = sorted(results, key=lambda r: (r.start, -(r.end - r.start)))

    filtered = []
    current_end = -1
    for r in results:
        if r.start >= current_end:
            filtered.append(r)
            current_end = r.end

    counters = defaultdict(int)
    mapping = {}
    entities = []

    new_text_parts = []
    cursor = 0

    for r in filtered:
        raw_entity = getattr(r, "entity_type", "PII")
        entity = ENTITY_MAP.get(raw_entity, raw_entity)
        original_value = text[r.start : r.end]

        counters[entity] += 1
        placeholder = stable_placeholder(entity, counters[entity])

        new_text_parts.append(text[cursor : r.start])
        new_text_parts.append(placeholder)
        cursor = r.end

        mapping[placeholder] = original_value
        entities.append(
            {
                "entity_type": entity,
                "start": r.start,
                "end": r.end,
                "score": float(getattr(r, "score", 0.0)),
                "text": original_value,
                "placeholder": placeholder,
            }
        )

    new_text_parts.append(text[cursor:])
    anonymized = "".join(new_text_parts)

    return {
        "anonymized_text": anonymized,
        "mapping": mapping,
        "entities": entities,
    }


def restore_text(text, mapping):
    restored = text
    for placeholder in sorted(mapping.keys(), key=len, reverse=True):
        restored = restored.replace(placeholder, mapping[placeholder])
    return restored


def anonymize_documents(documents, boost_lowercase_person=True):
    for i, doc in enumerate(documents, start=1):
        result = anonymize_text(
            doc.page_content, boost_lowercase_person=boost_lowercase_person
        )
        doc.page_content = result["anonymized_text"]
        doc.metadata["anonymization_mapping"] = result["mapping"]
        if i % 20 == 0 or i == len(documents):
            print(f"  {i}/{len(documents)} documents anonymisés...")
    return documents


if __name__ == "__main__":
    sample = "Bonjour, je m'appelle Jean Dupont. Mon email est jean.dupont@email.fr et je travaille chez COMAR&HAYETT Assurances."
    result = anonymize_text(sample)
    print("\n--- RÉSULTAT ---")
    print("APRÈS :", result["anonymized_text"])
    print("MAPPING :", result["mapping"])
