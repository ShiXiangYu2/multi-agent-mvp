"""Seed data initialization for the service catalog.

Called automatically on application startup if the service catalog is empty.
Can also be invoked standalone via scripts/seed_service_catalog.py.
"""

from __future__ import annotations

import sqlalchemy as sa

from src.database import AsyncSessionLocal
from src.models.service_catalog import ServiceCatalog

SERVICE_CATALOGS = [
    {
        "service_type": "business_registration",
        "name": "工商注册服务",
        "description": "核名、地址挂靠、材料准备、执照下发",
        "priority": "P0",
        "region_scope": "南京",
        "status": "active",
    },
    {
        "service_type": "bookkeeping_tax",
        "name": "代理记账报税服务",
        "description": "专业会计记账、报税、月度财务报告、税务筹划",
        "priority": "P0",
        "region_scope": "南京",
        "status": "active",
    },
    {
        "service_type": "license_permit",
        "name": "资质许可证办理服务",
        "description": "食品经营许可证等行业资质材料准备和审批跟进",
        "priority": "P1",
        "region_scope": "南京",
        "status": "active",
    },
    {
        "service_type": "intellectual_property_legal",
        "name": "知识产权与法律咨询服务",
        "description": "商标注册、专利申请、基础法律风险防控",
        "priority": "P1",
        "region_scope": "南京",
        "status": "active",
    },
    {
        "service_type": "company_change_deregistration",
        "name": "企业变更与注销服务",
        "description": "经营过程中信息变更、疑难注销和后续问题处理",
        "priority": "P1",
        "region_scope": "南京",
        "status": "active",
    },
]


async def seed_service_catalog_if_empty() -> int:
    """Seed the service catalog if no entries exist.

    Returns:
        Number of entries seeded (0 if already populated).
    """
    async with AsyncSessionLocal() as session:
        existing = await session.execute(sa.select(ServiceCatalog).limit(1))
        if existing.scalar_one_or_none():
            return 0

        for item in SERVICE_CATALOGS:
            catalog = ServiceCatalog(**item)
            session.add(catalog)

        await session.commit()
        return len(SERVICE_CATALOGS)
