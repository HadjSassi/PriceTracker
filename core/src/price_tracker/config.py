from __future__ import annotations

from dataclasses import dataclass
from os import getenv
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    db_url: str
    runtime_dir: Path
    data_dir: Path
    browser_navigation_timeout_ms: int
    browser_action_timeout_ms: int
    browser_load_state_timeout_ms: int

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
            browser_navigation_timeout_ms=int(
                getenv("PRICE_TRACKER_BROWSER_NAV_TIMEOUT_MS", "120000")
            ),
            browser_action_timeout_ms=int(
                getenv("PRICE_TRACKER_BROWSER_ACTION_TIMEOUT_MS", "30000")
            ),
            browser_load_state_timeout_ms=int(
                getenv("PRICE_TRACKER_BROWSER_LOAD_TIMEOUT_MS", "15000")
            ),
        )


