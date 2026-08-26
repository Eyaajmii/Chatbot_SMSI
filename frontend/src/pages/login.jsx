import { useState } from "react";
import { login } from "../services/auth";
import "../components/css/login.css";

export default function Login() {
  const [nom, setNom] = useState("");
  const [service, setService] = useState("");
  const [estAdmin, setEstAdmin] = useState(false);
  const [erreur, setErreur] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setErreur("");
    if (!nom.trim()) {
      setErreur("Le nom d'utilisateur est obligatoire.");
      return;
    }
    setLoading(true);
    try {
      const res = await login(nom.trim(), service || null, estAdmin);
      localStorage.setItem("token", res.data.token);
      localStorage.setItem(
        "user",
        JSON.stringify({
          user_id: res.data.user_id,
          nom_utilisateur: res.data.nom_utilisateur,
          role: res.data.role,
        })
      );
      window.location.href = "/chat";
    } catch {
      setErreur("Erreur de connexion. Réessayez.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-page">
      <div className="login-form-col">
        <form className="login-card" onSubmit={handleSubmit}>
          <h1>Chatbot SMSI</h1>
          <p className="login-card-eyebrow">Connexion</p>
          <div className="login-field">
            <label>Nom d'utilisateur</label>
            <input
              value={nom}
              onChange={(e) => setNom(e.target.value)}
              placeholder="nom d'utilisateur"
            />
          </div>
          <div className="login-field">
            <label>Service (optionnel)</label>
            <input
              value={service}
              onChange={(e) => setService(e.target.value)}
              placeholder="ex. RSSI"
            />
          </div>

          <label className="checkbox-line">
            <input
              type="checkbox"
              checked={estAdmin}
              onChange={(e) => setEstAdmin(e.target.checked)}
            />
            Se connecter en tant qu'administrateur
          </label>

          {erreur && <p className="error">{erreur}</p>}

          <button type="submit" disabled={loading}>
            {loading ? "Connexion..." : "Se connecter"}
          </button>
        </form>
      </div>
    </div>
  );
}
