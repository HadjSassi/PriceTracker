from __future__ import annotations

from urllib.parse import urlparse

from price_tracker.application.contracts import ProductGateway
from price_tracker.application.dto import ProductDraft
from price_tracker.domain.entities.product import Product


class CatalogService:
    def __init__(self, product_gateway: ProductGateway) -> None:
        self._product_gateway = product_gateway

    def create_product(self, draft: ProductDraft) -> Product:
        normalized_draft = ProductDraft(
            title=draft.title,
            url=self._normalize_url(draft.url),
            description=draft.description,
            image_url=draft.image_url,
            check_frequency_hours=draft.check_frequency_hours,
        )
        return self._product_gateway.create_product(normalized_draft)

    def list_products(self) -> list[Product]:
        return self._product_gateway.list_products()

    def get_product(self, product_id: str) -> Product | None:
        return self._product_gateway.get_product(product_id)

    def delete_product(self, product_id: str) -> bool:
        return self._product_gateway.delete_product(product_id)

    @staticmethod
    def _normalize_url(url: str) -> str:
        candidate = url.strip()
        if not candidate:
            raise ValueError("L'URL du produit est obligatoire.")
        if "://" not in candidate:
            candidate = f"https://{candidate}"
        parsed = urlparse(candidate)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError(
                "URL invalide. Exemple attendu: https://www.example.com"
            )
        return candidate

