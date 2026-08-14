import api from "../api";

export const postMessage = (conversation_id, query) =>
  api.post("/chat", { conversation_id, query });

export const getMessages = (conversationId) =>
  api.get(`/chat/${conversationId}/messages`);
