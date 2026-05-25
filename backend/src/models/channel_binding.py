"""ChannelBinding ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, ForeignKey, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid


class ChannelBinding(Base):
    """Binding between an external channel and a platform agent."""

    __tablename__ = "channel_bindings"
    __table_args__ = (
        UniqueConstraint("platform", "platform_channel_id", name="uq_channel_binding_platform"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    agent_id: Mapped[str] = mapped_column(
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    platform: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    platform_channel_id: Mapped[str] = mapped_column(String(255), nullable=False)
    routing_strategy: Mapped[str] = mapped_column(
        String(64),
        default="fixed",
        nullable=False,
    )
    config: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    agent: Mapped["Agent"] = relationship(back_populates="channel_bindings")
