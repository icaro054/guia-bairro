import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import ChatMessageList from "./ChatMessageList";

describe("ChatMessageList", () => {
  it("renders sent and received messages with distinct accessible labels", () => {
    const markup = renderToStaticMarkup(
      <ChatMessageList
        currentUserId="customer-1"
        messages={[
          { id: "sent-1", sender_id: "customer-1", content: "Olá!", created_at: null },
          { id: "received-1", sender_id: "owner-1", content: "Como posso ajudar?", created_at: null },
        ]}
      />,
    );

    expect(markup).toContain('aria-label="Mensagem enviada"');
    expect(markup).toContain('aria-label="Mensagem recebida"');
    expect(markup).toContain("Olá!");
    expect(markup).toContain("Como posso ajudar?");
  });
});
