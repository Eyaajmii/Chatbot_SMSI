"""
Évaluation du système RAG (SMSI QaEngine)
==========================================

Évalue séparément :
  1. Le RETRIEVAL (le vectorstore FAISS trouve-t-il les bons documents ?)
  2. La GÉNÉRATION (le LLM produit-il une réponse fidèle et pertinente
     à partir du contexte récupéré ?)

Prérequis :
    pip install ragas datasets

Avant de lancer ce script :
  - Créez eval/golden_dataset.json (voir format et exemple plus bas)
  - Vérifiez que VECTOR_STORE_DIR pointe vers un index déjà construit
    (build_index.py exécuté au préalable)
"""

import json
import os

from datasets import Dataset
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from ragas import evaluate
from ragas.metrics import (
    answer_relevancy,
    context_precision,
    context_recall,
    faithfulness,
)

from src.config import EMBEDDING_MODEL, VECTOR_STORE_DIR
from src.QnA_engine import get_answer  # adapter le chemin d'import si besoin

GOLDEN_SET_PATH = "eval/golden_dataset.json"
RESULTS_DIR = "eval/results"


# ---------------------------------------------------------------------------
# 0. Chargement du golden dataset
# ---------------------------------------------------------------------------
def load_golden_dataset(path: str = GOLDEN_SET_PATH) -> list[dict]:
    """
    Format attendu (à constituer manuellement, idéalement 50-100 exemples
    couvrant : questions dans le corpus, questions limites, questions
    clairement hors-sujet, salutations) :

    [
      {
        "question": "Quelle est la politique de classification de l'information ?",
        "ground_truth": "La politique classe l'information en 4 niveaux : public, interne, confidentiel, secret...",
        "sources_attendues": ["politique_classification.pdf"],
        "type": "in_scope"
      },
      {
        "question": "Quelle est la capitale de la France ?",
        "ground_truth": null,
        "sources_attendues": [],
        "type": "out_of_scope"
      }
    ]
    """
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Golden dataset introuvable : {path}. "
            "Créez-le manuellement (voir docstring de load_golden_dataset)."
        )
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# 1. Évaluation du RETRIEVAL seul (sans passer par le LLM)
# ---------------------------------------------------------------------------
def evaluate_retrieval(golden_set: list[dict], k: int = 5) -> list[dict]:
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    vectorstore = FAISS.load_local(
        VECTOR_STORE_DIR, embeddings, allow_dangerous_deserialization=True
    )

    resultats = []
    for item in golden_set:
        if item.get("type") == "out_of_scope":
            continue  # pas de source attendue, non pertinent pour precision/recall

        query = item["question"]
        sources_attendues = set(item.get("sources_attendues", []))

        docs_scores = vectorstore.similarity_search_with_score(query, k=k)
        sources_recuperees = [d.metadata.get("source", "inconnu") for d, _ in docs_scores]

        hits = [s for s in sources_recuperees if s in sources_attendues]
        precision_at_k = len(hits) / k if k else 0.0
        recall_at_k = (
            len(set(hits)) / len(sources_attendues) if sources_attendues else None
        )

        reciprocal_rank = 0.0
        for rank, s in enumerate(sources_recuperees, start=1):
            if s in sources_attendues:
                reciprocal_rank = 1 / rank
                break

        resultats.append(
            {
                "question": query,
                "precision_at_k": precision_at_k,
                "recall_at_k": recall_at_k,
                "reciprocal_rank": reciprocal_rank,
                "distances": [round(float(s), 4) for _, s in docs_scores],
            }
        )

    precisions = [r["precision_at_k"] for r in resultats]
    recalls = [r["recall_at_k"] for r in resultats if r["recall_at_k"] is not None]
    mrr = sum(r["reciprocal_rank"] for r in resultats) / len(resultats) if resultats else 0

    print(f"\n--- Retrieval (k={k}) ---")
    print(f"Precision@{k} moyenne : {sum(precisions)/len(precisions):.3f}" if precisions else "n/a")
    if recalls:
        print(f"Recall@{k} moyen      : {sum(recalls)/len(recalls):.3f}")
    print(f"MRR                   : {mrr:.3f}")

    # Aide à calibrer SEUIL_DISTANCE dans QaEngine.py : distribution des
    # distances du 1er document pertinent trouvé
    distances_hits = [
        r["distances"][0] for r in resultats if r["reciprocal_rank"] == 1.0
    ]
    if distances_hits:
        print(
            f"Distance moyenne du meilleur hit (aide au calibrage de SEUIL_DISTANCE) : "
            f"{sum(distances_hits)/len(distances_hits):.4f} "
            f"(min={min(distances_hits):.4f}, max={max(distances_hits):.4f})"
        )

    return resultats


# ---------------------------------------------------------------------------
# 2. Évaluation de la GÉNÉRATION avec RAGAS (bout en bout, via get_answer)
# ---------------------------------------------------------------------------
def evaluate_generation(golden_set: list[dict]):
    questions, answers, contexts, ground_truths = [], [], [], []

    for item in golden_set:
        if item.get("type") == "out_of_scope":
            continue  # RAGAS attend une ground_truth réelle

        query = item["question"]
        reponse, source_docs = get_answer(query)  # db=None => pas de log en base

        questions.append(query)
        answers.append(reponse)
        contexts.append([d.page_content for d in source_docs] or [""])
        ground_truths.append(item["ground_truth"])

    dataset = Dataset.from_dict(
        {
            "question": questions,
            "answer": answers,
            "contexts": contexts,
            "ground_truth": ground_truths,
        }
    )

    print("\n--- Génération (RAGAS) ---")
    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_precision, context_recall],
    )
    print(result)
    return result


# ---------------------------------------------------------------------------
# 3. Vérification du comportement "hors-sujet" (garde-fou du prompt)
# ---------------------------------------------------------------------------
def evaluate_refusal(golden_set: list[dict]):
    from src.QaEngine import MESSAGE_HORS_SUJET

    hors_sujet_items = [i for i in golden_set if i.get("type") == "out_of_scope"]
    if not hors_sujet_items:
        print("\n--- Refus hors-sujet ---\nAucun exemple 'out_of_scope' dans le golden set.")
        return

    corrects = 0
    for item in hors_sujet_items:
        reponse, _ = get_answer(item["question"])
        if MESSAGE_HORS_SUJET.strip() in reponse.strip():
            corrects += 1

    taux = corrects / len(hors_sujet_items)
    print(f"\n--- Refus hors-sujet ---\nTaux de refus correct : {taux:.1%} ({corrects}/{len(hors_sujet_items)})")


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    os.makedirs(RESULTS_DIR, exist_ok=True)
    golden_set = load_golden_dataset()

    retrieval_results = evaluate_retrieval(golden_set, k=5)
    with open(f"{RESULTS_DIR}/retrieval.json", "w", encoding="utf-8") as f:
        json.dump(retrieval_results, f, ensure_ascii=False, indent=2)

    generation_results = evaluate_generation(golden_set)

    evaluate_refusal(golden_set)