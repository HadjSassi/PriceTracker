from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RecordedStep:
    position: int
    action: str
    selector: str | None = None
    value: str | None = None
    url: str | None = None

