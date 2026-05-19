from __future__ import annotations

from price_tracker.application.contracts import (
    BrowserGateway,
    ProductGateway,
    SnapshotGateway,
    TrackingGateway,
)
from price_tracker.application.dto import SnapshotDraft
from price_tracker.application.services.price_parser import PriceParser
from price_tracker.domain.entities.price_snapshot import PriceSnapshot


class MonitoringService:
    def __init__(
        self,
        tracking_gateway: TrackingGateway,
        snapshot_gateway: SnapshotGateway,
        browser_gateway: BrowserGateway,
        price_parser: PriceParser,
        product_gateway: ProductGateway,
    ) -> None:
        self._tracking_gateway = tracking_gateway
        self._snapshot_gateway = snapshot_gateway
        self._browser_gateway = browser_gateway
        self._price_parser = price_parser
        self._product_gateway = product_gateway

    def collect_snapshot(self, product_id: str) -> PriceSnapshot:
        recipe = self._tracking_gateway.get_recipe(product_id)
        if recipe is None:
            raise ValueError("Aucune recette de tracking n'est enregistrée")
        raw_value = self._browser_gateway.extract_price(recipe)
        parsed = self._price_parser.parse(raw_value)

        # Récupérer les infos du produit
        product = self._product_gateway.get_product(product_id)

        return self._snapshot_gateway.create_snapshot(
            SnapshotDraft(
                product_id=product_id,
                amount=parsed.amount,
                currency=parsed.currency,
                raw_value=parsed.raw_value,
                product_title=product.title if product else None,
                product_url=product.url if product else None,
            )
        )

    def list_snapshots(self, product_id: str) -> list[PriceSnapshot]:
        return self._snapshot_gateway.list_for_product(product_id)


