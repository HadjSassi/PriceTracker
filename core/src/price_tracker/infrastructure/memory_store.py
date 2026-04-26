from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from price_tracker.application.dto import ProductDraft
from price_tracker.domain.entities.price_snapshot import PriceSnapshot
from price_tracker.domain.entities.product import Product


class MemoryStore:
    def __init__(self) -> None:
        self._products: dict[str, Product] = {}
        self._snapshots: dict[str, list[PriceSnapshot]] = {}

    def create_product(self, draft: ProductDraft) -> Product:
        product = Product(
            id=str(uuid4()),
            title=draft.title,
            url=draft.url,
            description=draft.description,
            image_url=draft.image_url,
            created_at=datetime.now(timezone.utc),
        )
        self._products[product.id] = product
        self._snapshots.setdefault(product.id, [])
        return product

    def list_products(self) -> list[Product]:
        return list(self._products.values())

    def get_product(self, product_id: str) -> Product | None:
        return self._products.get(product_id)

    def list_for_product(self, product_id: str) -> list[PriceSnapshot]:
        return list(self._snapshots.get(product_id, []))

