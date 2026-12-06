# ============================================================
# Gestion de la base FAISS avec OCR pour les PDF scannés
# ============================================================

import json
import time
import os
import io

import pymupdf  # PyMuPDF
import pytesseract

from PIL import Image

from langchain_core.documents import Document

from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from anonymizer import anonymize_documents
from config import CORPUS_DIR, VECTOR_STORE_DIR, EMBEDDING_MODEL


# ============================================================
# CONFIGURATION OCR
# ============================================================

# Tesseract est installé ici sur ton PC
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# Français + anglais
OCR_LANG = "fra+eng"

# Résolution OCR
OCR_SCALE = 2.5

# Configuration Tesseract
# PSM 3 = segmentation automatique de page
OCR_CONFIG = "--psm 3"


# ============================================================
# NORMALISATION SOURCE
# ============================================================

def normalize_source(source):
    """
    Normalise le nom du fichier source pour éviter
    les différences de casse et d'espaces.
    """

    if not source:
        return ""

    source = os.path.basename(str(source))
    source = source.strip().lower()

    # Normaliser les espaces
    source = " ".join(source.split())

    return source


# ============================================================
# OCR D'UNE PAGE PDF
# ============================================================

def ocr_pdf_page(page):
    pix = page.get_pixmap(
        matrix=pymupdf.Matrix(OCR_SCALE, OCR_SCALE),
        alpha=False
    )

    image_bytes = pix.tobytes("png")

    image = Image.open(
        io.BytesIO(image_bytes)
    ).convert("RGB")

    text = pytesseract.image_to_string(
        image,
        lang=OCR_LANG,
        config=OCR_CONFIG
    )

    return text.strip()


# ============================================================
# CHARGEMENT D'UN PDF AVEC OCR
# ============================================================

def load_pdf_with_ocr(path, stats):
    """
    Charge un PDF avec extraction classique.

    Si une page ne contient pas de texte extractible,
    OCR est utilisé automatiquement.

    stats permet de suivre les succès/échecs OCR.
    """

    documents = []

    filename = os.path.basename(path)

    # --------------------------------------------------------
    # Ouverture PDF avec PyMuPDF
    # --------------------------------------------------------

    try:

        pdf = pymupdf.open(path)

    except Exception as e:

        print(
            f"❌ Impossible d'ouvrir le PDF : {filename}"
        )

        print(f"   Erreur : {e}")

        stats["pdf_errors"] += 1

        return documents

    # --------------------------------------------------------
    # Tentative extraction classique avec PyPDFLoader
    # --------------------------------------------------------

    try:

        loader = PyPDFLoader(path)
        pdf_documents = loader.load()

    except Exception as e:

        print(
            f"⚠️ PyPDFLoader a échoué : {filename}"
        )

        print(f"   Erreur : {e}")

        pdf_documents = []

    # --------------------------------------------------------
    # Nombre réel de pages
    # --------------------------------------------------------

    number_of_pages = len(pdf)

    stats["pdf_files"] += 1
    stats["pages_total"] += number_of_pages

    # --------------------------------------------------------
    # Traitement page par page
    # --------------------------------------------------------

    for page_number in range(number_of_pages):

        # ----------------------------------------------------
        # Récupération du document LangChain correspondant
        # ----------------------------------------------------

        if page_number < len(pdf_documents):

            doc = pdf_documents[page_number]

        else:

            doc = Document(
                page_content="",
                metadata={}
            )

        # ----------------------------------------------------
        # Metadata
        # ----------------------------------------------------

        doc.metadata["source"] = path

        doc.metadata["source_filename"] = filename

        doc.metadata["page"] = page_number + 1

        # ----------------------------------------------------
        # Texte extrait normalement
        # ----------------------------------------------------

        text = doc.page_content.strip()

        # ----------------------------------------------------
        # CAS 1 : texte disponible
        # ----------------------------------------------------

        if text:

            stats["pages_text"] += 1

            documents.append(doc)

            continue

        # ----------------------------------------------------
        # CAS 2 : page scannée -> OCR
        # ----------------------------------------------------

        stats["pages_ocr_attempted"] += 1

        try:

            page = pdf[page_number]

            ocr_text = ocr_pdf_page(page)

            # ------------------------------------------------
            # OCR réussi
            # ------------------------------------------------

            if ocr_text:

                doc.page_content = ocr_text

                doc.metadata["ocr"] = True

                stats["pages_ocr_success"] += 1

                documents.append(doc)

                

            # ------------------------------------------------
            # OCR vide
            # ------------------------------------------------

            else:

                stats["pages_ocr_empty"] += 1

                print(
                    f"  ⚠️ OCR vide : "
                    f"{filename} "
                    f"- page {page_number + 1}"
                )

                # On garde quand même la page dans les stats,
                # mais pas dans les documents FAISS.

        # ----------------------------------------------------
        # Erreur OCR
        # ----------------------------------------------------

        except Exception as e:

            stats["pages_ocr_failed"] += 1

            print(
                f"  ❌ Erreur OCR page "
                f"{page_number + 1}: {e}"
            )

            # Ajouter le fichier dans la liste des échecs
            if filename not in stats["ocr_failed_files"]:

                stats["ocr_failed_files"].append(
                    filename
                )

    pdf.close()

    return documents


# ============================================================
# CHARGEMENT GLOBAL DU CORPUS
# ============================================================

def load_documents():

    if not os.path.isdir(CORPUS_DIR):

        raise FileNotFoundError(
            f"CORPUS_DIR introuvable : {CORPUS_DIR}"
        )

    documents = []

    files = sorted(
        os.listdir(CORPUS_DIR)
    )

    # --------------------------------------------------------
    # Statistiques
    # --------------------------------------------------------

    stats = {

        "files_found": 0,

        "pdf_files": 0,

        "pdf_errors": 0,

        "docx_files": 0,

        "txt_files": 0,

        "pages_total": 0,

        "pages_text": 0,

        "pages_ocr_attempted": 0,

        "pages_ocr_success": 0,

        "pages_ocr_empty": 0,

        "pages_ocr_failed": 0,

        "ocr_failed_files": [],
    }

    # --------------------------------------------------------
    # Parcours des fichiers
    # --------------------------------------------------------

    for file in files:

        path = os.path.join(
            CORPUS_DIR,
            file
        )

        if not os.path.isfile(path):
            continue

        file_lower = file.lower()

        # Compter les fichiers supportés
        if file_lower.endswith(
            (".pdf", ".docx", ".txt")
        ):

            stats["files_found"] += 1

        # ====================================================
        # PDF
        # ====================================================

        if file_lower.endswith(".pdf"):

            print("\n" + "-" * 60)

            print(
                f"PDF : {file}"
            )

            print("-" * 60)

            pdf_documents = load_pdf_with_ocr(
                path,
                stats
            )

            documents.extend(
                pdf_documents
            )

        # ====================================================
        # DOCX
        # ====================================================

        elif file_lower.endswith(".docx"):

            print(
                f"\nDOCX : {file}"
            )

            try:

                loader = Docx2txtLoader(
                    path
                )

                docs = loader.load()

                for doc in docs:

                    doc.metadata["source"] = path

                    doc.metadata[
                        "source_filename"
                    ] = file

                documents.extend(docs)

                stats["docx_files"] += 1

            except Exception as e:

                print(
                    f"❌ Erreur DOCX : {file}"
                )

                print(
                    f"   {e}"
                )

        # ====================================================
        # TXT
        # ====================================================

        elif file_lower.endswith(".txt"):

            print(
                f"\nTXT : {file}"
            )

            try:

                loader = TextLoader(
                    path,
                    encoding="utf-8"
                )

                docs = loader.load()

                for doc in docs:

                    doc.metadata["source"] = path

                    doc.metadata[
                        "source_filename"
                    ] = file

                documents.extend(docs)

                stats["txt_files"] += 1

            except Exception as e:

                print(
                    f"❌ Erreur TXT : {file}"
                )

                print(
                    f"   {e}"
                )

    # --------------------------------------------------------
    # Affichage statistiques
    # --------------------------------------------------------

    print("\n========================================")
    print("STATISTIQUES CHARGEMENT")
    print("========================================")

    print(
        f"Fichiers supportés trouvés : "
        f"{stats['files_found']}"
    )

    print(
        f"PDF : "
        f"{stats['pdf_files']}"
    )

    print(
        f"DOCX : "
        f"{stats['docx_files']}"
    )

    print(
        f"TXT : "
        f"{stats['txt_files']}"
    )

    print(
        f"Pages PDF totales : "
        f"{stats['pages_total']}"
    )

    print(
        f"Pages avec texte natif : "
        f"{stats['pages_text']}"
    )

    print(
        f"Pages envoyées en OCR : "
        f"{stats['pages_ocr_attempted']}"
    )

    print(
        f"Pages OCR réussies : "
        f"{stats['pages_ocr_success']}"
    )

    print(
        f"Pages OCR vides : "
        f"{stats['pages_ocr_empty']}"
    )

    print(
        f"Pages OCR en erreur : "
        f"{stats['pages_ocr_failed']}"
    )

    # --------------------------------------------------------
    # Fichiers OCR problématiques
    # --------------------------------------------------------

    if stats["ocr_failed_files"]:

        print(
            "\n⚠️ FICHIERS AVEC ERREURS OCR :"
        )

        for filename in sorted(
            stats["ocr_failed_files"]
        ):

            print(
                f" - {filename}"
            )

    else:

        print(
            "\n✓ Aucun fichier avec erreur OCR."
        )

    print("========================================")

    return documents, stats


# ============================================================
# SOURCES
# ============================================================

def get_sources(documents):

    sources = set()

    for doc in documents:

        source = doc.metadata.get(
            "source_filename",
            doc.metadata.get(
                "source",
                ""
            )
        )

        source = normalize_source(
            source
        )

        if source:

            sources.add(source)

    return sources


# ============================================================
# ANALYSE DU TEXTE
# ============================================================

def analyze_documents(documents):

    sources_with_text = set()

    sources_without_text = set()

    pages_without_text = 0

    for doc in documents:

        source = normalize_source(
            doc.metadata.get(
                "source_filename",
                doc.metadata.get(
                    "source",
                    ""
                )
            )
        )

        text = doc.page_content.strip()

        if text:

            sources_with_text.add(
                source
            )

        else:

            sources_without_text.add(
                source
            )

            pages_without_text += 1

    print("\n=== ANALYSE DU TEXTE ===")

    print(
        f"Sources avec texte : "
        f"{len(sources_with_text)}"
    )

    print(
        f"Sources sans texte : "
        f"{len(sources_without_text)}"
    )

    print(
        f"Pages sans texte : "
        f"{pages_without_text}"
    )

    if sources_without_text:

        print(
            "\n⚠️ SOURCES TOUJOURS SANS TEXTE :"
        )

        for source in sorted(
            sources_without_text
        ):

            print(
                f" - {source}"
            )

    print("=" * 40)


# ============================================================
# SAUVEGARDE CORPUS ANONYMISÉ
# ============================================================

def save_anonymized_corpus(
    docs,
    output_dir="data/corpus_anonymized"
):

    os.makedirs(
        output_dir,
        exist_ok=True
    )

    for i, doc in enumerate(docs):

        source = doc.metadata.get(
            "source",
            f"doc_{i}"
        )

        filename = (
            os.path.basename(source)
            .replace(".", "_")
            + f"_{i}.json"
        )

        output_path = os.path.join(
            output_dir,
            filename
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                {
                    "metadata": doc.metadata,
                    "content": doc.page_content
                },
                f,
                ensure_ascii=False,
                indent=2,
            )


# ============================================================
# CONSTRUCTION FAISS
# ============================================================

def build_vector_store():

    t0 = time.time()

    print("\n========================================")
    print("1. CHARGEMENT DES DOCUMENTS")
    print("========================================")

    documents, stats = load_documents()

    print(
        f"\n{len(documents)} pages/documents chargés "
        f"({time.time() - t0:.1f}s)"
    )

    print(
        f"Nombre de sources réellement chargées : "
        f"{len(get_sources(documents))}"
    )

    analyze_documents(
        documents
    )

    # --------------------------------------------------------
    # Vérification importante
    # --------------------------------------------------------

    if not documents:

        raise RuntimeError(
            "\n❌ Aucun document n'a été chargé.\n"
            "Vérifie CORPUS_DIR et les fichiers du corpus."
        )

    # ========================================================
    # 2. ANONYMISATION
    # ========================================================

    t1 = time.time()

    print("\n========================================")
    print("2. ANONYMISATION")
    print("========================================")

    documents = anonymize_documents(
        documents
    )

    print(
        f"Anonymisation terminée "
        f"({time.time() - t1:.1f}s)"
    )

    print(
        f"Nombre de sources après anonymisation : "
        f"{len(get_sources(documents))}"
    )

    save_anonymized_corpus(
        documents
    )

    print(
        "✓ Corpus anonymisé sauvegardé."
    )

    # ========================================================
    # 3. SPLIT
    # ========================================================

    t2 = time.time()

    print("\n========================================")
    print("3. CHUNKING")
    print("========================================")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100
    )

    chunks = text_splitter.split_documents(
        documents
    )

    # --------------------------------------------------------
    # Supprimer les chunks vides
    # --------------------------------------------------------

    chunks = [
        chunk
        for chunk in chunks
        if chunk.page_content.strip()
    ]

    print(
        f"Split terminé : "
        f"{len(chunks)} chunks "
        f"({time.time() - t2:.1f}s)"
    )

    sources_chunks = get_sources(
        chunks
    )

    print(
        f"Nombre de sources après split : "
        f"{len(sources_chunks)}"
    )

    # --------------------------------------------------------
    # Vérification
    # --------------------------------------------------------

    sources_documents = get_sources(
        documents
    )

    sources_sans_chunks = (
        sources_documents
        - sources_chunks
    )

    if sources_sans_chunks:

        print(
            "\n⚠️ SOURCES SANS CHUNKS :"
        )

        for source in sorted(
            sources_sans_chunks
        ):

            print(
                f" - {source}"
            )

        print(
            f"\nNombre de sources sans chunks : "
            f"{len(sources_sans_chunks)}"
        )

    else:

        print(
            "\n✓ Toutes les sources possèdent "
            "au moins un chunk."
        )

    # ========================================================
    # 4. EMBEDDINGS
    # ========================================================

    t3 = time.time()

    print("\n========================================")
    print("4. EMBEDDINGS")
    print("========================================")

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )

    print(
        f"Modèle d'embedding chargé "
        f"({time.time() - t3:.1f}s)"
    )

    # ========================================================
    # 5. FAISS
    # ========================================================

    t4 = time.time()

    print("\n========================================")
    print("5. INDEXATION FAISS")
    print("========================================")

    if not chunks:

        raise RuntimeError(
            "Aucun chunk disponible pour FAISS."
        )

    vector_store = FAISS.from_documents(
        chunks,
        embeddings
    )

    print(
        f"Indexation FAISS terminée "
        f"({time.time() - t4:.1f}s)"
    )

    # ========================================================
    # 6. VÉRIFICATION FAISS
    # ========================================================

    faiss_sources = get_sources(
        vector_store.docstore._dict.values()
    )

    print("\n========================================")
    print("6. VÉRIFICATION FAISS")
    print("========================================")

    print(
        f"Chunks : "
        f"{len(chunks)}"
    )

    print(
        f"Documents FAISS : "
        f"{len(vector_store.docstore._dict)}"
    )

    print(
        f"Sources dans FAISS : "
        f"{len(faiss_sources)}"
    )

    sources_faiss_manquantes = (
        sources_documents
        - faiss_sources
    )

    if sources_faiss_manquantes:

        print(
            "\n⚠️ SOURCES ABSENTES DE FAISS :"
        )

        for source in sorted(
            sources_faiss_manquantes
        ):

            print(
                f" - {source}"
            )

    else:

        print(
            "\n✓ Toutes les sources sont présentes "
            "dans FAISS."
        )

    print(
        "========================================"
    )

    # ========================================================
    # 7. SAUVEGARDE FAISS
    # ========================================================

    vector_store.save_local(
        VECTOR_STORE_DIR
    )

    print(
        f"\n✓ Base FAISS sauvegardée dans : "
        f"{VECTOR_STORE_DIR}"
    )

    print(
        f"✓ Temps total : "
        f"{time.time() - t0:.1f}s"
    )

    # ========================================================
    # RÉSUMÉ FINAL
    # ========================================================

    print("\n========================================")
    print("RÉSUMÉ FINAL")
    print("========================================")

    print(
        f"Sources chargées : "
        f"{len(sources_documents)}"
    )

    print(
        f"Chunks créés : "
        f"{len(chunks)}"
    )

    print(
        f"Sources FAISS : "
        f"{len(faiss_sources)}"
    )

    print(
        f"Pages OCR réussies : "
        f"{stats['pages_ocr_success']}"
    )

    print(
        f"Pages OCR échouées : "
        f"{stats['pages_ocr_failed']}"
    )

    if stats["pages_ocr_failed"] == 0:

        print(
            "\n🎉 OCR terminé sans erreur."
        )

    else:

        print(
            "\n⚠️ Il reste des erreurs OCR."
        )

    print(
        "========================================")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    build_vector_store()