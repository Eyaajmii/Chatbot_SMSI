import re
import logging
from pathlib import Path

from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

logger = logging.getLogger(__name__)

KEYWORDS_FILE = Path(__file__).parent / "company_keywords.txt"

PII_ENTITIES = [
    "PERSON",
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "LOCATION",
    "IP_ADDRESS",
    "IBAN_CODE",
    "CREDIT_CARD",
]

_analyzer = None
_anonymizer = None


def _get_engines():
    """Charge Presidio + le modèle spaCy français une seule fois (lazy init)."""
    global _analyzer, _anonymizer
    if _analyzer is None:
        from presidio_analyzer.nlp_engine import NlpEngineProvider

        nlp_config = {
            "nlp_engine_name": "spacy",
            "models": [{"lang_code": "fr", "model_name": "fr_core_news_lg"}],
        }
        nlp_engine = NlpEngineProvider(nlp_configuration=nlp_config).create_engine()
        _analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["fr"])
        _anonymizer = AnonymizerEngine()
    return _analyzer, _anonymizer


def _load_company_keywords():
    """Charge la liste des mots-clés d'entreprise depuis company_keywords.txt."""
    if not KEYWORDS_FILE.exists():
        logger.warning("Fichier %s introuvable, aucun mot-clé entreprise chargé.", KEYWORDS_FILE)
        return []

    keywords = []
    with open(KEYWORDS_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                keywords.append(line)
    return keywords


_COMPANY_KEYWORDS = _load_company_keywords()
# Tri par longueur décroissante pour éviter qu'un mot-clé court écrase un mot-clé
# plus long qui le contient (ex: "RH" ne doit pas casser "ApplicationRH-Interne")
_COMPANY_KEYWORDS_SORTED = sorted(_COMPANY_KEYWORDS, key=len, reverse=True)
_KEYWORDS_PATTERN = None
if _COMPANY_KEYWORDS_SORTED:
    _KEYWORDS_PATTERN = re.compile(
        "|".join(re.escape(k) for k in _COMPANY_KEYWORDS_SORTED),
        flags=re.IGNORECASE,
    )


# ---------------------------------------------------------------------------
# Fonctions d'anonymisation
# ---------------------------------------------------------------------------

def mask_company_keywords(text: str) -> str:
    """Remplace tous les mots-clés d'entreprise (liste noire) par [ENTREPRISE]."""
    if not _KEYWORDS_PATTERN:
        return text
    return _KEYWORDS_PATTERN.sub("[ENTREPRISE]", text)


def mask_pii(text: str) -> str:
    """Détecte et masque les données personnelles via Presidio."""
    if not text or not text.strip():
        return text

    analyzer, anonymizer = _get_engines()

    results = analyzer.analyze(text=text, language="fr", entities=PII_ENTITIES)
    if not results:
        return text

    operators = {entity: OperatorConfig("replace", {"new_value": f"[{entity}]"}) for entity in PII_ENTITIES}

    anonymized = anonymizer.anonymize(text=text, analyzer_results=results, operators=operators)
    return anonymized.text


def anonymize_text(text: str) -> str:
    """Applique les deux couches d'anonymisation sur un texte brut."""
    text = mask_company_keywords(text)
    text = mask_pii(text)
    return text


def anonymize_documents(documents):
    """
    Anonymise en place une liste de Document LangChain (documents avec .page_content).
    Retourne la même liste, avec page_content modifié.
    """
    for doc in documents:
        original_len = len(doc.page_content)
        doc.page_content = anonymize_text(doc.page_content)
        logger.debug("Document anonymisé (%d -> %d caractères)", original_len, len(doc.page_content))
    return documents


if __name__ == "__main__":
    # Petit test rapide en ligne de commande
    sample = (
        "Contactez Jean Dupont au 06 12 34 56 78 ou jean.dupont@nomdelentreprise.com "
        "pour toute question sur la politique SMSI de NomDeLEntreprise."
    )
    print("AVANT :", sample)
    print("APRÈS :", anonymize_text(sample))