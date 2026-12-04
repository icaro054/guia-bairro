export default function ChatMessageList({ messages, currentUserId }) {
  if (!messages.length) {
    return <p className="py-8 text-center text-sm text-slate-500">Ainda não há mensagens. Comece a conversa.</p>;
  }

  return (
    <ol className="space-y-3" aria-label="Histórico de mensagens">
      {messages.map((message) => {
        const sent = message.sender_id === currentUserId;
        return (
          <li key={message.id} className={`flex ${sent ? "justify-end" : "justify-start"}`}>
            <article
              aria-label={sent ? "Mensagem enviada" : "Mensagem recebida"}
              className={`max-w-[85%] rounded-2xl px-4 py-3 shadow-sm sm:max-w-[70%] ${
                sent
                  ? "rounded-br-sm bg-teal-700 text-white"
                  : "rounded-bl-sm bg-white text-slate-800"
              }`}
            >
              <p className="whitespace-pre-wrap break-words text-sm">{message.content}</p>
              <time className={`mt-1 block text-right text-[11px] ${sent ? "text-teal-100" : "text-slate-400"}`}>
                {message.created_at
                  ? new Intl.DateTimeFormat("pt-BR", { hour: "2-digit", minute: "2-digit" })
                    .format(new Date(message.created_at))
                  : ""}
              </time>
            </article>
          </li>
        );
      })}
    </ol>
  );
}
