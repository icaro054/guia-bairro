import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import PostCard from "../components/PostCard";
import { useAuth } from "../context/AuthContext";
import { useSocket } from "../context/SocketContext";
import api from "../services/api";

export default function FeedPage() {
  const { user } = useAuth();
  const socket = useSocket();
  const [posts, setPosts] = useState([]);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(false);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState("");

  const loadPosts = async (targetPage, append) => {
    if (append) setLoadingMore(true);
    else setLoading(true);
    setError("");
    try {
      const { data } = await api.get("/api/posts", { params: { page: targetPage, limit: 10 } });
      setPosts((current) => append ? [...current, ...data.posts] : data.posts);
      setPage(data.page);
      setHasMore(data.has_more);
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Não foi possível carregar o feed.");
    } finally {
      setLoading(false);
      setLoadingMore(false);
    }
  };

  useEffect(() => {
    loadPosts(1, false);
  }, []);

  useEffect(() => {
    if (!socket) return undefined;
    const updateLikes = ({ post_id, likes_count }) => {
      setPosts((current) => current.map((post) => post.id === post_id ? { ...post, likes_count } : post));
    };
    const addComment = (comment) => {
      setPosts((current) => current.map((post) => {
        if (post.id !== comment.post_id) return post;
        const exists = post.comments.some((item) => item.id === comment.id);
        return exists ? post : {
          ...post,
          comments_count: post.comments_count + 1,
          comments: [...post.comments, comment],
        };
      }));
    };
    socket.on("post:like_updated", updateLikes);
    socket.on("post:comment_created", addComment);
    return () => {
      socket.off("post:like_updated", updateLikes);
      socket.off("post:comment_created", addComment);
    };
  }, [socket]);

  const likePost = async (postId) => {
    try {
      const { data } = await api.post(`/api/posts/${postId}/like`);
      setPosts((current) => current.map((post) => post.id === postId
        ? { ...post, likes_count: data.likes_count, liked_by_me: data.liked_by_me }
        : post));
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Não foi possível atualizar a curtida.");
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

  return (
    <div className="mx-auto max-w-2xl space-y-5">
      <section className="flex items-center justify-between gap-3 rounded-2xl bg-gradient-to-r from-teal-700 to-teal-600 p-5 text-white shadow-sm">
        <div>
          <p className="text-sm text-teal-100">Bem-vindo ao Guia do Bairro</p>
          <h1 className="mt-1 text-xl font-bold">{user.name}</h1>
        </div>
        <Link to="/profile" className="rounded-full border border-white/40 bg-white/10 px-3 py-2 text-sm font-bold">Meu perfil</Link>
      </section>

      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold text-slate-900">Novidades do bairro</h2>
        {user.role === "MERCHANT" && <Link to="/posts/new" className="rounded-xl bg-amber-400 px-4 py-2.5 text-sm font-bold text-slate-950 shadow-sm">+ Nova postagem</Link>}
      </div>

      {error && <p role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-700">{error}</p>}
      {loading ? (
        <p className="rounded-2xl bg-white p-8 text-center text-slate-500">Carregando o feed...</p>
      ) : !posts.length ? (
        <section className="rounded-2xl border border-dashed border-teal-300 bg-white p-8 text-center">
          <h3 className="text-lg font-bold text-slate-900">Ainda não há postagens</h3>
          <p className="mt-2 text-sm text-slate-600">Busque estabelecimentos locais ou volte mais tarde para ver novidades.</p>
          <Link to="/search" className="mt-4 inline-block rounded-xl bg-teal-700 px-4 py-2.5 font-bold text-white">Buscar estabelecimentos</Link>
        </section>
      ) : (
        <div className="space-y-5">
          {posts.map((post) => (
            <PostCard
              key={post.id}
              post={post}
              canManage={user.role === "MERCHANT" && user.establishment_id === post.establishment.id}
              onLike={likePost}
              onComment={addComment}
              onDelete={removePost}
            />
          ))}
        </div>
      )}

      {hasMore && <button onClick={() => loadPosts(page + 1, true)} disabled={loadingMore} className="w-full rounded-xl border border-teal-700 bg-white px-4 py-3 font-bold text-teal-700 disabled:opacity-50">{loadingMore ? "Carregando..." : "Carregar mais"}</button>}
    </div>
  );
}
