import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import Field, { describe, inputCls } from "../Components/Field.jsx";
import PasswordInput from "../Components/PasswordInput.jsx";
import SubmitButton from "../Components/SubmitButton.jsx";

import { createUser } from "../api/users.js";

export default function SingUp() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    confirm: "",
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

    if (form.name.trim().length < 2) {
      validationErrors.name = "Enter your name (2 characters minimum).";
    }

    if (!/^\S+@\S+\.\S+$/.test(form.email)) {
      validationErrors.email =
        "Enter a valid email, like you@example.com.";
    }

    if (form.password.length < 8) {
      validationErrors.password =
        "Use at least 8 characters.";
    }

    if (form.confirm !== form.password) {
      validationErrors.confirm =
        "Passwords don't match.";
    }

    setErrors(validationErrors);

    if (Object.keys(validationErrors).length > 0) {
      return;
    }

    setBusy(true);

    try {
      const response = await createUser({
        username: form.name.trim(),
        email: form.email,
        password: form.password,
      });

      console.log("User created:", response.data);

      // Après création du compte
      navigate("/");
    } catch (error) {
      console.error(error);

      const data = error.response?.data;

      if (data) {
        setErrors({
          name: data.username?.[0] || undefined,
          email: data.email?.[0] || undefined,
          password: data.password?.[0] || undefined,
          general: data.detail || "Unable to create the account.",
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
          Create your account
        </h1>

        <p className="mt-2 text-sm text-white/60">
          It takes less than a minute.
        </p>

        <form
          onSubmit={submit}
          noValidate
          className="mt-8 space-y-5"
        >

          {/* Name */}
          <Field
            id="name"
            label="Name"
            error={errors.name}
          >
            <input
              {...describe("name", errors.name)}
              className={inputCls}
              autoComplete="name"
              placeholder="Your Name"
              value={form.name}
              onChange={set("name")}
            />
          </Field>

          {/* Email */}
          <Field
            id="email"
            label="Email"
            error={errors.email}
          >
            <input
              {...describe("email", errors.email)}
              type="email"
              className={inputCls}
              autoComplete="email"
              placeholder="you@example.com"
              value={form.email}
              onChange={set("email")}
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
              autoComplete="new-password"
              placeholder="8 characters minimum"
              value={form.password}
              onChange={set("password")}
            />
          </Field>

          {/* Confirm password */}
          <Field
            id="confirm"
            label="Confirm password"
            error={errors.confirm}
          >
            <PasswordInput
              id="confirm"
              error={errors.confirm}
              autoComplete="new-password"
              placeholder="Repeat your password"
              value={form.confirm}
              onChange={set("confirm")}
            />
          </Field>

          {/* General API error */}
          {errors.general && (
            <p className="text-sm text-[#FF8FA3]">
              {errors.general}
            </p>
          )}

          <SubmitButton busy={busy}>
            Create account
          </SubmitButton>
        </form>

        <p className="mt-6 text-center text-sm text-white/60">
          Already have an account?{" "}

          <Link
            to="/"
            className="font-semibold text-sky-400 underline-offset-4 hover:underline"
          >
            Log in
          </Link>
        </p>
      </div>
    </main>
  );
}

