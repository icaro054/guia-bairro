import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import api from "../services/api";

function messageTime(message) {
  if (!message?.created_at) return "";
  return new Intl.DateTimeFormat("pt-BR", { hour: "2-digit", minute: "2-digit" })
    .format(new Date(message.created_at));
}

export default function ChatListPage() {
  const { user } = useAuth();
  const [conversations, setConversations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    api.get("/api/chats")
      .then(({ data }) => {
        if (active) setConversations(data.conversations);
      })
      .catch((requestError) => {
        if (active) setError(requestError.response?.data?.message || "Não foi possível carregar as conversas.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <section className="mx-auto max-w-3xl">
      <header className="mb-5">
        <p className="text-sm font-bold uppercase tracking-wide text-amber-600">Conversa direta</p>
        <h1 className="mt-1 text-2xl font-bold text-slate-900">Mensagens</h1>
      </header>

      {error && <p role="alert" className="mb-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      {loading ? (
        <p className="rounded-2xl bg-white p-6 text-center text-sm text-slate-500">Carregando conversas...</p>
      ) : conversations.length ? (
        <ul className="divide-y divide-slate-100 overflow-hidden rounded-2xl bg-white shadow-sm">
          {conversations.map((conversation) => {
            const other = conversation.other_party;
            const avatar = other.avatar_url || other.cover_url;
            return (
              <li key={conversation.id}>
                <Link
                  to={`/chats/${conversation.id}`}
                  className="flex items-center gap-3 p-4 transition hover:bg-slate-50 sm:p-5"
                >
                  {avatar ? (
                    <img src={avatar} alt="" className="h-12 w-12 shrink-0 rounded-full object-cover" />
                  ) : (
                    <span aria-hidden="true" className="grid h-12 w-12 shrink-0 place-items-center rounded-full bg-teal-50 text-lg font-bold text-teal-700">
                      {other.name?.charAt(0)?.toUpperCase() || "?"}
                    </span>
                  )}
                  <span className="min-w-0 flex-1">
                    <span className="flex items-center justify-between gap-3">
                      <span className="truncate font-bold text-slate-900">{other.name}</span>
                      <span className="shrink-0 text-xs text-slate-400">{messageTime(conversation.last_message)}</span>
                    </span>
                    <span className="mt-1 flex items-center justify-between gap-3">
                      <span className="truncate text-sm text-slate-500">
                        {conversation.last_message?.content || "Inicie uma conversa"}
                      </span>
                      {conversation.unread_count > 0 && (
                        <span
                          aria-label={`${conversation.unread_count} mensagens não lidas`}
                          className="grid h-6 min-w-6 shrink-0 place-items-center rounded-full bg-amber-400 px-1.5 text-xs font-bold text-slate-950"
                        >
                          {conversation.unread_count}
                        </span>
                      )}
                    </span>
                  </span>
                </Link>
              </li>
            );
          })}
        </ul>
      ) : (
        <div className="rounded-2xl bg-white p-8 text-center shadow-sm">
          <p className="font-semibold text-slate-700">Você ainda não tem conversas.</p>
          {user?.role === "USER" && <p className="mt-2 text-sm text-slate-500">Acesse o perfil de uma loja para conversar com o estabelecimento.</p>}
        </div>
      )}
    </section>
  );
}
