from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True)
class PriceSnapshot:
    id: str
    product_id: str
    amount: Decimal
    currency: str
    raw_value: str
    recorded_at: datetime

