import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  getConversations,
  createConversation,
  deleteConversationIfEmpty,
} from "../../services/conversations";
import { logout, getCurrentUser } from "../../services/auth";
import { grouperParDate } from "../groupByDate";
import {
  IconChevronLeft,
  IconChevronRight,
  IconPlus,
  IconFolder,
  IconChart,
  IconFilePlus,
  IconSettings,
  IconLogout,
} from "./icons";
import "./sidebar.css";

export default function Sidebar() {
  const [conversations, setConversations] = useState([]);
  const [isCollapsed, setIsCollapsed] = useState(false);

  const navigate = useNavigate();
  const { conversationId } = useParams();
  const user = getCurrentUser();

  useEffect(() => {
    chargerConversations();
  }, []);
  useEffect(() => {
    if (isCollapsed){
      document.body.classList.add("sidebar-is-collapsed");
    }else{
      document.body.classList.remove("sidebar-is-collapsed");
    }
  }, [(isCollapsed)]);

  async function chargerConversations() {
    try {
      const res = await getConversations();
      setConversations(res.data);
    } catch (err) {
      console.error("Erreur chargement conversations :", err);
    }
  }

  async function handleNouvelleConversation() {
    try {
      if (conversationId) {
        await deleteConversationIfEmpty(conversationId);
      }
      const res = await createConversation();
      await chargerConversations();
      navigate(`/chat/${res.data.id}`);
    } catch (err) {
      console.error("Erreur création conversation :", err);
    }
  }

  async function handleDeconnexion() {
    try {
      await logout();
    } catch (err) {
      console.error("Erreur déconnexion :", err);
    } finally {
      window.location.href = "/login";
    }
  }

  function handleOuvrirConversation(id) {
    navigate(`/chat/${id}`);
  }

  const groupes = grouperParDate(conversations);
  const initiales = (user?.nom_utilisateur || "?").slice(0, 2).toUpperCase();
  const isAdmin = user?.role?.toLowerCase() === "administrateur";

  return (
    <aside className={`sidebar ${isCollapsed ? "sidebar-collapsed" : ""}`}>
      <div className="sidebar-header">
        {!isCollapsed && (
          <div className="sidebar-brand">
            <div className="brand-logo">
              <img src="/images/logo_comar.png" alt="COMAR HAYETT Assurances" />
            </div>
            <div className="brand-content">
              <h1 className="brand-title">SMSI Chatbot</h1>
              <p className="brand-sub">Sécurité des Systèmes d'Information</p>
            </div>
          </div>
        )}

        {isCollapsed && (
          <div className="collapsed-logo">
            <img src="/images/logo_comar.png" alt="COMAR" />
          </div>
        )}

        <button
          className="sidebar-toggle"
          onClick={() => setIsCollapsed(!isCollapsed)}
          title={
            isCollapsed
              ? "Ouvrir la barre latérale"
              : "Fermer la barre latérale"
          }
        >
          {isCollapsed ? <IconChevronRight /> : <IconChevronLeft />}
        </button>
      </div>

      {/* NOUVELLE CONVERSATION */}
      <button
        className="btn-new"
        onClick={handleNouvelleConversation}
        title={isCollapsed ? "Nouvelle conversation" : ""}
      >
        <span className="btn-new-icon">
          <IconPlus />
        </span>
        {!isCollapsed && <span>Nouvelle conversation</span>}
      </button>

      {/* CONVERSATIONS */}
      {/* CONVERSATIONS */}
      {!isCollapsed && (
        <nav className="sidebar-conversations">
          {Object.keys(groupes).length === 0 && (
            <p className="empty-hint">Aucune conversation pour l'instant.</p>
          )}

          {Object.entries(groupes).map(([cle, convs]) => (
            <div className="conv-group" key={cle}>
              <p className="conv-group-label">{cle}</p>

              {convs.map((conv) => {
                const actif = String(conversationId) === String(conv.id);

                return (
                  <button
                    key={conv.id}
                    className={`conv-item ${actif ? "is-active" : ""}`}
                    onClick={() => handleOuvrirConversation(conv.id)}
                  >
                    <span className={`conv-dot ${actif ? "is-active" : ""}`} />

                    <span className="conv-title">
                      {conv.titre || "Nouvelle conversation"}
                    </span>
                  </button>
                );
              })}
            </div>
          ))}
        </nav>
      )}

      {/* ADMINISTRATION */}
      {isAdmin && (
        <nav className="sidebar-admin">
          {!isCollapsed && (
            <div className="admin-title">
              <IconSettings />
              <span>Administration</span>
            </div>
          )}

          <button
            className="admin-link"
            onClick={() => navigate("/documents")}
            title={isCollapsed ? "Tous les documents" : ""}
          >
            <span className="admin-icon">
              <IconFolder />
            </span>
            {!isCollapsed && <span>Tous les documents</span>}
          </button>

          <button
            className="admin-link"
            onClick={() => navigate("/dashboard")}
            title={isCollapsed ? "Dashboard" : ""}
          >
            <span className="admin-icon">
              <IconChart />
            </span>
            {!isCollapsed && <span>Dashboard</span>}
          </button>

          <button
            className="admin-link"
            onClick={() => navigate("/documents/new")}
            title={isCollapsed ? "Nouveau document" : ""}
          >
            <span className="admin-icon">
              <IconFilePlus />
            </span>
            {!isCollapsed && <span>Nouveau document</span>}
          </button>
        </nav>
      )}

      {/* FOOTER */}
      <div className="sidebar-footer">
        <div className="avatar">{initiales}</div>

        {!isCollapsed && (
          <div className="footer-user">
            <strong>{user?.nom_utilisateur || "Invité"}</strong>
            <span className="footer-role">{user?.role || "Utilisateur"}</span>
          </div>
        )}

        <button
          className="btn-logout"
          title="Déconnexion"
          onClick={handleDeconnexion}
        >
          <IconLogout />
        </button>
      </div>
    </aside>
  );
}
