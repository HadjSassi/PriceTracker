from price_tracker.bootstrap import build_container


def test_build_container_returns_services() -> None:
    container = build_container()
    assert container.catalog_service is not None
    assert container.dashboard_service is not None
    assert container.tracking_service is not None
    assert container.monitoring_service is not None


