from typing import Protocol

from celery import shared_task

from app.core.config import settings
from app.infrastructure.files.base64_converter import Base64Converter
from app.infrastructure.storage.file_storage import ImageFileStorage

image_storage = ImageFileStorage()
b64_converter = Base64Converter()


@shared_task
def save_image_task(b64_string: str, filename: str, content_type: str):
    try:
        upload_file = b64_converter.to_upload_file(
            b64_string=b64_string, filename=filename, content_type=content_type
        )
        image_storage.save_file(settings.static_dir / 'label_image', upload_file)
    except Exception as e:
        import logging

        logger = logging.getLogger(__name__)
        logger.exception("Failed to save image via Celery")
        raise e


@shared_task
def delete_image_task(file_path: str):
    try:
        image_storage.delete_file(file_path)
    except Exception as e:
        import logging

        logger = logging.getLogger(__name__)
        logger.exception(f"Failed to delete image via Celery: {file_path}")
        raise e
