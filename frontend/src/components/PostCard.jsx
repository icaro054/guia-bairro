import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import api from "../services/api";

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

export default function PostCard({ post, canManage, onLike, onComment, onDelete }) {
  const [commentsOpen, setCommentsOpen] = useState(false);
  const [comments, setComments] = useState(post.comments || []);
  const [content, setContent] = useState("");
  const [loadingComments, setLoadingComments] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    setComments(post.comments || []);
  }, [post.comments]);

  const openComments = async () => {
    const shouldLoad = !commentsOpen;
    setCommentsOpen(shouldLoad);
    if (!shouldLoad) return;
    setLoadingComments(true);
    setError("");
    try {
      const { data } = await api.get(`/api/posts/${post.id}/comments`, { params: { limit: 30 } });
      setComments(data.comments);
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Não foi possível carregar os comentários.");
    } finally {
      setLoadingComments(false);
    }
  };

  const submitComment = async (event) => {
    event.preventDefault();
    if (!content.trim()) return;
    setSending(true);
    setError("");
    try {
      const { data } = await api.post(`/api/posts/${post.id}/comments`, { content });
      setComments((current) => current.some((item) => item.id === data.comment.id) ? current : [...current, data.comment]);
      setContent("");
      onComment(data.comment);
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Não foi possível enviar o comentário.");
    } finally {
      setSending(false);
    }
  };

  const removePost = async () => {
    if (!window.confirm("Deseja excluir esta postagem?")) return;
    try {
      await onDelete(post.id);
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Não foi possível excluir a postagem.");
    }
  };

  const store = post.establishment;

  return (
    <article className="overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-100">
      <header className="flex items-center gap-3 p-4">
        <Link to={`/establishments/${store.id}`} className="flex min-w-0 flex-1 items-center gap-3">
          {store.cover_url ? (
            <img src={store.cover_url} alt="" className="h-11 w-11 rounded-full object-cover" />
          ) : (
            <span className="flex h-11 w-11 items-center justify-center rounded-full bg-teal-100 font-bold text-teal-800">
              {store.name?.[0]?.toUpperCase() || "L"}
            </span>
          )}
          <span className="min-w-0">
            <span className="block truncate font-bold text-slate-900">{store.name}</span>
            <span className="block text-xs text-slate-500">{store.category} · {relativeDate(post.created_at)}</span>
          </span>
        </Link>
        {canManage && (
          <div className="flex shrink-0 gap-1">
            <Link to={`/posts/${post.id}/edit`} className="rounded-lg px-2 py-2 text-sm font-semibold text-teal-700 hover:bg-teal-50">Editar</Link>
            <button type="button" onClick={removePost} className="rounded-lg px-2 py-2 text-sm font-semibold text-red-600 hover:bg-red-50">Excluir</button>
          </div>
        )}
      </header>

      <img src={post.image_url} alt={post.caption || `Postagem de ${store.name}`} className="aspect-square w-full bg-slate-100 object-cover" />
      <div className="p-4">
        <div className="flex items-center gap-4">
          <button type="button" onClick={() => onLike(post.id)} aria-pressed={post.liked_by_me} className={`font-semibold ${post.liked_by_me ? "text-rose-600" : "text-slate-700"}`}>
            {post.liked_by_me ? "♥ Curtido" : "♡ Curtir"} <span className="text-sm">{post.likes_count}</span>
          </button>
          <button type="button" onClick={openComments} aria-expanded={commentsOpen} className="font-semibold text-slate-700">
            Comentários <span className="text-sm">{post.comments_count}</span>
          </button>
        </div>
        {post.caption && <p className="mt-3 whitespace-pre-wrap text-sm text-slate-800">{post.caption}</p>}
        {error && !commentsOpen && <p role="alert" className="mt-3 text-sm text-red-600">{error}</p>}

        {commentsOpen && (
          <section aria-label="Comentários" className="mt-4 border-t border-slate-100 pt-4">
            {loadingComments ? (
              <p className="text-sm text-slate-500">Carregando comentários...</p>
            ) : (
              <ul className="max-h-64 space-y-3 overflow-y-auto">
                {comments.map((comment) => (
                  <li key={comment.id} className="text-sm">
                    <span className="font-bold text-slate-800">{comment.author.name}</span>{" "}
                    <span className="whitespace-pre-wrap text-slate-600">{comment.content}</span>
                  </li>
                ))}
                {!comments.length && <li className="text-sm text-slate-500">Seja o primeiro a comentar.</li>}
              </ul>
            )}
            <form onSubmit={submitComment} className="mt-3 flex gap-2">
              <label className="sr-only" htmlFor={`comment-${post.id}`}>Escreva um comentário</label>
              <input id={`comment-${post.id}`} value={content} onChange={(event) => setContent(event.target.value)} maxLength={2000} placeholder="Escreva um comentário..." className="min-w-0 flex-1 rounded-xl border border-slate-200 px-3 py-2 text-sm" />
              <button disabled={sending || !content.trim()} className="rounded-xl bg-teal-700 px-3 py-2 text-sm font-bold text-white disabled:opacity-50">
                {sending ? "Enviando..." : "Enviar"}
              </button>
            </form>
            {error && <p role="alert" className="mt-2 text-sm text-red-600">{error}</p>}
          </section>
        )}
      </div>
    </article>
  );
}
