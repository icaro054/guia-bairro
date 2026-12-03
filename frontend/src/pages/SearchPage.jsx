import { useState } from "react";
import { Link } from "react-router-dom";

import api from "../services/api";

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("");
  const [results, setResults] = useState([]);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(false);
  const [searched, setSearched] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const search = async (event, nextPage = 1) => {
    event?.preventDefault();
    setLoading(true);
    setError("");
    try {
      const { data } = await api.get("/api/establishments", {
        params: { q: query, category, page: nextPage, limit: 10 },
      });
      setResults((current) => nextPage === 1 ? data.establishments : [...current, ...data.establishments]);
      setPage(nextPage);
      setHasMore(data.has_more);
      setSearched(true);
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Não foi possível buscar estabelecimentos.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <section className="rounded-2xl bg-white p-5 shadow-sm sm:p-6">
        <h1 className="text-2xl font-bold text-slate-900">Buscar estabelecimentos</h1>
        <form onSubmit={(event) => search(event)} className="mt-4 grid gap-3 sm:grid-cols-[1fr_1fr_auto]">
          <label className="text-sm font-semibold text-slate-700">
            Nome ou palavra-chave
            <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Ex.: padaria, conserto..." className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
          </label>
          <label className="text-sm font-semibold text-slate-700">
            Categoria
            <input value={category} onChange={(event) => setCategory(event.target.value)} placeholder="Ex.: Restaurante" className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
          </label>
          <button disabled={loading} className="self-end rounded-xl bg-teal-700 px-5 py-3 font-bold text-white disabled:opacity-60">
            {loading ? "Buscando..." : "Buscar"}
          </button>
        </form>
      </section>

      {error && <p role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-700">{error}</p>}
      {searched && !results.length && !loading && <p className="rounded-2xl bg-white p-8 text-center text-slate-600">Nenhum estabelecimento encontrado.</p>}
      <div className="grid gap-3 sm:grid-cols-2">
        {results.map((store) => (
          <Link key={store.id} to={`/establishments/${store.id}`} className="flex gap-4 rounded-2xl bg-white p-4 shadow-sm hover:ring-2 hover:ring-teal-100">
            {store.cover_url ? <img src={store.cover_url} alt="" className="h-16 w-16 rounded-xl object-cover" /> : <span className="flex h-16 w-16 items-center justify-center rounded-xl bg-teal-50 text-xl font-bold text-teal-800">{store.name?.[0]?.toUpperCase()}</span>}
            <span className="min-w-0">
              <span className="block truncate font-bold text-slate-900">{store.name}</span>
              <span className="mt-1 block text-sm text-amber-700">{store.category}</span>
              {store.description && <span className="mt-1 line-clamp-2 block text-sm text-slate-500">{store.description}</span>}
            </span>
          </Link>
        ))}
      </div>
      {hasMore && <button onClick={() => search(null, page + 1)} disabled={loading} className="w-full rounded-xl border border-teal-700 bg-white px-4 py-3 font-bold text-teal-700 disabled:opacity-50">{loading ? "Carregando..." : "Carregar mais"}</button>}
    </div>
  );
}
