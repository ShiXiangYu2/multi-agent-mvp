"""Agent ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid


class Agent(Base):
    """Persisted digital specialist configuration."""

    __tablename__ = "agents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True, index=True)
    role_description: Mapped[str] = mapped_column(Text, nullable=False)
    system_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    runner_type: Mapped[str] = mapped_column(String(32), default="hermes", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="created", nullable=False, index=True)
    model_profile_id: Mapped[str | None] = mapped_column(
        ForeignKey("model_profiles.id", ondelete="SET NULL"),
        nullable=True,
    )
    toolset_profile_id: Mapped[str | None] = mapped_column(
        ForeignKey("toolset_profiles.id", ondelete="SET NULL"),
        nullable=True,
    )
    knowledge_base_ids: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    hermes_config: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    model_profile: Mapped["ModelProfile | None"] = relationship(back_populates="agents")
    toolset_profile: Mapped["ToolsetProfile | None"] = relationship(back_populates="agents")
    channel_bindings: Mapped[list["ChannelBinding"]] = relationship(
        back_populates="agent",
        cascade="all, delete-orphan",
    )
