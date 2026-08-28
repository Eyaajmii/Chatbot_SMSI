import api from "../api";

export const getDocuments = () => api.get("/documents");

export const getDocumentPreview = (id) => api.get(`/documents/${id}/preview`);

export const uploadDocument = (formData) =>
  api.post("/documents", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
export const deleteDocument = (id) =>api.delete(`/documents/${id}`);
