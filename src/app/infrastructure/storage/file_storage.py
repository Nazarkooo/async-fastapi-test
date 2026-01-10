import logging
import shutil
import uuid
from abc import ABC, abstractmethod
from pathlib import Path

from fastapi import UploadFile

from app.core.config import settings
from app.core.exceptions.common import ValidationError

logger = logging.getLogger(__file__)


class BaseFileStorage(ABC):

    ALLOWED_EXTENSIONS: set[str]
    MAX_FILE_SIZE: int

    def __init__(self, base_dir: Path = settings.static_dir) -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _generate_unique_filename(self, original_filename: str) -> str:
        ext = Path(original_filename).suffix.lower()
        unique_id = uuid.uuid4().hex[:12]
        return f"{unique_id}{ext}"

    @abstractmethod
    def _validate_file(self, file: UploadFile) -> None:
        pass

    async def save_file(self, dir_name: str, file: UploadFile) -> str:
        self._validate_file(file)

        safe_dir = Path(dir_name).name
        org_dir = self.base_dir / safe_dir
        org_dir.mkdir(parents=True, exist_ok=True)

        safe_filename = self._generate_unique_filename(file.filename or "file")
        file_path = org_dir / safe_filename

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(
            f"File saved: {safe_dir}/{safe_filename}, original: {file.filename}"
        )
        return f"{safe_dir}/{safe_filename}"

    def delete_file(self, file_path: Path | str) -> bool:
        try:
            full_path = self.base_dir / file_path
            if full_path.exists() and full_path.is_relative_to(self.base_dir):
                full_path.unlink()
                logger.info(f"File deleted: {file_path}")
                return True
        except Exception as e:
            logger.warning(f"Failed to delete file: {file_path}, error: {str(e)}")
        return False


class ImageFileStorage(BaseFileStorage):
    ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
    MAX_FILE_SIZE = 5 * 1024 * 1024

    def _validate_file(self, file: UploadFile) -> None:
        try:
            ext = (file.filename or "").lower()
            if not any(ext.endswith(e) for e in self.ALLOWED_EXTENSIONS):
                raise ValidationError("Unsupported image file extension")

            file.file.seek(0, 2)
            size = file.file.tell()
            file.file.seek(0)

            if size > self.MAX_FILE_SIZE:
                raise ValidationError("Image file is too large")

        except ValidationError:
            raise
        except Exception:
            logger.exception("Unexpected error during image validation")
            raise ValidationError("Invalid image file")
