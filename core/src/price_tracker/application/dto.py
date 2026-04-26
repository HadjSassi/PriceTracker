from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ProductDraft:
    title: str
    url: str
    description: str | None = None
    image_url: str | None = None


@dataclass(frozen=True)
class SnapshotDraft:
    product_id: str
    amount: Decimal
    currency: str
    raw_value: str


@dataclass(frozen=True)
class DashboardItem:
    product_id: str
    title: str
    latest_price: Decimal | None
    currency: str | None
    points: list[float]


