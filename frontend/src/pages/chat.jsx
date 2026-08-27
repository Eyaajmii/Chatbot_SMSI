import { useState, useEffect, useRef } from "react";
import { useNavigate, useParams } from "react-router-dom";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { postMessage, getMessages } from "../services/chat";
import { createConversation } from "../services/conversations";
import "../components/css/chat.css";

const PALETTE = ["c1", "c2", "c3", "c4", "c5"];

function surlignerExtrait(texte, requete) {
  if (!requete?.trim()) return texte;
  const mots = requete
    .trim()
    .split(/\s+/)
    .filter((m) => m.length > 3);
  if (mots.length === 0) return texte;
  const regex = new RegExp(`(${mots.join("|")})`, "gi");
  const parts = texte.split(regex);
  return parts.map((part, i) =>
    mots.some((m) => m.toLowerCase() === part.toLowerCase()) ? (
      <mark key={i}>{part}</mark>
    ) : (
      part
    )
  );
}

export default function Chat() {
  const { conversationId } = useParams();
  const [messages, setMessages] = useState([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);
  const navigate = useNavigate();
  const creationEnCours = useRef(false);

  useEffect(() => {
    if (!conversationId) {
      creerConversationAutomatiquement();
    } else {
      chargerMessages();
    }
  }, [conversationId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function chargerMessages() {
    const res = await getMessages(conversationId);
    setMessages(res.data);
  }

  async function creerConversationAutomatiquement() {
    if (creationEnCours.current) return;
    creationEnCours.current = true;
    try {
      const res = await createConversation();
      navigate(`/chat/${res.data.id}`, { replace: true });
    } catch (err) {
      console.error("Erreur création conversation :", err);
      creationEnCours.current = false;
    }
  }

  async function handleSend(e) {
    e.preventDefault();
    if (!query.trim() || !conversationId) return;

    const question = query.trim();
    setMessages((prev) => [...prev, { role: "user", contenu: question }]);
    setQuery("");
    setLoading(true);

    try {
      const res = await postMessage(conversationId, question);
      setMessages((prev) => [
        ...prev,
        {
          role: "chatbot",
          contenu: res.data.answer,
          sources: res.data.sources,
          requete: question,
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: "chatbot",
          contenu: "Erreur lors de la génération de la réponse.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  if (!conversationId) {
    return (
      <div className="chat-empty">
        <div className="chat-empty-frame">
          <span className="corner tl" />
          <span className="corner br" />
          <p className="chat-empty-eyebrow">En attente</p>
          <p className="chat-empty-title">
            Sélectionnez ou créez une conversation.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="chat-page">
      <header className="chat-header">
        <p className="chat-eyebrow">Assistant documentaire</p>
        <h1>Chatbot SMSI</h1>
      </header>

      <div className="messages">
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            {msg.role === "chatbot" ? (
              <div className="message-markdown">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {(msg.contenu || "").replace(/<br\s*\/?>/gi, " ")}
                </ReactMarkdown>
              </div>
            ) : (
              <p>{msg.contenu}</p>
            )}

            {msg.sources?.length > 0 && (
              <div className="sources-panel">
                <p className="sources-title">
                  Extraits utilisés pour cette réponse
                </p>
                <div className="sources-grid">
                  {msg.sources.map((source, idx) => {
                    const couleur = PALETTE[idx % PALETTE.length];
                    return (
                      <details
                        key={source.nom}
                        className={`source-card src-${couleur}`}
                      >
                        <summary>
                          <span className="source-icon">📄</span>
                          <span className="source-name">{source.nom}</span>
                          <span className="source-count">
                            {source.extraits.length}
                          </span>
                        </summary>
                        <div className="source-excerpts">
                          {source.extraits.map((ex, idx2) => (
                            <div key={idx2} className="source-excerpt">
                              <p>{surlignerExtrait(ex.texte, msg.requete)}</p>
                              {ex.page != null && (
                                <span className="source-excerpt-page">
                                  Page {ex.page}
                                </span>
                              )}
                            </div>
                          ))}
                        </div>
                      </details>
                    );
                  })}
                </div>
              </div>
            )}
          </div>
        ))}
        {loading && (
          <p className="loading">Recherche dans les documents autorisés…</p>
        )}
        <div ref={bottomRef} />
      </div>

      <form className="chat-input" onSubmit={handleSend}>
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Posez votre question sur le SMSI…"
        />
        <button type="submit" disabled={loading}>
          Envoyer
        </button>
      </form>
    </div>
  );
}
