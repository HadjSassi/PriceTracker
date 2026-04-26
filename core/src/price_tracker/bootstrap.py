from __future__ import annotations

from dataclasses import dataclass

from price_tracker.application.services.catalog_service import CatalogService
from price_tracker.application.services.dashboard_service import DashboardService
from price_tracker.config import Settings
from price_tracker.infrastructure.memory_store import MemoryStore


@dataclass(frozen=True)
class Container:
    settings: Settings
    catalog_service: CatalogService
    dashboard_service: DashboardService


def build_container() -> Container:
    settings = Settings.from_env()
    store = MemoryStore()
    return Container(
        settings=settings,
        catalog_service=CatalogService(store),
        dashboard_service=DashboardService(store, store),
    )

