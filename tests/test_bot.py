from src.QnA_engine import get_answer
def main():
    print("=" * 60)
    print("       TEST DU CHATBOT RAG - SMSI")
    print("=" * 60)
    print("Écrivez votre question.")
    print("Tapez 'exit' ou 'quit' pour quitter.")
    print()
    while True:
        question = input("Vous : ").strip()
        if question.lower() in ["exit", "quit"]:
            print("Test terminé.")
            break
        if not question:
            print("Veuillez saisir une question.")
            continue
        try:
            reponse, sources = get_answer(question)
            print("\nChatbot :", reponse)
            if sources:
                print("\nSources :")
                sources_uniques = sorted(
                    set(doc.metadata.get("source", "inconnu") for doc in sources)
                )
                for source in sources_uniques:
                    print("-", source)
            else:
                print("\nSources : aucune")
        except Exception as e:
            print("\nErreur :", e)
        print("\n" + "-" * 60)
if __name__ == "__main__":
    main()