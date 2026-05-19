from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

import pytest

from price_tracker.application.dto import (
    ProductDraft,
    RecordedRecipeDraft,
    SnapshotDraft,
)
from price_tracker.application.services.monitoring_service import MonitoringService
from price_tracker.application.services.price_parser import PriceParser
from price_tracker.application.services.tracking_service import TrackingService
from price_tracker.domain.entities.price_snapshot import PriceSnapshot
from price_tracker.domain.entities.product import Product
from price_tracker.domain.entities.recorded_step import RecordedStep
from price_tracker.domain.entities.tracking_recipe import TrackingRecipe


class FakeProductGateway:
    def __init__(self, product: Product) -> None:
        self._product = product

    def create_product(self, draft: ProductDraft) -> Product:
        return self._product

    def list_products(self) -> list[Product]:
        return [self._product]

    def get_product(self, product_id: str) -> Product | None:
        return self._product if product_id == self._product.id else None

    def delete_product(self, product_id: str) -> bool:
        return product_id == self._product.id


class FakeTrackingGateway:
    def __init__(self) -> None:
        self.recipe: TrackingRecipe | None = None

    def save_recipe(self, recipe: TrackingRecipe) -> TrackingRecipe:
        self.recipe = recipe
        return recipe

    def get_recipe(self, product_id: str) -> TrackingRecipe | None:
        if self.recipe and self.recipe.product_id == product_id:
            return self.recipe
        return None


class FakeSnapshotGateway:
    def __init__(self) -> None:
        self.snapshots: list[PriceSnapshot] = []

    def create_snapshot(self, draft: SnapshotDraft) -> PriceSnapshot:
        snapshot = PriceSnapshot(
            id="snapshot-1",
            product_id=draft.product_id,
            amount=draft.amount,
            currency=draft.currency,
            raw_value=draft.raw_value,
            recorded_at=datetime.now(timezone.utc),
        )
        self.snapshots.append(snapshot)
        return snapshot

    def list_for_product(self, product_id: str) -> list[PriceSnapshot]:
        return [item for item in self.snapshots if item.product_id == product_id]


@dataclass
class FakeBrowserGateway:
    recorded: RecordedRecipeDraft
    raw_price: str

    def record_recipe(self, start_url: str) -> RecordedRecipeDraft:
        assert start_url == self.recorded.start_url
        return self.recorded

    def extract_price(self, recipe: TrackingRecipe) -> str:
        assert recipe.price_selector == self.recorded.price_selector
        return self.raw_price


def build_product() -> Product:
    return Product(
        id="product-1",
        title="Test product",
        url="https://example.com/product",
        description=None,
        image_url=None,
        created_at=datetime.now(timezone.utc),
    )


def test_tracking_service_records_recipe() -> None:
    product = build_product()
    browser = FakeBrowserGateway(
        recorded=RecordedRecipeDraft(
            start_url=product.url,
            price_selector=".price",
            steps=[RecordedStep(position=1, action="navigate", url=product.url)],
        ),
        raw_price="99,99 €",
    )
    tracking_gateway = FakeTrackingGateway()
    service = TrackingService(
        FakeProductGateway(product),
        tracking_gateway,
        browser,
    )

    recipe = service.record_recipe(product.id)

    assert recipe.product_id == product.id
    assert tracking_gateway.get_recipe(product.id) == recipe


def test_monitoring_service_creates_snapshot() -> None:
    product = build_product()
    tracking_gateway = FakeTrackingGateway()
    tracking_gateway.save_recipe(
        TrackingRecipe(
            product_id=product.id,
            start_url=product.url,
            price_selector=".price",
            steps=[RecordedStep(position=1, action="navigate", url=product.url)],
        )
    )
    snapshot_gateway = FakeSnapshotGateway()
    browser = FakeBrowserGateway(
        recorded=RecordedRecipeDraft(
            start_url=product.url,
            price_selector=".price",
            steps=[],
        ),
        raw_price="99,99 €",
    )
    service = MonitoringService(
        tracking_gateway,
        snapshot_gateway,
        browser,
        PriceParser(),
        FakeProductGateway(product),
    )

    snapshot = service.collect_snapshot(product.id)

    assert snapshot.amount == Decimal("99.99")
    assert snapshot_gateway.list_for_product(product.id)[0] == snapshot


def test_tracking_service_normalizes_url_without_scheme() -> None:
    product = Product(
        id="product-2",
        title="No scheme",
        url="www.example.com/product",
        description=None,
        image_url=None,
        created_at=datetime.now(timezone.utc),
    )
    browser = FakeBrowserGateway(
        recorded=RecordedRecipeDraft(
            start_url="https://www.example.com/product",
            price_selector=".price",
            steps=[
                RecordedStep(
                    position=1,
                    action="navigate",
                    url="https://www.example.com/product",
                )
            ],
        ),
        raw_price="99,99 €",
    )
    service = TrackingService(
        FakeProductGateway(product),
        FakeTrackingGateway(),
        browser,
    )

    recipe = service.record_recipe(product.id)

    assert recipe.start_url == "https://www.example.com/product"


def test_tracking_service_rejects_empty_url() -> None:
    product = Product(
        id="product-3",
        title="Empty URL",
        url="   ",
        description=None,
        image_url=None,
        created_at=datetime.now(timezone.utc),
    )
    browser = FakeBrowserGateway(
        recorded=RecordedRecipeDraft(
            start_url="https://example.com",
            price_selector=".price",
            steps=[],
        ),
        raw_price="99,99 €",
    )
    service = TrackingService(
        FakeProductGateway(product),
        FakeTrackingGateway(),
        browser,
    )

    with pytest.raises(ValueError, match="URL du produit invalide"):
        service.record_recipe(product.id)


