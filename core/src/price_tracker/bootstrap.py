from __future__ import annotations

from dataclasses import dataclass

from price_tracker.application.services.catalog_service import CatalogService
from price_tracker.application.services.dashboard_service import DashboardService
from price_tracker.application.services.monitoring_service import MonitoringService
from price_tracker.application.services.price_parser import PriceParser
from price_tracker.application.services.tracking_service import TrackingService
from price_tracker.config import Settings
from price_tracker.infrastructure.browser.playwright_gateway import PlaywrightGateway
from price_tracker.infrastructure.persistence.product_repository import (
    ProductRepository,
)
from price_tracker.infrastructure.persistence.recipe_repository import (
    TrackingRepository,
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
    tracking_service: TrackingService
    monitoring_service: MonitoringService


def build_container() -> Container:
    settings = Settings.from_env()
    session_factory = build_session_factory(settings.db_url)
    init_db(session_factory)
    product_repository = ProductRepository(session_factory)
    tracking_repository = TrackingRepository(session_factory)
    snapshot_repository = SnapshotRepository(
        session_factory,
        history_csv_path=settings.data_dir / "tracking_history.csv",
    )
    browser_gateway = PlaywrightGateway(
        settings.runtime_dir,
        navigation_timeout_ms=settings.browser_navigation_timeout_ms,
        action_timeout_ms=settings.browser_action_timeout_ms,
        load_state_timeout_ms=settings.browser_load_state_timeout_ms,
    )
    tracking_service = TrackingService(
        product_repository,
        tracking_repository,
        browser_gateway,
    )
    monitoring_service = MonitoringService(
        tracking_repository,
        snapshot_repository,
        browser_gateway,
        PriceParser(),
        product_repository,
    )
    return Container(
        settings=settings,
        catalog_service=CatalogService(product_repository),
        dashboard_service=DashboardService(
            product_repository,
            snapshot_repository,
            tracking_repository,
        ),
        tracking_service=tracking_service,
        monitoring_service=monitoring_service,
    )





