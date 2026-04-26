from __future__ import annotations

from price_tracker.application.contracts import ProductGateway, SnapshotGateway
from price_tracker.application.dto import DashboardItem


class DashboardService:
    def __init__(
        self,
        product_gateway: ProductGateway,
        snapshot_gateway: SnapshotGateway,
    ) -> None:
        self._product_gateway = product_gateway
        self._snapshot_gateway = snapshot_gateway

    def build_items(self) -> list[DashboardItem]:
        items: list[DashboardItem] = []
        for product in self._product_gateway.list_products():
            snapshots = self._snapshot_gateway.list_for_product(product.id)
            latest = snapshots[-1] if snapshots else None
            items.append(
                DashboardItem(
                    product_id=product.id,
                    title=product.title,
                    latest_price=latest.amount if latest else None,
                    currency=latest.currency if latest else None,
                    points=[float(item.amount) for item in snapshots],
                )
            )
        return items

