import { useState, useEffect } from "react";
import {
  getDocuments,
  getDocumentPreview,
  deleteDocument,
} from "../services/documents";

import "../components/css/alldocs.css";

export default function AllDocs() {
  const [documents, setDocuments] = useState([]);
  const [docOuvertId, setDocOuvertId] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [filtreGroupe, setFiltreGroupe] = useState("TOUS");
  const [recherche, setRecherche] = useState("");
  useEffect(() => {
    chargerDocuments();
  }, []);

  async function chargerDocuments() {
    try {
      setLoading(true);

      const res = await getDocuments();

      setDocuments(res.data);
    } catch (err) {
      console.error("Erreur chargement documents :", err);
    } finally {
      setLoading(false);
    }
  }

  async function ouvrirDocument(id) {
    try {
      setDocOuvertId(id);

      const res = await getDocumentPreview(id);

      const contentType = res.headers["content-type"] || "";

      if (typeof res.data === "string" || contentType.includes("pdf")) {
        setPreview({
          type: "pdf",
        });
      } else {
        setPreview({
          type: "text",
          content: res.data.contenu,
        });
      }
    } catch (err) {
      console.error("Erreur aperçu document :", err);

      setPreview(null);
    }
  }

  function fermerApercu() {
    setDocOuvertId(null);
    setPreview(null);
  }
  async function supprimerDocument(id, nomFichier) {
    const confirmation = window.confirm(
      `Voulez-vous vraiment supprimer le document "${nomFichier}" ?`
    );

    if (!confirmation) return;

    try {
      await deleteDocument(id);
      if (docOuvertId === id) {
        fermerApercu();
      }
      setDocuments((prevDocuments) =>
        prevDocuments.filter((doc) => doc.id !== id)
      );
    } catch (err) {
      console.error("Erreur lors de la suppression du document :", err);

      alert("Impossible de supprimer le document.");
    }
  }
  function getExtension(filename) {
    if (!filename) return "DOC";

    const parts = filename.split(".");

    return parts.length > 1 ? parts.pop().toUpperCase() : "DOC";
  }

  function getIcon(filename) {
    const extension = getExtension(filename);

    if (extension === "PDF") return "PDF";

    if (["DOC", "DOCX"].includes(extension)) {
      return "DOC";
    }

    if (["TXT"].includes(extension)) {
      return "TXT";
    }

    return "DOC";
  }
  function getGroupe(nomFichier) {
    if (!nomFichier) return "COMAR";

    const nom = nomFichier.toLowerCase();

    if (nom.includes("hayett")) {
      return "HAYETT";
    }
    return "COMAR";
  }

  const documentsAvecGroupe = documents.map((doc) => ({
    ...doc,
    groupe: getGroupe(doc.nom_fichier),
  }));

  const nbComar = documentsAvecGroupe.filter(
    (d) => d.groupe === "COMAR"
  ).length;
  const nbHayett = documentsAvecGroupe.filter(
    (d) => d.groupe === "HAYETT"
  ).length;

  const documentsFiltres = documentsAvecGroupe.filter((doc) => {
    const correspondGroupe =
      filtreGroupe === "TOUS" || doc.groupe === filtreGroupe;

    const correspondRecherche =
      recherche.trim() === "" ||
      doc.nom_fichier.toLowerCase().includes(recherche.trim().toLowerCase());

    return correspondGroupe && correspondRecherche;
  });
  const docOuvert = documents.find((d) => d.id === docOuvertId);

  return (
    <div className="docs-page">
      {/* =================================================
          HEADER
          ================================================= */}

      <header className="docs-header">
        <div className="docs-header-content">
          <div className="docs-title-area">
            <div className="docs-title-icon">
              <svg viewBox="0 0 24 24" width="24" height="24" fill="none">
                <path
                  d="M6 3h8l4 4v14H6V3Z"
                  stroke="currentColor"
                  strokeWidth="1.7"
                  strokeLinejoin="round"
                />

                <path
                  d="M14 3v5h5"
                  stroke="currentColor"
                  strokeWidth="1.7"
                  strokeLinejoin="round"
                />

                <path
                  d="M9 13h6M9 17h6"
                  stroke="currentColor"
                  strokeWidth="1.7"
                  strokeLinecap="round"
                />
              </svg>
            </div>

            <div>
              <p className="docs-eyebrow">Administration</p>

              <h1>Documents SMSI</h1>

              <p className="docs-description">
                Consultez les documents disponibles dans le corpus documentaire.
              </p>
            </div>
          </div>

          <div className="docs-counter">
            <strong>{documents.length}</strong>

            <span>{documents.length <= 1 ? "document" : "documents"}</span>
          </div>
        </div>
      </header>

      {/* =================================================
          CONTENU
          ================================================= */}

      <main className="docs-content">
        {loading ? (
          <div className="docs-state">
            <div className="loading-spinner" />

            <p>Chargement des documents...</p>
          </div>
        ) : documents.length === 0 ? (
          <div className="docs-state empty">
            <div className="empty-icon">
              <svg viewBox="0 0 24 24" width="30" height="30" fill="none">
                <path
                  d="M6 3h8l4 4v14H6V3Z"
                  stroke="currentColor"
                  strokeWidth="1.6"
                />

                <path d="M14 3v5h5" stroke="currentColor" strokeWidth="1.6" />
              </svg>
            </div>

            <h2>Aucun document</h2>

            <p>
              Aucun document n'est actuellement disponible dans le corpus SMSI.
            </p>
          </div>
        ) : (
          <>
            <div className="docs-toolbar">
              <div>
                <span className="toolbar-title">Corpus documentaire</span>

                <span className="toolbar-count">
                  {documentsFiltres.length} fichier(s)
                </span>
              </div>

              {/* Barre de recherche */}
              <div className="docs-search">
                <svg viewBox="0 0 24 24" width="16" height="16" fill="none">
                  <circle
                    cx="11"
                    cy="11"
                    r="7"
                    stroke="currentColor"
                    strokeWidth="1.8"
                  />
                  <path
                    d="M20 20l-3.5-3.5"
                    stroke="currentColor"
                    strokeWidth="1.8"
                    strokeLinecap="round"
                  />
                </svg>

                <input
                  type="text"
                  placeholder="Rechercher un document..."
                  value={recherche}
                  onChange={(e) => setRecherche(e.target.value)}
                />

                {recherche && (
                  <button
                    className="search-clear"
                    onClick={() => setRecherche("")}
                    title="Effacer"
                  >
                    ×
                  </button>
                )}
              </div>

              {/* Filtres par groupe */}
              <div className="groupe-filtres">
                <button
                  className={`btn-filtre ${
                    filtreGroupe === "TOUS" ? "actif" : ""
                  }`}
                  onClick={() => setFiltreGroupe("TOUS")}
                >
                  Tous ({documents.length})
                </button>

                <button
                  className={`btn-filtre groupe-comar ${
                    filtreGroupe === "COMAR" ? "actif" : ""
                  }`}
                  onClick={() => setFiltreGroupe("COMAR")}
                >
                  COMAR ({nbComar})
                </button>

                <button
                  className={`btn-filtre groupe-hayett ${
                    filtreGroupe === "HAYETT" ? "actif" : ""
                  }`}
                  onClick={() => setFiltreGroupe("HAYETT")}
                >
                  Hayett ({nbHayett})
                </button>
              </div>
            </div>
            {documentsFiltres.length === 0 ? (
              <div className="docs-state empty">
                <div className="empty-icon">
                  <svg viewBox="0 0 24 24" width="30" height="30" fill="none">
                    <circle
                      cx="11"
                      cy="11"
                      r="7"
                      stroke="currentColor"
                      strokeWidth="1.6"
                    />
                    <path
                      d="M20 20l-3.5-3.5"
                      stroke="currentColor"
                      strokeWidth="1.6"
                      strokeLinecap="round"
                    />
                  </svg>
                </div>
                <h2>Aucun résultat</h2>
                <p>Aucun document ne correspond à votre recherche.</p>
              </div>
            ) : (
              <div className="docs-grid">
                {documentsFiltres.map((doc) => {
                  const extension = getExtension(doc.nom_fichier);

                  return (
                    <article key={doc.id} className="doc-card">
                      {/* Icône document */}

                      <div className="doc-card-top">
                        <div
                          className={`file-icon file-${extension.toLowerCase()}`}
                        >
                          <span>{getIcon(doc.nom_fichier)}</span>
                        </div>

                        <span
                          className={`badge-groupe badge-${doc.groupe.toLowerCase()}`}
                        >
                          {doc.groupe}
                        </span>
                      </div>

                      {/* Informations */}

                      <div className="doc-info">
                        <h2 title={doc.nom_fichier}>{doc.nom_fichier}</h2>

                        <div className="doc-meta">
                          <span>
                            <svg
                              viewBox="0 0 24 24"
                              width="14"
                              height="14"
                              fill="none"
                            >
                              <circle
                                cx="12"
                                cy="12"
                                r="9"
                                stroke="currentColor"
                                strokeWidth="1.6"
                              />

                              <path
                                d="M12 7v5l3 2"
                                stroke="currentColor"
                                strokeWidth="1.6"
                                strokeLinecap="round"
                              />
                            </svg>

                            {doc.date_ajout
                              ? new Date(doc.date_ajout).toLocaleDateString(
                                  "fr-FR"
                                )
                              : "Date inconnue"}
                          </span>
                        </div>
                      </div>

                      <div className="doc-actions">
                        <button
                          className="btn-preview"
                          onClick={() => ouvrirDocument(doc.id)}
                        >
                          <svg
                            viewBox="0 0 24 24"
                            width="16"
                            height="16"
                            fill="none"
                          >
                            <path
                              d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12Z"
                              stroke="currentColor"
                              strokeWidth="1.7"
                              strokeLinejoin="round"
                            />

                            <circle
                              cx="12"
                              cy="12"
                              r="2.5"
                              stroke="currentColor"
                              strokeWidth="1.7"
                            />
                          </svg>
                          Aperçu
                        </button>

                        <button
                          className="btn-delete"
                          onClick={() =>
                            supprimerDocument(doc.id, doc.nom_fichier)
                          }
                          title="Supprimer le document"
                        >
                          <svg
                            viewBox="0 0 24 24"
                            width="16"
                            height="16"
                            fill="none"
                          >
                            <path
                              d="M3 6h18"
                              stroke="currentColor"
                              strokeWidth="1.8"
                              strokeLinecap="round"
                            />

                            <path
                              d="M8 6V4h8v2"
                              stroke="currentColor"
                              strokeWidth="1.8"
                              strokeLinejoin="round"
                            />

                            <path
                              d="M6 6l1 14h10l1-14"
                              stroke="currentColor"
                              strokeWidth="1.8"
                              strokeLinejoin="round"
                            />

                            <path
                              d="M10 10v6M14 10v6"
                              stroke="currentColor"
                              strokeWidth="1.8"
                              strokeLinecap="round"
                            />
                          </svg>
                          Supprimer
                        </button>
                      </div>
                    </article>
                  );
                })}
              </div>
            )}
          </>
        )}
      </main>
      {docOuvert && preview && (
        <div className="preview-overlay" onClick={fermerApercu}>
          <div className="preview-modal" onClick={(e) => e.stopPropagation()}>
            <header className="preview-header">
              <div className="preview-title">
                <div className="preview-file-icon">
                  {getExtension(docOuvert.nom_fichier)}
                </div>

                <div>
                  <p>Aperçu du document</p>

                  <h2>{docOuvert.nom_fichier}</h2>
                </div>
              </div>

              <button
                className="preview-close"
                onClick={fermerApercu}
                title="Fermer"
              >
                ×
              </button>
            </header>

            <div className="preview-content">
              {preview.type === "pdf" ? (
                <iframe
                  src={`http://localhost:8000/documents/${docOuvertId}/preview`}
                  title="Aperçu PDF"
                />
              ) : (
                <textarea
                  readOnly
                  value={preview.content}
                  className="text-preview"
                />
              )}
            </div>

            <footer className="preview-footer">
              <span>Document du corpus SMSI</span>

              <button className="btn-close-preview" onClick={fermerApercu}>
                Fermer
              </button>
            </footer>
          </div>
        </div>
      )}
    </div>
  );
}
