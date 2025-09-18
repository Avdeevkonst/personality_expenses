import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, String
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column


class Base(AsyncAttrs, DeclarativeBase): ...


def now_w_utc() -> datetime:
    return datetime.now(UTC)


class TimestampMixin:
    """
    Mixin for timestamp fields.
    """

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_w_utc)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        onupdate=now_w_utc,
        nullable=True,
    )


class PrimaryKeyUUID:
    """
    Mixin for primary key UUID field.
    """

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)


class Comment:
    comment: Mapped[str] = mapped_column(String(50), nullable=True)


class General(Base, PrimaryKeyUUID, TimestampMixin):
    """
    Abstract base class for all models.
    """

    __abstract__ = True

    @declared_attr  # pyright: ignore[reportArgumentType]
    @classmethod
    def __tablename__(cls):
        return cls.__name__.lower()
