import { describe, expect, it } from "vitest";

import { getPostImageError, maxPostImageSize } from "./media";

describe("post image validation", () => {
  it("accepts supported formats up to 5 MB", () => {
    expect(getPostImageError({ name: "photo.webp", type: "image/webp", size: maxPostImageSize })).toBe("");
  });

  it("rejects unsupported formats and oversized images", () => {
    expect(getPostImageError({ name: "photo.gif", type: "image/gif", size: 100 })).toMatch(/JPG, PNG ou WEBP/);
    expect(getPostImageError({ name: "photo.jpg", type: "image/jpeg", size: maxPostImageSize + 1 })).toMatch(/5 MB/);
  });
});
