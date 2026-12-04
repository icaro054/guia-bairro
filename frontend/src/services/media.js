export const maxPostImageSize = 5 * 1024 * 1024;

const allowedTypes = new Set(["image/jpeg", "image/png", "image/webp"]);

export function getPostImageError(file) {
  if (!file || !allowedTypes.has(file.type) || !/\.(jpe?g|png|webp)$/i.test(file.name)) {
    return "Selecione uma imagem JPG, PNG ou WEBP.";
  }
  if (file.size > maxPostImageSize) return "A imagem deve ter no máximo 5 MB.";
  return "";
}
