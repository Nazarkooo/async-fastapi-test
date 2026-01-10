import base64
import io
import logging

import filetype
from fastapi import UploadFile

logger = logging.getLogger(__name__)


class Base64Converter:
    def __init__(self, default_filename: str | None = "file"):
        self.default_filename = default_filename

    def to_upload_file(
        self,
        b64_string: str,
        filename: str | None = None,
        content_type: str | None = None,
    ) -> UploadFile:
        try:
            file_bytes = base64.b64decode(b64_string)
        except Exception as e:
            logger.exception("Failed to decode base64 string")
            raise ValueError("Invalid base64 string") from e

        kind = filetype.guess(file_bytes)
        detected_type = kind.mime if kind else None
        final_type = content_type or detected_type or "application/octet-stream"

        final_filename = filename or self.default_filename
        upload_file = UploadFile(filename=final_filename, file=io.BytesIO(file_bytes))
        upload_file.content_type = final_type
        return upload_file
