import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import {
  createBrowserRouter,
  RouterProvider,
  redirect,
} from "react-router-dom";

import "./index.css";

import Login from "./Pages/Login.jsx";
import SingUp from "./Pages/SingUp.jsx";
import Home from "./Pages/Home.jsx";

const guestOnly = () => {
  const token = localStorage.getItem("access_token");

  return token ? redirect("/home") : null;
};

const authOnly = () => {
  const token = localStorage.getItem("access_token");

  return token ? null : redirect("/");
};

const router = createBrowserRouter([
  {
    path: "/",
    element: <Login />,
    loader: guestOnly,
  },
  {
    path: "/signup",
    element: <SingUp />,
    loader: guestOnly,
  },
  {
    path: "/home",
    element: <Home />,
    loader: authOnly,
  },
]);

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <RouterProvider router={router} />
  </StrictMode>
);