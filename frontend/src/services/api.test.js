import { afterEach, describe, expect, it, vi } from "vitest";

afterEach(() => {
  vi.unstubAllEnvs();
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
});
