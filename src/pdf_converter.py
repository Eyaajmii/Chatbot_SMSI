from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm


def _echapper_xml(texte: str) -> str:
    return (
        texte.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def convertir_texte_en_pdf(texte: str, destination_path: str) -> str:
    doc = SimpleDocTemplate(
        destination_path,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    story = []

    for paragraphe in texte.split("\n"):
        paragraphe = paragraphe.strip()
        if paragraphe:
            story.append(Paragraph(_echapper_xml(paragraphe), styles["Normal"]))
            story.append(Spacer(1, 0.3 * cm))

    if not story:
        # evite un PDF totalement vide qui ferait planter l'extraction ensuite
        story.append(Paragraph("(document vide)", styles["Normal"]))

    doc.build(story)
    return destination_path