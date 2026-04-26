from __future__ import annotations

from dataclasses import dataclass
from os import getenv
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    db_url: str
    runtime_dir: Path
    data_dir: Path

    @classmethod
    def from_env(cls) -> "Settings":
        runtime_dir = Path(getenv("PRICE_TRACKER_RUNTIME_DIR", "core/runtime"))
        data_dir = Path("core/data")
        runtime_dir.mkdir(parents=True, exist_ok=True)
        data_dir.mkdir(parents=True, exist_ok=True)
        return cls(
            db_url=getenv("PRICE_TRACKER_DB_URL", "sqlite:///core/data/price_tracker.db"),
            runtime_dir=runtime_dir,
            data_dir=data_dir,
        )


