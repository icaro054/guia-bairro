import os

from werkzeug.exceptions import RequestEntityTooLarge


MAX_IMAGE_SIZE = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


class MediaValidationError(ValueError):
    pass


class MediaTooLargeError(RequestEntityTooLarge):
    description = "A imagem deve ter no máximo 5 MB."


class MediaConfigurationError(RuntimeError):
    pass


class MediaUploadError(RuntimeError):
    pass


def _image_format(data):
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def upload_image(file_storage, uploader=None):
    if not file_storage or not file_storage.filename:
        raise MediaValidationError("A imagem é obrigatória.")

    extension = file_storage.filename.rsplit(".", 1)[-1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise MediaValidationError("Formato inválido. Use JPG, JPEG, PNG ou WEBP.")

    stream = file_storage.stream
    try:
        original_position = stream.tell()
    except (AttributeError, OSError):
        original_position = 0
    data = stream.read(MAX_IMAGE_SIZE + 1)
    if len(data) > MAX_IMAGE_SIZE:
        raise MediaTooLargeError()
    if _image_format(data) != ("jpg" if extension == "jpeg" else extension):
        raise MediaValidationError("O conteúdo da imagem não corresponde ao formato informado.")
    stream.seek(original_position)

    if uploader is None:
        if not os.getenv("CLOUDINARY_URL"):
            raise MediaConfigurationError(
                "Configure CLOUDINARY_URL para habilitar o envio de imagens."
            )
        import cloudinary.uploader

        uploader = cloudinary.uploader.upload

    from cloudinary.exceptions import Error as CloudinaryError

    try:
        result = uploader(file_storage, resource_type="image")
    except CloudinaryError as exc:
        raise MediaUploadError("Não foi possível enviar a imagem ao Cloudinary.") from exc
    secure_url = result.get("secure_url") if isinstance(result, dict) else None
    if not secure_url:
        raise MediaConfigurationError("O serviço de mídia não retornou uma URL segura.")
    return secure_url
