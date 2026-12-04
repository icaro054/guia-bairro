import { useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";

import ChatMessageList from "../components/ChatMessageList";
import { useAuth } from "../context/AuthContext";
import { useSocket } from "../context/SocketContext";
import api from "../services/api";

function mergeMessages(existing, incoming) {
  const messages = new Map(existing.map((message) => [message.id, message]));
  incoming.forEach((message) => messages.set(message.id, message));
  return [...messages.values()].sort((a, b) => (
    new Date(a.created_at).getTime() - new Date(b.created_at).getTime()
  ));
}

export default function ChatPage() {
  const { id: conversationId } = useParams();
  const { user } = useAuth();
  const socket = useSocket();
  const [conversation, setConversation] = useState(null);
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(false);
  const [loading, setLoading] = useState(true);
  const [loadingEarlier, setLoadingEarlier] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef(null);
  const lastMessageId = messages[messages.length - 1]?.id;

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");

    Promise.all([
      api.get("/api/chats"),
      api.get(`/api/chats/${conversationId}/messages`, { params: { page: 1, limit: 30 } }),
    ])
      .then(async ([chatsResponse, messagesResponse]) => {
        if (!active) return;
        const found = chatsResponse.data.conversations.find((item) => item.id === conversationId);
        if (!found) {
          setError("Conversa não encontrada ou você não tem acesso.");
          return;
        }
        setConversation(found);
        setMessages((current) => mergeMessages(current, messagesResponse.data.messages));
        setPage(messagesResponse.data.page);
        setHasMore(messagesResponse.data.has_more);
        await api.patch(`/api/chats/${conversationId}/read`);
      })
      .catch((requestError) => {
        if (active) setError(requestError.response?.data?.message || "Não foi possível carregar a conversa.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [conversationId]);

  useEffect(() => {
    if (!socket || !conversationId) return undefined;
    const receiveMessage = (message) => {
      if (message.conversation_id !== conversationId) return;
      setMessages((current) => mergeMessages(current, [message]));
    };
    const receiveError = ({ message }) => {
      if (message) setError(message);
    };

    socket.on("chat:new_message", receiveMessage);
    socket.on("chat:error", receiveError);
    socket.emit("chat:join", { conversation_id: conversationId });
    return () => {
      socket.emit("chat:leave", { conversation_id: conversationId });
      socket.off("chat:new_message", receiveMessage);
      socket.off("chat:error", receiveError);
    };
  }, [socket, conversationId]);

  useEffect(() => {
    if (lastMessageId) bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [lastMessageId]);

  const loadEarlier = async () => {
    setLoadingEarlier(true);
    setError("");
    try {
      const { data } = await api.get(`/api/chats/${conversationId}/messages`, {
        params: { page: page + 1, limit: 30 },
      });
      setMessages((current) => mergeMessages(data.messages, current));
      setPage(data.page);
      setHasMore(data.has_more);
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Não foi possível carregar mensagens anteriores.");
    } finally {
      setLoadingEarlier(false);
    }
  };

  const sendMessage = async (event) => {
    event.preventDefault();
    const content = draft.trim();
    if (!content || sending) return;

    setSending(true);
    setError("");
    try {
      const { data } = await api.post(`/api/chats/${conversationId}/messages`, { content });
      setMessages((current) => mergeMessages(current, [data.message]));
      setDraft("");
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Não foi possível enviar a mensagem.");
    } finally {
      setSending(false);
    }
  };

  const other = conversation?.other_party;
  const avatar = other?.avatar_url || other?.cover_url;

  return (
    <section className="flex h-[100dvh] flex-col bg-slate-50">
      <header className="z-10 flex shrink-0 items-center gap-3 border-b border-slate-200 bg-white px-3 py-3 shadow-sm sm:px-5">
        <Link
          to="/chats"
          aria-label="Voltar para mensagens"
          className="grid h-10 w-10 shrink-0 place-items-center rounded-full text-xl font-bold text-teal-700 hover:bg-teal-50"
        >
          ←
        </Link>
        {avatar ? (
          <img src={avatar} alt="" className="h-10 w-10 shrink-0 rounded-full object-cover" />
        ) : (
          <span aria-hidden="true" className="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-teal-50 font-bold text-teal-700">
            {other?.name?.charAt(0)?.toUpperCase() || "?"}
          </span>
        )}
        <h1 className="truncate font-bold text-slate-900">{other?.name || "Conversa"}</h1>
      </header>

      <div className="flex-1 overflow-y-auto px-3 py-4 sm:px-5">
        <div className="mx-auto max-w-3xl">
          {hasMore && (
            <button
              type="button"
              onClick={loadEarlier}
              disabled={loadingEarlier}
              className="mb-4 w-full rounded-xl border border-teal-700 bg-white px-4 py-2 text-sm font-bold text-teal-700 disabled:opacity-50"
            >
              {loadingEarlier ? "Carregando..." : "Carregar mensagens anteriores"}
            </button>
          )}
          {error && <p role="alert" className="mb-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
          {loading ? (
            <p className="py-8 text-center text-sm text-slate-500">Carregando mensagens...</p>
          ) : (
            <ChatMessageList messages={messages} currentUserId={user?.id} />
          )}
          <div ref={bottomRef} />
        </div>
      </div>

      <form onSubmit={sendMessage} className="shrink-0 border-t border-slate-200 bg-white px-3 py-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] sm:px-5">
        <div className="mx-auto flex max-w-3xl items-end gap-2">
          <label className="sr-only" htmlFor="chat-message">Escreva sua mensagem</label>
          <textarea
            id="chat-message"
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                event.currentTarget.form.requestSubmit();
              }
            }}
            rows={1}
            maxLength={4000}
            placeholder="Escreva uma mensagem..."
            className="max-h-32 min-h-11 flex-1 resize-y rounded-2xl border border-slate-300 px-4 py-3 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-100"
          />
          <button
            type="submit"
            disabled={!draft.trim() || sending}
            className="min-h-11 rounded-2xl bg-teal-700 px-5 py-3 text-sm font-bold text-white disabled:cursor-not-allowed disabled:opacity-50"
          >
            {sending ? "Enviando..." : "Enviar"}
          </button>
        </div>
      </form>
    </section>
  );
}
