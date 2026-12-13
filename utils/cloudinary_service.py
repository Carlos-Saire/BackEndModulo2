# Servicio para subir y borrar imágenes en Cloudinary.
import os
import cloudinary
import cloudinary.uploader

ALLOWED_MIMETYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB


def init_cloudinary():
    cloudinary.config(
        cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
        api_key=os.getenv("CLOUDINARY_API_KEY"),
        api_secret=os.getenv("CLOUDINARY_API_SECRET"),
        secure=True,
    )


def upload_image(file, folder: str = "products"):
    """Sube un archivo (FileStorage de Flask). Devuelve (secure_url, public_id).
    Lanza ValueError si el archivo no es válido."""
    if file.mimetype not in ALLOWED_MIMETYPES:
        raise ValueError("Formato no permitido. Usa JPG, PNG, WEBP o GIF")

    file.stream.seek(0, os.SEEK_END)
    size = file.stream.tell()
    file.stream.seek(0)
    if size > MAX_IMAGE_SIZE:
        raise ValueError("La imagen supera los 5 MB")

    result = cloudinary.uploader.upload(file.stream, folder=folder, resource_type="image")
    return result["secure_url"], result["public_id"]


def delete_image(public_id: str | None):
    if public_id:
        cloudinary.uploader.destroy(public_id, resource_type="image")
