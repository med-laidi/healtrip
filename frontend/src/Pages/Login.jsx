
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import Field, { describe, inputCls } from "../Components/Field.jsx";
import PasswordInput from "../Components/PasswordInput.jsx";
import SubmitButton from "../Components/SubmitButton.jsx";

import { login } from "../api/auth.js";

export default function Login() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    username: "",
    password: "",
  });

  const [errors, setErrors] = useState({});
  const [busy, setBusy] = useState(false);

  const set = (key) => (e) => {
    setForm((prev) => ({
      ...prev,
      [key]: e.target.value,
    }));
  };

  const submit = async (ev) => {
    ev.preventDefault();

    const validationErrors = {};

    if (!form.username.trim()) {
      validationErrors.username = "Enter your username.";
    }

    if (!form.password) {
      validationErrors.password = "Enter your password.";
    }

    setErrors(validationErrors);

    if (Object.keys(validationErrors).length > 0) {
      return;
    }

    setBusy(true);

    try {
      const response = await login({
        username: form.username,
        password: form.password,
      });

      const { access, refresh } = response.data;

      // Sauvegarder les tokens JWT
      localStorage.setItem("access_token", access);
      localStorage.setItem("refresh_token", refresh);

      console.log("Login successful");

      // Aller vers la page Home
      navigate("/home");
    } catch (error) {
      console.error("Login error:", error);

      const data = error.response?.data;

      if (data?.detail) {
        setErrors({
          general: "Username or password is incorrect.",
        });
      } else {
        setErrors({
          general: "Unable to connect to the server.",
        });
      }
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-[#0f0d1a] px-4">
      <div className="w-full max-w-md rounded-2xl bg-[#1a172b] p-8 shadow-xl ring-1 ring-white/10">

        <h1 className="font-display text-3xl font-bold tracking-tight text-white">
          Welcome back
        </h1>

        <p className="mt-2 text-sm text-white/60">
          Log in to your account
        </p>

        <form
          onSubmit={submit}
          noValidate
          className="mt-8 space-y-5"
        >

          {/* Username */}
          <Field
            id="username"
            label="Username"
            error={errors.username}
          >
            <input
              {...describe("username", errors.username)}
              type="text"
              className={inputCls}
              autoComplete="username"
              placeholder="Your username"
              value={form.username}
              onChange={set("username")}
            />
          </Field>

          {/* Password */}
          <Field
            id="password"
            label="Password"
            error={errors.password}
          >
            <PasswordInput
              id="password"
              error={errors.password}
              autoComplete="current-password"
              placeholder="••••••••"
              value={form.password}
              onChange={set("password")}
            />
          </Field>

          {/* General error */}
          {errors.general && (
            <p className="text-sm text-[#FF8FA3]">
              {errors.general}
            </p>
          )}

          {/* Submit */}
          <SubmitButton busy={busy}>
            Log in
          </SubmitButton>
        </form>

        <p className="mt-6 text-center text-sm text-white/60">
          Don’t have an account?{" "}

          <Link
            to="/signup"
            className="font-semibold text-sky-400 underline-offset-4 hover:underline"
          >
            Create one
          </Link>
        </p>
      </div>
    </main>
  );
}

