"""API router registration."""

from __future__ import annotations

import logging

from fastapi import APIRouter

from src.api.v1.ai_assistant import router as ai_assistant_router
from src.api.v1.agents import router as agents_router
from src.api.v1.chat import router as chat_router
from src.api.v1.customer_companies import router as customer_companies_router
from src.api.v1.knowledge_bases import router as knowledge_bases_router
from src.api.v1.materials import router as materials_router
from src.api.v1.materials_aggregate import router as materials_aggregate_router
from src.api.v1.model_profiles import router as model_profiles_router
from src.api.v1.reminders import router as reminders_router
from src.api.v1.reports import router as reports_router
from src.api.v1.service_catalog import router as service_catalog_router
from src.api.v1.service_orders import router as service_orders_router
from src.api.v1.settings import router as settings_router
from src.api.v1.toolset_profiles import router as toolset_profiles_router

logger = logging.getLogger(__name__)

# runtime router requires vendored .hermes/ directory — skip if not present
_runtime_router = None
try:
    from src.api.v1.runtime import router as _runtime_router
except RuntimeError:
    logger.warning("runtime router skipped: .hermes/ not found")

api_router = APIRouter()
api_router.include_router(ai_assistant_router)
api_router.include_router(agents_router)
api_router.include_router(chat_router)
api_router.include_router(customer_companies_router)
api_router.include_router(knowledge_bases_router)
api_router.include_router(materials_router)
api_router.include_router(materials_aggregate_router)
api_router.include_router(model_profiles_router)
api_router.include_router(reminders_router)
api_router.include_router(reports_router)
if _runtime_router:
    api_router.include_router(_runtime_router)
api_router.include_router(service_catalog_router)
api_router.include_router(service_orders_router)
api_router.include_router(settings_router)
api_router.include_router(toolset_profiles_router)
