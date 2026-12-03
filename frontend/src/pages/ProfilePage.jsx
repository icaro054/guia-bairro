import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import api from "../services/api";

export default function ProfilePage() {
  const { id } = useParams();
  const { user: loggedUser, refreshUser } = useAuth();
  const [profile, setProfile] = useState(null);
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState({ name: "", bio: "", avatar_url: "" });
  const [message, setMessage] = useState("");

  const isOwn = !id || id === loggedUser?.id;

  useEffect(() => {
    const load = async () => {
      try {
        const response = isOwn
          ? await api.get("/api/auth/me")
          : await api.get(`/api/users/${id}`);
        const loaded = response.data.user;
        setProfile(loaded);
        setForm({ name: loaded.name || "", bio: loaded.bio || "", avatar_url: loaded.avatar_url || "" });
      } catch (error) {
        setMessage(error.response?.data?.message || "Não foi possível carregar o perfil.");
      }
    };
    load();
  }, [id, isOwn]);

  const save = async (event) => {
    event.preventDefault();
    setMessage("");
    try {
      const { data } = await api.put("/api/users/me", form);
      setProfile(data.user);
      await refreshUser();
      setEditing(false);
      setMessage("Perfil atualizado.");
    } catch (error) {
      setMessage(error.response?.data?.message || "Não foi possível atualizar o perfil.");
    }
  };

  if (!profile) {
    return <section className="rounded-2xl bg-white p-6 text-center text-slate-600">{message || "Carregando perfil..."}</section>;
  }

  return (
    <div className="mx-auto max-w-2xl space-y-5">
      <section className="rounded-2xl bg-white p-6 shadow-sm">
        <div className="flex items-start gap-4">
          <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-full bg-teal-100 text-xl font-bold text-teal-800">
            {profile.name?.[0]?.toUpperCase() || "U"}
          </div>
          <div className="min-w-0 flex-1">
            <p className="text-xs font-bold uppercase tracking-wide text-amber-600">{profile.role === "MERCHANT" ? "Comerciante" : "Morador"}</p>
            <h1 className="text-2xl font-bold text-slate-900">{profile.name}</h1>
            {profile.bio && <p className="mt-2 text-slate-600">{profile.bio}</p>}
          </div>
          {isOwn && (
            <button onClick={() => setEditing((value) => !value)} className="rounded-lg border border-teal-700 px-3 py-2 text-sm font-bold text-teal-700">
              {editing ? "Cancelar" : "Editar"}
            </button>
          )}
        </div>
        {profile.establishment && (
          <a href={`/establishments/${profile.establishment.id}`} className="mt-5 block rounded-xl bg-amber-50 px-4 py-3 font-bold text-amber-800">
            Ver estabelecimento: {profile.establishment.name}
          </a>
        )}
      </section>

      {message && <div role="status" className="rounded-lg border border-teal-200 bg-teal-50 px-4 py-3 text-sm text-teal-800">{message}</div>}

      {isOwn && editing && (
        <section className="rounded-2xl bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-lg font-bold text-slate-900">Editar perfil</h2>
          <form onSubmit={save} className="space-y-4">
            <label className="block text-sm font-semibold text-slate-700">
              Nome
              <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
            </label>
            <label className="block text-sm font-semibold text-slate-700">
              Biografia
              <textarea value={form.bio} onChange={(e) => setForm({ ...form, bio: e.target.value })} rows="4" className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
            </label>
            <label className="block text-sm font-semibold text-slate-700">
              URL do avatar
              <input type="url" value={form.avatar_url} onChange={(e) => setForm({ ...form, avatar_url: e.target.value })} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
            </label>
            <button className="rounded-xl bg-teal-700 px-4 py-3 font-bold text-white">Salvar alterações</button>
          </form>
        </section>
      )}
    </div>
  );
}
