import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { listConversations, createConversation, deleteIfEmpty } from "../../services/conversation";
import { logout, getCurrentUser } from "../../services/auth";
import { grouperParDate } from "../groupByDate";
import "../layout/sidebar.css";

export default function Sidebar() {
  const [conversations, setConversations] = useState([]);
  const navigate = useNavigate();
  const { conversationId } = useParams();
  const user = getCurrentUser();

  useEffect(() => {
    chargerConversations();
  }, []);

  async function chargerConversations() {
    const res = await getConversations();
    setConversations(res.data);
  }
  
  async function handleNouvelleConversation() {
    await deleteConversationIfEmpty(conversationId);
    const res = await createConversation();
    await chargerConversations();
    navigate(`/chat/${res.data.id}`);
  }

  function handleOuvrirConversation(id) {
    navigate(`/chat/${id}`);
  }

  async function handleDeconnexion() {
    await deleteIfEmpty(conversationId);
    logout();
    navigate("/login");
  }

  const groupes = grouperParDate(conversations);

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h3>🛡️ SMSI Chatbot</h3>
        <p className="sidebar-caption">ISO 27001 · EBIOS RM</p>
      </div>

      <hr />

      <button className="btn-primary btn-block" onClick={handleNouvelleConversation}>
        ➕ Nouvelle conversation
      </button>

      <hr />

      <div className="sidebar-conversations">
        {Object.entries(groupes).map(([cle, convs]) => (
          <div key={cle}>
            <p className="sidebar-caption">{cle}</p>
            {convs.map((conv) => (
              <button
                key={conv.id}
                className={`btn-block ${String(conversationId) === String(conv.id) ? "btn-primary" : "btn-secondary"}`}
                onClick={() => handleOuvrirConversation(conv.id)}
              >
                💬 {conv.titre || "Nouvelle conversation"}
              </button>
            ))}
          </div>
        ))}
      </div>

      <hr />

      {user?.role === "Administrateur" && (
        <div className="sidebar-links">
          <a onClick={() => navigate("/documents")}>📚 Tous les documents</a>
          <a onClick={() => navigate("/dashboard")}>📊 Dashboard</a>
          <a onClick={() => navigate("/documents/new")}>➕ Nouveau document</a>
        </div>
      )}

      <hr />

      <div className="sidebar-footer">
        <div>
          <strong>{user?.nom_utilisateur}</strong>
          <p className="sidebar-caption">{user?.role}</p>
        </div>
        <button className="btn-icon" title="Déconnexion" onClick={handleDeconnexion}>
          🚪
        </button>
      </div>
    </aside>
  );
}