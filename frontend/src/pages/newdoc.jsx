import { useRef, useState } from "react";
import { uploadDocument } from "../services/documents";
import "../components/css/newdoc.css";

export default function NewDoc() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);

  const fileInputRef = useRef(null);

  const formatsAcceptes = [".pdf", ".docx", ".txt"];

  function verifierFichier(selectedFile) {
    if (!selectedFile) return;

    const extension =
      "." +
      selectedFile.name
        .split(".")
        .pop()
        .toLowerCase();

    if (!formatsAcceptes.includes(extension)) {
      setMessage({
        type: "error",
        text: "Format non supporté. Veuillez sélectionner un fichier PDF, DOCX ou TXT.",
      });

      setFile(null);
      return;
    }

    setMessage(null);
    setFile(selectedFile);
  }

  function handleFileChange(e) {
    verifierFichier(e.target.files[0]);
  }

  function handleDrop(e) {
    e.preventDefault();

    const droppedFile =
      e.dataTransfer.files[0];

    verifierFichier(droppedFile);
  }

  function handleDragOver(e) {
    e.preventDefault();
  }

  function supprimerFichier() {
    setFile(null);
    setMessage(null);

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  }

  async function handleUpload() {
    if (!file) return;

    setLoading(true);
    setMessage(null);

    const formData = new FormData();

    formData.append("file", file);

    try {
      const res = await uploadDocument(formData);

      setMessage({
        type: "success",
        text: `Le document « ${res.data.nom_fichier} » a été ajouté et indexé avec succès.`,
      });

      setFile(null);

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }

    } catch (err) {

      console.error(
        "Erreur upload :",
        err
      );

      setMessage({
        type: "error",
        text: "Une erreur est survenue lors de l'ajout du document.",
      });

    } finally {
      setLoading(false);
    }
  }

  function getExtension(filename) {
    if (!filename) return "";

    return (
      "." +
      filename
        .split(".")
        .pop()
        .toUpperCase()
    );
  }

  return (
    <div className="newdoc-page">

      {/* =================================================
          HEADER
          ================================================= */}

      <header className="newdoc-header">

        <div className="newdoc-header-content">

          <div className="newdoc-title-area">

            <div className="newdoc-title-icon">

              <svg
                viewBox="0 0 24 24"
                width="24"
                height="24"
                fill="none"
              >
                <path
                  d="M12 16V4"
                  stroke="currentColor"
                  strokeWidth="1.8"
                  strokeLinecap="round"
                />

                <path
                  d="m7 9 5-5 5 5"
                  stroke="currentColor"
                  strokeWidth="1.8"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />

                <path
                  d="M5 14v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4"
                  stroke="currentColor"
                  strokeWidth="1.8"
                  strokeLinecap="round"
                />
              </svg>

            </div>

            <div>

              <p className="newdoc-eyebrow">
                Administration
              </p>

              <h1>
                Ajouter un document
              </h1>

              <p className="newdoc-description">
                Ajoutez un nouveau document à la
                base documentaire du SMSI.
              </p>

            </div>

          </div>

        </div>

      </header>


      {/* =================================================
          CONTENU
          ================================================= */}

      <main className="newdoc-content">

        <div className="upload-card">

          {/* =================================================
              CARD HEADER
              ================================================= */}

          <div className="upload-card-header">

            <div>

              <h2>
                Nouveau document
              </h2>

              <p>
                Le document sera automatiquement
                extrait, enregistré et indexé.
              </p>

            </div>

            <div className="security-badge">

              <svg
                viewBox="0 0 24 24"
                width="15"
                height="15"
                fill="none"
              >
                <path
                  d="M12 3 5 6v5c0 4.5 3 8 7 10 4-2 7-5.5 7-10V6l-7-3Z"
                  stroke="currentColor"
                  strokeWidth="1.6"
                  strokeLinejoin="round"
                />

                <path
                  d="m9 12 2 2 4-4"
                  stroke="currentColor"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />

              </svg>

              <span>
                Corpus SMSI
              </span>

            </div>

          </div>


          {/* =================================================
              DROP ZONE
              ================================================= */}

          {!file ? (

            <div
              className="upload-zone"
              onClick={() =>
                fileInputRef.current?.click()
              }
              onDrop={handleDrop}
              onDragOver={handleDragOver}
            >

              <div className="upload-icon">

                <svg
                  viewBox="0 0 24 24"
                  width="30"
                  height="30"
                  fill="none"
                >

                  <path
                    d="M12 16V4"
                    stroke="currentColor"
                    strokeWidth="1.6"
                    strokeLinecap="round"
                  />

                  <path
                    d="m7 9 5-5 5 5"
                    stroke="currentColor"
                    strokeWidth="1.6"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />

                  <path
                    d="M5 14v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4"
                    stroke="currentColor"
                    strokeWidth="1.6"
                    strokeLinecap="round"
                  />

                </svg>

              </div>

              <h3>
                Déposez votre document ici
              </h3>

              <p>
                ou cliquez pour parcourir vos fichiers
              </p>

              <div className="formats">

                <span>PDF</span>
                <span>DOCX</span>
                <span>TXT</span>

              </div>

              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.docx,.txt"
                onChange={handleFileChange}
                hidden
              />

            </div>

          ) : (

            /* =================================================
               FICHIER SELECTIONNE
               ================================================= */

            <div className="selected-file">

              <div className="selected-file-icon">

                <span>
                  {getExtension(file.name)}
                </span>

              </div>

              <div className="selected-file-info">

                <strong>
                  {file.name}
                </strong>

                <span>
                  {(file.size / 1024 / 1024).toFixed(2)}
                  {" MB"}
                </span>

              </div>

              <button
                className="remove-file"
                onClick={supprimerFichier}
                disabled={loading}
                title="Supprimer le fichier"
              >
                ×
              </button>

            </div>

          )}


          {/* =================================================
              MESSAGE
              ================================================= */}

          {message && (

            <div
              className={`upload-message ${
                message.type
              }`}
            >

              {message.type === "success" ? (

                <svg
                  viewBox="0 0 24 24"
                  width="18"
                  height="18"
                  fill="none"
                >
                  <circle
                    cx="12"
                    cy="12"
                    r="9"
                    stroke="currentColor"
                    strokeWidth="1.7"
                  />

                  <path
                    d="m8 12 2.5 2.5L16 9"
                    stroke="currentColor"
                    strokeWidth="1.7"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>

              ) : (

                <svg
                  viewBox="0 0 24 24"
                  width="18"
                  height="18"
                  fill="none"
                >
                  <circle
                    cx="12"
                    cy="12"
                    r="9"
                    stroke="currentColor"
                    strokeWidth="1.7"
                  />

                  <path
                    d="M12 8v5"
                    stroke="currentColor"
                    strokeWidth="1.7"
                    strokeLinecap="round"
                  />

                  <circle
                    cx="12"
                    cy="16"
                    r=".7"
                    fill="currentColor"
                  />
                </svg>

              )}

              <span>
                {message.text}
              </span>

            </div>

          )}


          {/* =================================================
              ACTION
              ================================================= */}

          <div className="upload-actions">

            <button
              className="btn-upload"
              onClick={handleUpload}
              disabled={!file || loading}
            >

              {loading ? (

                <>
                  <span className="button-spinner" />

                  Indexation en cours...
                </>

              ) : (

                <>
                  <svg
                    viewBox="0 0 24 24"
                    width="17"
                    height="17"
                    fill="none"
                  >
                    <path
                      d="M12 16V4"
                      stroke="currentColor"
                      strokeWidth="1.8"
                      strokeLinecap="round"
                    />

                    <path
                      d="m7 9 5-5 5 5"
                      stroke="currentColor"
                      strokeWidth="1.8"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />

                    <path
                      d="M5 14v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4"
                      stroke="currentColor"
                      strokeWidth="1.8"
                      strokeLinecap="round"
                    />

                  </svg>

                  Ajouter au corpus
                </>

              )}

            </button>

          </div>


          {/* =================================================
              INFO
              ================================================= */}

          <div className="upload-info">

            <div className="info-item">

              <span className="info-number">
                01
              </span>

              <div>
                <strong>
                  Sélection
                </strong>

                <p>
                  Choisissez un document SMSI.
                </p>
              </div>

            </div>


            <div className="info-line" />


            <div className="info-item">

              <span className="info-number">
                02
              </span>

              <div>
                <strong>
                  Extraction
                </strong>

                <p>
                  Le contenu est automatiquement extrait.
                </p>
              </div>

            </div>


            <div className="info-line" />


            <div className="info-item">

              <span className="info-number">
                03
              </span>

              <div>
                <strong>
                  Indexation
                </strong>

                <p>
                  Le document est ajouté au moteur RAG.
                </p>
              </div>

            </div>

          </div>

        </div>

      </main>

    </div>
  );
}