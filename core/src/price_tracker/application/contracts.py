from __future__ import annotations

from typing import Protocol

from price_tracker.application.dto import (
    ProductDraft,
    RecordedRecipeDraft,
    SnapshotDraft,
)
from price_tracker.domain.entities.price_snapshot import PriceSnapshot
from price_tracker.domain.entities.product import Product
from price_tracker.domain.entities.tracking_recipe import TrackingRecipe


class ProductGateway(Protocol):
    def create_product(self, draft: ProductDraft) -> Product: ...

    def list_products(self) -> list[Product]: ...

    def get_product(self, product_id: str) -> Product | None: ...

    def delete_product(self, product_id: str) -> bool: ...


class SnapshotGateway(Protocol):
    def create_snapshot(self, draft: SnapshotDraft) -> PriceSnapshot: ...

    def list_for_product(self, product_id: str) -> list[PriceSnapshot]: ...


class TrackingGateway(Protocol):
    def save_recipe(self, recipe: TrackingRecipe) -> TrackingRecipe: ...

    def get_recipe(self, product_id: str) -> TrackingRecipe | None: ...


class BrowserGateway(Protocol):
    def record_recipe(self, start_url: str) -> RecordedRecipeDraft: ...

    def extract_price(self, recipe: TrackingRecipe) -> str: ...



