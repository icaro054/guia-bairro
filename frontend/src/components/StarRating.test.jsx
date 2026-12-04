import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";

import StarRating from "./StarRating";

describe("StarRating", () => {
  it("renders five accessible choices and marks the selected rating", () => {
    const markup = renderToStaticMarkup(<StarRating rating={4} onChange={vi.fn()} />);

    expect(markup.match(/aria-label="[1-5] estrela(?:s)?"/g)).toHaveLength(5);
    expect(markup).toContain('aria-label="4 estrelas" aria-pressed="true"');
  });
});
