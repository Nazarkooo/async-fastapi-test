import logging

from app.core.config import settings

logging.basicConfig(
    level=settings.log_level.value,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    force=True,
)
