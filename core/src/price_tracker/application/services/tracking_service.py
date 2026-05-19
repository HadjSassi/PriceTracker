from __future__ import annotations

from urllib.parse import urlparse

from price_tracker.application.contracts import (
    BrowserGateway,
    ProductGateway,
    TrackingGateway,
)
from price_tracker.domain.entities.tracking_recipe import TrackingRecipe


class TrackingService:
    def __init__(
        self,
        product_gateway: ProductGateway,
        tracking_gateway: TrackingGateway,
        browser_gateway: BrowserGateway,
    ) -> None:
        self._product_gateway = product_gateway
        self._tracking_gateway = tracking_gateway
        self._browser_gateway = browser_gateway

    def record_recipe(self, product_id: str) -> TrackingRecipe:
        product = self._product_gateway.get_product(product_id)
        if product is None:
            raise ValueError("Produit introuvable")
        start_url = self._normalize_url(product.url)
        recorded = self._browser_gateway.record_recipe(start_url)
        recipe = TrackingRecipe(
            product_id=product_id,
            start_url=recorded.start_url,
            price_selector=recorded.price_selector,
            steps=recorded.steps,
        )
        return self._tracking_gateway.save_recipe(recipe)

    def get_recipe(self, product_id: str) -> TrackingRecipe | None:
        return self._tracking_gateway.get_recipe(product_id)

    @staticmethod
    def _normalize_url(url: str) -> str:
        candidate = url.strip()
        if not candidate:
            raise ValueError("URL du produit invalide: valeur vide.")
        if "://" not in candidate:
            candidate = f"https://{candidate}"
        parsed = urlparse(candidate)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError(
                "URL du produit invalide. Exemple attendu: https://www.tunisair.com"
            )
        return candidate


