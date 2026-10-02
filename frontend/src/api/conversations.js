import api from "./axios";

export const getConversations = (params) => api.get("conversations/", { params });