import uuid
from uuid import UUID

from sqlalchemy import Uuid
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base model with timestamp fields that all models can inherit from."""

    id: Mapped[UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4, index=True
    )
    __abstract__ = True
