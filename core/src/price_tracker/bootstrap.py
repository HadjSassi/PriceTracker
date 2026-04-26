from __future__ import annotations

from dataclasses import dataclass

from price_tracker.application.services.catalog_service import CatalogService
from price_tracker.application.services.dashboard_service import DashboardService
from price_tracker.config import Settings
from price_tracker.infrastructure.persistence.product_repository import (
    ProductRepository,
)
from price_tracker.infrastructure.persistence.session import (
    build_session_factory,
    init_db,
)
from price_tracker.infrastructure.persistence.snapshot_repository import (
    SnapshotRepository,
)


@dataclass(frozen=True)
class Container:
    settings: Settings
    catalog_service: CatalogService
    dashboard_service: DashboardService


def build_container() -> Container:
    settings = Settings.from_env()
    session_factory = build_session_factory(settings.db_url)
    init_db(session_factory)
    product_repository = ProductRepository(session_factory)
    snapshot_repository = SnapshotRepository(session_factory)
    return Container(
        settings=settings,
        catalog_service=CatalogService(product_repository),
        dashboard_service=DashboardService(product_repository, snapshot_repository),
    )



