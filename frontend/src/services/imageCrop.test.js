import { afterEach, describe, expect, it, vi } from "vitest";

import { cropImage } from "./imageCrop";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("image cropping", () => {
  it("uses the original file when crop pixels are not ready", async () => {
    const originalFile = new Blob(["image"], { type: "image/png" });
    const ImageMock = vi.fn(() => {
      throw new Error("Image should not be loaded without crop pixels");
    });
    vi.stubGlobal("Image", ImageMock);

    await expect(cropImage("blob:original", null, originalFile)).resolves.toBe(originalFile);
    expect(ImageMock).not.toHaveBeenCalled();
  });

  it("returns a non-empty cropped file with the output blob's matching extension and MIME", async () => {
    const outputBlob = new Blob(["pixels"], { type: "image/png" });
    const context = { drawImage: vi.fn() };
    const canvas = {
      getContext: vi.fn(() => context),
      toBlob: vi.fn((callback) => callback(outputBlob)),
    };
    class ImageMock {
      set src(_url) {
        this.onload();
      }
    }
    vi.stubGlobal("Image", ImageMock);
    vi.stubGlobal("document", { createElement: vi.fn(() => canvas) });

    const cropped = await cropImage(
      "blob:original",
      { x: 0, y: 0, width: 10, height: 10 },
      new File(["original"], "original.jpg", { type: "image/jpeg" }),
    );

    expect(cropped).toBeInstanceOf(File);
    expect(cropped.name).toBe("post.png");
    expect(cropped.type).toBe("image/png");
    expect(cropped.size).toBeGreaterThan(0);
    expect(context.drawImage).toHaveBeenCalledOnce();
    expect(canvas.toBlob).toHaveBeenCalledWith(expect.any(Function), "image/jpeg", 0.92);
  });
});
