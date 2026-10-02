import api from "./axios";

export const login = (data) => api.post("api/token/", data);
export const refreshToken = (data) => api.post("api/token/refresh/", data);
export const verifyToken = (data) => api.post("api/token/verify/", data);

export const saveTokens = ({ access, refresh }) => {
    localStorage.setItem("access_token", access);
    localStorage.setItem("refresh_token", refresh);
};

export const logout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
};