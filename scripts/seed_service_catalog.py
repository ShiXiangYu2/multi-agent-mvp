"""Seed the service catalog with the 5 standard service lines for MVP.

Standalone runner; the same logic runs automatically on backend startup.

Usage:
    cd backend && python ../scripts/seed_service_catalog.py
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Ensure backend src is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend" / "src"))

from src.database import init_database
from src.seed import seed_service_catalog_if_empty


async def seed() -> None:
    """Run the seed."""
    await init_database()
    count = await seed_service_catalog_if_empty()
    if count:
        print(f"Seeded {count} service catalog entries.")
    else:
        print("Service catalog already seeded, skipping.")


if __name__ == "__main__":
    asyncio.run(seed())
