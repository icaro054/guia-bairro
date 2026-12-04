import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate, useParams, useSearchParams } from "react-router-dom";

import CheckinReviewCard from "../components/CheckinReviewCard";
import PostCard from "../components/PostCard";
import StarRating from "../components/StarRating";
import { useAuth } from "../context/AuthContext";
import { useSocket } from "../context/SocketContext";
import api from "../services/api";

export default function EstablishmentPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const socket = useSocket();
  const location = useLocation();
  const [searchParams, setSearchParams] = useSearchParams();
  const activeTab = searchParams.get("tab") === "reviews" ? "reviews" : "feed";
  const [establishment, setEstablishment] = useState(null);
  const hasEstablishment = Boolean(establishment);
  const [posts, setPosts] = useState([]);
  const [postsLoading, setPostsLoading] = useState(false);
  const [postsLoadingMore, setPostsLoadingMore] = useState(false);
  const [postsPage, setPostsPage] = useState(1);
  const [postsHasMore, setPostsHasMore] = useState(false);
  const [postsError, setPostsError] = useState("");
  const [entries, setEntries] = useState([]);
  const [entryFilter, setEntryFilter] = useState("all");
  const [entriesPage, setEntriesPage] = useState(1);
  const [entriesHasMore, setEntriesHasMore] = useState(false);
  const [entriesLoading, setEntriesLoading] = useState(false);
  const [entriesLoadingMore, setEntriesLoadingMore] = useState(false);
  const [entriesError, setEntriesError] = useState("");
  const [editing, setEditing] = useState(false);
  const [startingChat, setStartingChat] = useState(false);
  const [message, setMessage] = useState(location.state?.notice || "");

  const setActiveTab = (tab) => {
    setSearchParams(tab === "reviews" ? { tab: "reviews" } : {});
  };

  useEffect(() => {
    api.get(`/api/establishments/${id}`)
      .then(({ data }) => setEstablishment(data.establishment))
      .catch((error) => setMessage(error.response?.data?.message || "Não foi possível carregar a loja."));
  }, [id]);

  useEffect(() => {
    if (!establishment || activeTab !== "feed") return;
    setPostsLoading(true);
    setPostsError("");
    setPostsHasMore(false);
    api.get(`/api/establishments/${id}/posts`, { params: { page: 1, limit: 10 } })
      .then(({ data }) => {
        setPosts(data.posts);
        setPostsPage(data.page);
        setPostsHasMore(data.has_more);
      })
      .catch((error) => setPostsError(error.response?.data?.message || "Não foi possível carregar o feed da loja."))
      .finally(() => setPostsLoading(false));
  }, [activeTab, establishment, id]);

  useEffect(() => {
    if (!hasEstablishment || activeTab !== "reviews") return;
    setEntriesLoading(true);
    setEntriesError("");
    setEntriesHasMore(false);
    api.get(`/api/establishments/${id}/checkins-reviews`, {
      params: { type: entryFilter, page: 1, limit: 12 },
    })
      .then(({ data }) => {
        setEntries(data.entries);
        setEntriesPage(data.page);
        setEntriesHasMore(data.has_more);
        setEstablishment((current) => ({ ...current, ...data.establishment }));
      })
      .catch((error) => setEntriesError(error.response?.data?.message || "Não foi possível carregar a galeria."))
      .finally(() => setEntriesLoading(false));
  }, [activeTab, entryFilter, id, hasEstablishment]);

  useEffect(() => {
    if (!socket) return undefined;
    const updateLikes = ({ post_id, likes_count }) => {
      setPosts((current) => current.map((post) => post.id === post_id ? { ...post, likes_count } : post));
    };
    const addComment = (comment) => {
      setPosts((current) => current.map((post) => {
        if (post.id !== comment.post_id || post.comments.some((item) => item.id === comment.id)) return post;
        return { ...post, comments_count: post.comments_count + 1, comments: [...post.comments, comment] };
      }));
    };
    socket.on("post:like_updated", updateLikes);
    socket.on("post:comment_created", addComment);
    return () => {
      socket.off("post:like_updated", updateLikes);
      socket.off("post:comment_created", addComment);
    };
  }, [socket]);

  const save = async (event) => {
    event.preventDefault();
    setMessage("");
    try {
      const { data } = await api.put(`/api/establishments/${id}`, establishment);
      setEstablishment(data.establishment);
      setEditing(false);
      setMessage("Estabelecimento atualizado.");
    } catch (error) {
      setMessage(error.response?.data?.message || "Não foi possível atualizar a loja.");
    }
  };

  const likePost = async (postId) => {
    try {
      const { data } = await api.post(`/api/posts/${postId}/like`);
      setPosts((current) => current.map((post) => post.id === postId
        ? { ...post, likes_count: data.likes_count, liked_by_me: data.liked_by_me }
        : post));
    } catch (error) {
      setPostsError(error.response?.data?.message || "Não foi possível atualizar a curtida.");
    }
  };

  const addComment = (comment) => {
    setPosts((current) => current.map((post) => {
      if (post.id !== comment.post_id || post.comments.some((item) => item.id === comment.id)) return post;
      return { ...post, comments_count: post.comments_count + 1, comments: [...post.comments, comment] };
    }));
  };

  const removePost = async (postId) => {
    await api.delete(`/api/posts/${postId}`);
    setPosts((current) => current.filter((post) => post.id !== postId));
  };

  const loadMorePosts = async () => {
    setPostsLoadingMore(true);
    setPostsError("");
    try {
      const { data } = await api.get(`/api/establishments/${id}/posts`, {
        params: { page: postsPage + 1, limit: 10 },
      });
      setPosts((current) => [...current, ...data.posts]);
      setPostsPage(data.page);
      setPostsHasMore(data.has_more);
    } catch (error) {
      setPostsError(error.response?.data?.message || "Não foi possível carregar mais postagens.");
    } finally {
      setPostsLoadingMore(false);
    }
  };

  const loadMoreEntries = async () => {
    setEntriesLoadingMore(true);
    setEntriesError("");
    try {
      const { data } = await api.get(`/api/establishments/${id}/checkins-reviews`, {
        params: { type: entryFilter, page: entriesPage + 1, limit: 12 },
      });
      setEntries((current) => [...current, ...data.entries]);
      setEntriesPage(data.page);
      setEntriesHasMore(data.has_more);
      setEstablishment((current) => ({ ...current, ...data.establishment }));
    } catch (error) {
      setEntriesError(error.response?.data?.message || "Não foi possível carregar mais registros.");
    } finally {
      setEntriesLoadingMore(false);
    }
  };

  const deleteEntry = async (entryId) => {
    const { data } = await api.delete(`/api/checkins-reviews/${entryId}`);
    setEntries((current) => current.filter((entry) => entry.id !== entryId));
    setEstablishment((current) => ({ ...current, ...data.establishment }));
  };

  const startChat = async () => {
    setStartingChat(true);
    setMessage("");
    try {
      const { data } = await api.post("/api/chats", { establishment_id: establishment.id });
      navigate(`/chats/${data.conversation.id}`);
    } catch (error) {
      setMessage(error.response?.data?.message || "Não foi possível iniciar a conversa.");
      setStartingChat(false);
    }
  };

  if (!establishment) {
    return <section className="rounded-2xl bg-white p-6 text-center text-slate-600">{message || "Carregando estabelecimento..."}</section>;
  }

  const isOwner = user?.role === "MERCHANT" && user.establishment_id === establishment.id;

  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <section className="overflow-hidden rounded-2xl bg-white shadow-sm">
        <div className="h-32 bg-gradient-to-r from-teal-700 to-teal-500" />
        <div className="p-5 sm:p-6">
          <div className="flex items-start justify-between gap-3">
            <div>
              <p className="text-sm font-bold text-amber-600">{establishment.category}</p>
              <h1 className="mt-1 text-2xl font-bold text-slate-900">{establishment.name}</h1>
            </div>
            {isOwner && (
              <button onClick={() => setEditing((value) => !value)} className="rounded-lg border border-teal-700 px-3 py-2 text-sm font-bold text-teal-700">
                {editing ? "Cancelar" : "Editar"}
              </button>
            )}
          </div>
          <dl className="mt-5 grid gap-3 text-sm sm:grid-cols-2">
            <div><dt className="font-bold text-slate-500">Endereço</dt><dd className="mt-1 text-slate-800">{establishment.address}</dd></div>
            <div><dt className="font-bold text-slate-500">Telefone</dt><dd className="mt-1 text-slate-800">{establishment.phone}</dd></div>
            <div><dt className="font-bold text-slate-500">Horário</dt><dd className="mt-1 text-slate-800">{establishment.opening_hours}</dd></div>
            <div>
              <dt className="font-bold text-slate-500">Avaliação</dt>
              <dd className="mt-1 flex flex-wrap items-center gap-2 text-slate-800">
                <StarRating rating={Number(establishment.avg_rating) || 0} readOnly />
                <span>{Number(establishment.avg_rating).toFixed(1)} · {establishment.reviews_count} avaliações</span>
              </dd>
            </div>
          </dl>
          {establishment.description && <p className="mt-4 text-slate-600">{establishment.description}</p>}
          {!isOwner && (
            <div className="mt-5 flex flex-wrap gap-3">
              {user?.role === "USER" && (
                <>
                  <Link to={`/establishments/${id}/review`} className="rounded-xl bg-amber-400 px-4 py-3 text-sm font-bold text-slate-950">
                    Avaliar com Foto
                  </Link>
                  <button
                    type="button"
                    onClick={startChat}
                    disabled={startingChat}
                    className="rounded-xl border border-teal-700 bg-white px-4 py-3 text-sm font-bold text-teal-700 disabled:opacity-50"
                  >
                    {startingChat ? "Abrindo conversa..." : "Conversar com a Loja"}
                  </button>
                </>
              )}
              <Link to={`/establishments/${id}/checkin`} className="rounded-xl bg-teal-700 px-4 py-3 text-sm font-bold text-white">
                Fazer Check-in
              </Link>
            </div>
          )}
        </div>
      </section>

      {message && <div role="status" className="rounded-lg border border-teal-200 bg-teal-50 px-4 py-3 text-sm text-teal-800">{message}</div>}

      {isOwner && editing && (
        <section className="rounded-2xl bg-white p-5 shadow-sm sm:p-6">
          <h2 className="mb-4 text-lg font-bold text-slate-900">Editar estabelecimento</h2>
          <form onSubmit={save} className="grid gap-4 sm:grid-cols-2">
            {[
              ["name", "Nome"],
              ["category", "Categoria"],
              ["address", "Endereço"],
              ["phone", "Telefone"],
              ["opening_hours", "Horário"],
              ["cover_url", "URL da capa"],
            ].map(([field, label]) => (
              <label key={field} className="text-sm font-semibold text-slate-700">
                {label}
                <input value={establishment[field] || ""} onChange={(e) => setEstablishment({ ...establishment, [field]: e.target.value })} required={field !== "cover_url"} className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
              </label>
            ))}
            <label className="text-sm font-semibold text-slate-700 sm:col-span-2">
              Descrição
              <textarea value={establishment.description || ""} onChange={(e) => setEstablishment({ ...establishment, description: e.target.value })} rows="4" className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-3" />
            </label>
            <button className="rounded-xl bg-teal-700 px-4 py-3 font-bold text-white sm:w-fit">Salvar alterações</button>
          </form>
        </section>
      )}

      <section className="rounded-2xl bg-white shadow-sm">
        <div className="flex border-b border-slate-200">
          <button onClick={() => setActiveTab("feed")} className={`flex-1 px-4 py-3 text-sm font-bold ${activeTab === "feed" ? "border-b-2 border-teal-700 text-teal-700" : "text-slate-500"}`}>Feed da Loja</button>
          <button onClick={() => setActiveTab("reviews")} className={`flex-1 px-4 py-3 text-sm font-bold ${activeTab === "reviews" ? "border-b-2 border-teal-700 text-teal-700" : "text-slate-500"}`}>Check-ins e Avaliações</button>
        </div>
        {activeTab === "feed" ? (
          <div className="space-y-4 p-4 sm:p-5">
            {isOwner && <Link to="/posts/new" className="block rounded-xl bg-amber-400 px-4 py-3 text-center font-bold text-slate-950">+ Nova postagem</Link>}
            {postsError && <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{postsError}</p>}
            {postsLoading ? <p className="py-6 text-center text-sm text-slate-500">Carregando postagens...</p> : posts.length ? posts.map((post) => (
              <PostCard
                key={post.id}
                post={post}
                canManage={isOwner}
                onLike={likePost}
                onComment={addComment}
                onDelete={removePost}
              />
            )) : !postsError && <p className="py-6 text-center text-sm text-slate-500">Este estabelecimento ainda não publicou.</p>}
            {postsHasMore && <button onClick={loadMorePosts} disabled={postsLoadingMore} className="w-full rounded-xl border border-teal-700 bg-white px-4 py-3 font-bold text-teal-700 disabled:opacity-50">{postsLoadingMore ? "Carregando..." : "Carregar mais"}</button>}
          </div>
        ) : (
          <div className="space-y-4 p-4 sm:p-5">
            <div className="flex flex-wrap gap-2" role="group" aria-label="Filtrar galeria">
              {[
                ["all", "Todos"],
                ["review", "Avaliações"],
                ["checkin", "Check-ins / Galeria de Fotos"],
              ].map(([value, label]) => (
                <button
                  key={value}
                  type="button"
                  aria-pressed={entryFilter === value}
                  onClick={() => setEntryFilter(value)}
                  className={`rounded-full px-4 py-2 text-sm font-semibold ${entryFilter === value ? "bg-teal-700 text-white" : "bg-slate-100 text-slate-700"}`}
                >
                  {label}
                </button>
              ))}
            </div>
            {entriesError && <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{entriesError}</p>}
            {entriesLoading ? (
              <p className="py-6 text-center text-sm text-slate-500">Carregando galeria...</p>
            ) : entries.length ? (
              <div className="grid gap-4 sm:grid-cols-2">
                {entries.map((entry) => (
                  <CheckinReviewCard
                    key={entry.id}
                    entry={entry}
                    isOwn={entry.author.id === user?.id}
                    onDelete={deleteEntry}
                  />
                ))}
              </div>
            ) : !entriesError && (
              <p className="py-6 text-center text-sm text-slate-500">Ainda não há check-ins ou avaliações nesta galeria.</p>
            )}
            {entriesHasMore && <button onClick={loadMoreEntries} disabled={entriesLoadingMore} className="w-full rounded-xl border border-teal-700 bg-white px-4 py-3 font-bold text-teal-700 disabled:opacity-50">{entriesLoadingMore ? "Carregando..." : "Carregar mais"}</button>}
          </div>
        )}
      </section>
    </div>
  );
}
