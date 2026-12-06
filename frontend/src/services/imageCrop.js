export function cropImage(imageUrl, area, originalFile) {
  if (
    !area
    || !Number.isFinite(area.x)
    || !Number.isFinite(area.y)
    || !Number.isFinite(area.width)
    || !Number.isFinite(area.height)
    || area.width <= 0
    || area.height <= 0
  ) {
    return Promise.resolve(originalFile);
  }

  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => {
      const canvas = document.createElement("canvas");
      canvas.width = Math.max(1, Math.round(area.width));
      canvas.height = Math.max(1, Math.round(area.height));
      const context = canvas.getContext("2d");
      if (!context) {
        reject(new Error("Não foi possível recortar a imagem."));
        return;
      }
      context.drawImage(image, area.x, area.y, area.width, area.height, 0, 0, area.width, area.height);
      canvas.toBlob((blob) => {
        if (!blob) {
          reject(new Error("Não foi possível gerar a imagem recortada."));
          return;
        }
        const extensions = {
          "image/jpeg": "jpg",
          "image/png": "png",
          "image/webp": "webp",
        };
        const extension = extensions[blob.type];
        if (!extension || blob.size === 0) {
          reject(new Error("Não foi possível gerar a imagem recortada."));
          return;
        }
        resolve(new File([blob], `post.${extension}`, { type: blob.type }));
      }, "image/jpeg", 0.92);
    };
    image.onerror = () => reject(new Error("Não foi possível abrir a imagem selecionada."));
    image.src = imageUrl;
  });
}
