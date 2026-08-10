import os
import PyPDF2
from docx import Document


def load_document(file_path):
    extension = os.path.splitext(file_path)[1].lower()
    if extension == ".pdf":
        return load_pdf(file_path)
    elif extension == ".docx":
        return load_docx(file_path)
    elif extension == ".txt":
        return load_txt(file_path)
    else:
        raise Exception(
            "Format non supporté"
        )

def load_pdf(path):

    reader = PyPDF2.PdfReader(path)

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text
def load_docx(path):

    doc = Document(path)

    text = ""

    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"


    return text

def load_txt(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        return file.read()
    
def split_text(text):
    chunk_size = 1000
    overlap = 100

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunks.append(
            text[start:end]
        )

        start += chunk_size - overlap


    return chunks