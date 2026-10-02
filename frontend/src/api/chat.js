import api from "./axios.js";

export const sendMessage = (message, discussionId = null) => {
  const data = {
    message,
  };

  if (discussionId !== null) {
    data.conversation = discussionId;
  }

  return api.post("post-chate/", data);
};