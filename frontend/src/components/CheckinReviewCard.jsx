import { useState } from "react";
import { Link } from "react-router-dom";

import StarRating from "./StarRating";

function relativeDate(value) {
  const seconds = Math.round((new Date(value).getTime() - Date.now()) / 1000);
  const units = [
    ["year", 31536000],
    ["month", 2592000],
    ["day", 86400],
    ["hour", 3600],
    ["minute", 60],
  ];
  const formatter = new Intl.RelativeTimeFormat("pt-BR", { numeric: "auto" });
  for (const [unit, size] of units) {
    if (Math.abs(seconds) >= size) return formatter.format(Math.round(seconds / size), unit);
  }
  return formatter.format(seconds, "second");
}

export default function CheckinReviewCard({ entry, isOwn, onDelete }) {
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState("");

  const remove = async () => {
    if (!window.confirm("Deseja excluir este registro?")) return;
    setDeleting(true);
    setError("");
    try {
      await onDelete(entry.id);
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Não foi possível excluir o registro.");
    } finally {
      setDeleting(false);
    }
  };

  return (
    <article className="overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-100">
      <img
        src={entry.photo_url}
        alt={entry.comment ? `Foto do registro: ${entry.comment}` : "Foto no estabelecimento"}
        loading="lazy"
        className="aspect-square w-full bg-slate-100 object-cover"
      />
      <div className="space-y-3 p-4">
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            <Link to={`/users/${entry.author.id}`} className="font-bold text-slate-900 hover:text-teal-700">
              {entry.author.name}
            </Link>
            <p className="text-xs text-slate-500">
              {entry.entry_type === "REVIEW" ? "Avaliação" : "Check-in"} · {relativeDate(entry.created_at)}
            </p>
          </div>
          {isOwn && (
            <button type="button" disabled={deleting} onClick={remove} className="shrink-0 rounded-lg px-2 py-1 text-sm font-semibold text-red-600 hover:bg-red-50 disabled:opacity-50">
              {deleting ? "Excluindo..." : "Excluir"}
            </button>
          )}
        </div>
        {entry.rating !== null && <StarRating rating={entry.rating} readOnly />}
        <p className="whitespace-pre-wrap text-sm text-slate-700">{entry.comment}</p>
        {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
      </div>
    </article>
  );
}
