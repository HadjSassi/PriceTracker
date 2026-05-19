from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from price_tracker.domain.entities.recorded_step import RecordedStep


@dataclass(frozen=True)
class ProductDraft:
    title: str
    url: str
    description: str | None = None
    image_url: str | None = None
    check_frequency_hours: int = 24


@dataclass(frozen=True)
class SnapshotDraft:
    product_id: str
    amount: Decimal
    currency: str
    raw_value: str
    product_title: str | None = None
    product_url: str | None = None


@dataclass(frozen=True)
class ParsedPrice:
    amount: Decimal
    currency: str
    raw_value: str


@dataclass(frozen=True)
class RecordedRecipeDraft:
    start_url: str
    price_selector: str
    steps: list[RecordedStep]


@dataclass(frozen=True)
class DashboardItem:
    product_id: str
    title: str
    latest_price: Decimal | None
    currency: str | None
    points: list[float]
    snapshot_count: int
    has_recipe: bool



