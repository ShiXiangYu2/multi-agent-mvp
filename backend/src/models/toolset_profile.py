"""ToolsetProfile ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base
from src.models.types import generate_uuid


class ToolsetProfile(Base):
    """Tool and guardrail configuration bound to one or more agents."""

    __tablename__ = "toolset_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True, index=True)
    enabled_toolsets: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    disabled_toolsets: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    guardrails_config: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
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

    agents: Mapped[list["Agent"]] = relationship(back_populates="toolset_profile")
