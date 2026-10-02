import api from "./axios.js";

export const createUser = (data) => {
  return api.post("post-user/", data);
};

export const getCurrentUser = () => {
  return api.get("api/me/");
};