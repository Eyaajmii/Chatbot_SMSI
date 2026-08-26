import { useState, useEffect } from "react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faComments,
  faCircleCheck,
  faTriangleExclamation,
  faFileLines,
  faChartSimple,
  faFolderOpen,
} from "@fortawesome/free-solid-svg-icons";
import { getDashboardStats } from "../services/dashboard";
import "../components/css/dashboard.css";

const PALETTE = ["c1", "c2", "c3", "c4", "c5"];

export default function Dashboard() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    getDashboardStats().then((res) => setStats(res.data));
  }, []);

  if (!stats) {
    return (
      <div className="dashboard-page">
        <div className="dashboard-loading">
          <FontAwesomeIcon icon={faChartSimple} spin />
          <span>Chargement du tableau de bord…</span>
        </div>
      </div>
    );
  }

  const maxNb = Math.max(...stats.themes_populaires.map((t) => t.nb), 1);

  return (
    <div className="dashboard-page">
      <header className="dashboard-header">
        <p className="dashboard-eyebrow">Pilotage & conformité</p>
        <h1>Dashboard SMSI</h1>
      </header>

      <div className="metrics">
        <div className="metric-card metric-blue">
          <div className="metric-icon"><FontAwesomeIcon icon={faComments} /></div>
          <div>
            <p className="metric-value">{stats.nombre_questions}</p>
            <p className="metric-label">Questions posées</p>
          </div>
        </div>

        <div className="metric-card metric-green">
          <div className="metric-icon"><FontAwesomeIcon icon={faCircleCheck} /></div>
          <div>
            <p className="metric-value">{stats.taux_reponses_sourcees}%</p>
            <p className="metric-label">Réponses sourcées</p>
          </div>
        </div>

        <div className="metric-card metric-amber">
          <div className="metric-icon"><FontAwesomeIcon icon={faTriangleExclamation} /></div>
          <div>
            <p className="metric-value">{stats.questions_sans_reponse_fiable}</p>
            <p className="metric-label">Sans réponse fiable</p>
          </div>
        </div>

        <div className="metric-card metric-purple">
          <div className="metric-icon"><FontAwesomeIcon icon={faFileLines} /></div>
          <div>
            <p className="metric-value">{stats.nombre_documents ?? "—"}</p>
            <p className="metric-label">Documents indexés</p>
          </div>
        </div>
      </div>

      <section className="dashboard-section">
        <h2><FontAwesomeIcon icon={faChartSimple} /> Thèmes les plus consultés</h2>

        {stats.themes_populaires.length === 0 ? (
          <div className="empty-state">
            <FontAwesomeIcon icon={faFolderOpen} />
            <p>Pas encore assez de données pour dégager des thèmes.</p>
          </div>
        ) : (
          <div className="bar-chart">
            {stats.themes_populaires.map((t, i) => {
              const couleur = PALETTE[i % PALETTE.length];
              return (
                <div key={t.theme} className="bar-row">
                  <span className="bar-label">{t.theme}</span>
                  <div className="bar-track">
                    <div
                      className={`bar-fill bar-${couleur}`}
                      style={{ width: `${(t.nb / maxNb) * 100}%` }}
                    />
                  </div>
                  <span className="bar-value">{t.nb}</span>
                </div>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}