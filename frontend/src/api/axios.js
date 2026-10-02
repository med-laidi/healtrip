import axios from "axios";

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL, // ex: http://localhost:8000/
});

// Ajoute le token si présent
api.interceptors.request.use((config) => {
    const token = localStorage.getItem("access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
});

export default api;