from __future__ import annotations

from price_tracker.application.contracts import ProductGateway
from price_tracker.application.dto import ProductDraft
from price_tracker.domain.entities.product import Product


class CatalogService:
    def __init__(self, product_gateway: ProductGateway) -> None:
        self._product_gateway = product_gateway

    def create_product(self, draft: ProductDraft) -> Product:
        return self._product_gateway.create_product(draft)

    def list_products(self) -> list[Product]:
        return self._product_gateway.list_products()

    def get_product(self, product_id: str) -> Product | None:
        return self._product_gateway.get_product(product_id)

