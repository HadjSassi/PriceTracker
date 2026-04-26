from __future__ import annotations

from dataclasses import dataclass

from price_tracker.domain.entities.recorded_step import RecordedStep


@dataclass(frozen=True)
class TrackingRecipe:
    product_id: str
    start_url: str
    price_selector: str
    steps: list[RecordedStep]

