from __future__ import annotations

from typing import Protocol

from price_tracker.application.dto import ProductDraft
from price_tracker.domain.entities.price_snapshot import PriceSnapshot
from price_tracker.domain.entities.product import Product


class ProductGateway(Protocol):
    def create_product(self, draft: ProductDraft) -> Product: ...

    def list_products(self) -> list[Product]: ...

    def get_product(self, product_id: str) -> Product | None: ...


class SnapshotGateway(Protocol):
    def list_for_product(self, product_id: str) -> list[PriceSnapshot]: ...

