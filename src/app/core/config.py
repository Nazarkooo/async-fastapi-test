import enum
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class LogLevel(str, enum.Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    FATAL = "FATAL"


class Settings(BaseSettings):
    # DB settings
    db_host: str
    db_port: int
    db_password: str
    db_user: str
    db_name: str
    db_auto_create: bool = True

    # Server settings
    server_host: str = '127.0.0.1'
    server_port: int = 8000
    server_reload: bool = True

    # CORS settings
    cors_allowed_origins: str = "https://web.orangegis.com,http://localhost:5173"

    # Celery settings
    celery_enabled: bool = False
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"
    celery_task_always_eager: bool = False

    # Folders
    app_root: Path = Path(__file__).parent.parent

    # Common
    log_level: LogLevel = LogLevel.INFO
    static_dir_name: str = "static"
    static_dir: Path = app_root.parent / static_dir_name

    model_config = SettingsConfigDict(
        env_file=Path(app_root.parent, '.env'),
        env_file_encoding="utf-8",
        extra="ignore",
        env_prefix='APP_',
        case_sensitive=False,
    )

    @property
    def cors_list(self) -> list[str]:
        return self.cors_allowed_origins.split(",")

    @property
    def database_url_async(self) -> str:
        # postgresql+asyncpg://postgres:postgres@localhost:5432/sa
        return (
            f"postgresql+asyncpg://"
            f"{self.db_user}:"
            f"{self.db_password}@"
            f"{self.db_host}:"
            f"{self.db_port}/"
            f"{self.db_name}"
        )


settings = Settings()
