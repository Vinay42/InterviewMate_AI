"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";

export default function AuthForm({ mode }) {
  const isLogin = mode === "login";
  const { login, register } = useAuth();
  const router = useRouter();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      if (isLogin) {
        await login(form.email, form.password);
      } else {
        await register(form.name, form.email, form.password);
      }
      router.push("/dashboard");
    } catch (err) {
      setError(err.message || "Authentication failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={onSubmit} className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-6 space-y-4">
      <h1 className="text-2xl font-semibold text-white">{isLogin ? "Welcome back" : "Create account"}</h1>
      {!isLogin && (
        <input
          className="field"
          placeholder="Full name"
          value={form.name}
          onChange={(e) => setForm((p) => ({ ...p, name: e.target.value }))}
          required
        />
      )}
      <input
        type="email"
        className="field"
        placeholder="Email"
        value={form.email}
        onChange={(e) => setForm((p) => ({ ...p, email: e.target.value }))}
        required
      />
      <input
        type="password"
        className="field"
        placeholder="Password"
        value={form.password}
        onChange={(e) => setForm((p) => ({ ...p, password: e.target.value }))}
        required
      />
      {error && <p className="text-sm text-rose-300">{error}</p>}
      <button disabled={submitting} className="btn-primary w-full">
        {submitting ? "Please wait..." : isLogin ? "Login" : "Register"}
      </button>
    </form>
  );
}
