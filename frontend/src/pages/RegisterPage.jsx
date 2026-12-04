import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import api from "../services/api";

const initial = {
  name: "",
  email: "",
  password: "",
  role: "USER",
  establishment_name: "",
  category: "",
  address: "",
  phone: "",
  opening_hours: "",
  description: "",
};

export default function RegisterPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState(initial);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  if (user) return <Navigate to="/feed" replace />;

  const update = (event) => setForm({ ...form, [event.target.name]: event.target.value });

  const submitForm = async (event) => {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await api.post("/api/auth/register", form);
      navigate("/login");
    } catch (err) {
      setError(err.response?.data?.message || "Não foi possível concluir o cadastro.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8">
      <section className="mx-auto w-full max-w-xl rounded-2xl border border-slate-100 bg-white p-5 shadow-sm sm:p-7">
        <div className="mb-5">
          <p className="text-sm font-bold uppercase tracking-[0.2em] text-amber-600">Guia do Bairro</p>
          <h1 className="mt-2 text-2xl font-bold text-slate-900">Criar conta</h1>
        </div>
        {error && <div role="alert" className="mb-4 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>}
        <form onSubmit={submitForm} className="space-y-5">
          <fieldset>
            <legend className="mb-2 text-sm font-bold text-slate-700">Como deseja participar?</legend>
            <div className="grid gap-3 sm:grid-cols-2">
              {[["USER", "Sou Morador", "Usuário comum"], ["MERCHANT", "Sou Comerciante", "Dono de estabelecimento"]].map(([value, title, subtitle]) => (
                <label key={value} className={`cursor-pointer rounded-xl border p-4 ${form.role === value ? "border-teal-600 bg-teal-50 ring-2 ring-teal-100" : "border-slate-200"}`}>
                  <input type="radio" name="role" value={value} checked={form.role === value} onChange={update} className="sr-only" />
                  <span className="block font-bold text-slate-900">{title}</span>
                  <span className="mt-1 block text-sm text-slate-500">{subtitle}</span>
                </label>
              ))}
            </div>
          </fieldset>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="text-sm font-semibold text-slate-700 sm:col-span-2">
              Nome
              <input name="name" required value={form.name} onChange={update} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3 outline-none focus:border-teal-600" />
            </label>
            <label className="text-sm font-semibold text-slate-700">
              E-mail
              <input name="email" type="email" required value={form.email} onChange={update} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3 outline-none focus:border-teal-600" />
            </label>
            <label className="text-sm font-semibold text-slate-700">
              Senha
              <input name="password" type="password" required minLength="6" value={form.password} onChange={update} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3 outline-none focus:border-teal-600" />
            </label>
          </div>

          {form.role === "MERCHANT" && (
            <fieldset className="rounded-xl border border-amber-200 bg-amber-50/60 p-4">
              <legend className="px-2 text-sm font-bold text-amber-800">Dados do estabelecimento</legend>
              <div className="grid gap-4 sm:grid-cols-2">
                {[
                  ["establishment_name", "Nome da loja", "text"],
                  ["category", "Categoria", "text"],
                  ["address", "Endereço", "text"],
                  ["phone", "Telefone", "tel"],
                  ["opening_hours", "Horário de funcionamento", "text"],
                ].map(([name, label, type]) => (
                  <label key={name} className={`text-sm font-semibold text-slate-700 ${name === "opening_hours" ? "sm:col-span-2" : ""}`}>
                    {label}
                    <input name={name} type={type} required value={form[name]} onChange={update} className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-3 outline-none focus:border-teal-600" />
                  </label>
                ))}
                <label className="text-sm font-semibold text-slate-700 sm:col-span-2">
                  Descrição (opcional)
                  <textarea name="description" rows="3" value={form.description} onChange={update} className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-3 outline-none focus:border-teal-600" />
                </label>
              </div>
            </fieldset>
          )}

          <button disabled={submitting} className="w-full rounded-xl bg-teal-700 px-4 py-3 font-bold text-white hover:bg-teal-800 disabled:opacity-60">
            {submitting ? "Cadastrando..." : "Criar conta"}
          </button>
        </form>
        <p className="mt-5 text-center text-sm text-slate-600">
          Já tem conta? <Link to="/login" className="font-bold text-teal-700">Entrar</Link>
        </p>
      </section>
    </main>
  );
}
