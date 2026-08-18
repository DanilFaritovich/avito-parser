from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Query(Base):
    __tablename__ = "queries"

    id: Mapped[int] = mapped_column(
        primary_key=True,
    )

    value: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
    )

    is_parsed: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    parsed_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now(timezone.utc),
        nullable=False,
    )