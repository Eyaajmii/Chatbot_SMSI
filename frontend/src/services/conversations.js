import api from "../api";

export const getConversations = () => api.get("/conversations");

export const createConversation = () => api.post("/conversations");

export const deleteConversationIfEmpty = (conversationId) =>
  api.delete(`/conversations/${conversationId}/if-empty`);
