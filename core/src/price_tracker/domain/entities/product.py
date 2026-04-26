from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Product:
    id: str
    title: str
    url: str
    description: str | None
    image_url: str | None
    created_at: datetime
    check_frequency_hours: int = 24

