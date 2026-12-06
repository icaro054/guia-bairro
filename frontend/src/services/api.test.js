import { afterEach, describe, expect, it, vi } from "vitest";

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.resetModules();
});

describe("API base URL", () => {
  it("uses the configured URL without trailing slashes", async () => {
    vi.stubEnv("VITE_API_URL", "https://api.example///");
    const { default: api } = await import("./api");

    expect(api.defaults.baseURL).toBe("https://api.example");
  });

  it("does not substitute a localhost URL when the environment is empty", async () => {
    vi.stubEnv("VITE_API_URL", "");
    const { default: api } = await import("./api");

    expect(api.defaults.baseURL).toBe("");
  });

  it("removes the fixed content type for FormData image uploads", async () => {
    vi.stubGlobal("localStorage", { getItem: vi.fn(() => null) });
    const { default: api } = await import("./api");
    const formData = new FormData();
    formData.append("image", new Blob(["image"], { type: "image/jpeg" }), "post.jpg");
    let requestConfig;

    await api.post("/api/posts", formData, {
      headers: { "Content-Type": "application/json" },
      adapter: async (config) => {
        requestConfig = config;
        return {
          config,
          data: {},
          headers: {},
          status: 201,
          statusText: "Created",
        };
      },
    });

    expect(formData.has("image")).toBe(true);
    expect(requestConfig.data).toBe(formData);
    expect(requestConfig.headers.getContentType()).not.toBe("application/json");
  });
});
