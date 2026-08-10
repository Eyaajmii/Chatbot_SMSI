from collections import Counter
import streamlit as st
import sys
import os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(project_root)

from src.QnA_engine import get_answer
from src.utils import log_interaction

st.set_page_config(page_title="Chatbot SMSI - Chat", page_icon="💬", layout="wide")

st.title("🛡️ Assistant Documentaire SMSI")
st.markdown(
    "Posez vos questions sur la base documentaire de sécurité (ISO 27001, politiques, procédures)."
)

query = st.text_input("Votre question")

if st.button("Rechercher"):
    if query:
        with st.spinner("Recherche dans les documents autorisés..."):
            answer, sources = get_answer(query)

            st.subheader("Réponse :")
            st.write(answer)

            st.subheader("Sources utilisées :")
            source_names = []

            for doc in sources:

                src_path = doc.metadata.get("source", "Inconnu")

                src_name = os.path.basename(src_path)

                source_names.append(src_name)

            # Compter les passages par document
            source_counts = Counter(source_names)

            # Affichage sans doublons
            for i, (src_name, count) in enumerate(source_counts.items()):

                st.info(f"📄 {src_name} ({count} passages utilisés)")

                # retrouver le chemin réel du fichier
                src_path = None

                for doc in sources:

                    if os.path.basename(doc.metadata.get("source", "")) == src_name:

                        src_path = doc.metadata.get("source")
                        break

                if os.path.exists(src_path):

                    with open(src_path, "rb") as file:

                        st.download_button(
                            label=f"⬇️ Télécharger {src_name}",
                            data=file,
                            file_name=src_name,
                            key=f"download_{i}",
                        )
            log_interaction(query, answer, str(source_names))
    else:
        st.warning("Veuillez saisir une question.")
