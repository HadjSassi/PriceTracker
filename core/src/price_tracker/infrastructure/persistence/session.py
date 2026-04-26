from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from price_tracker.infrastructure.persistence.base import Base


def build_session_factory(db_url: str) -> sessionmaker:
    if db_url.startswith("sqlite:///"):
        Path(db_url.replace("sqlite:///", "", 1)).parent.mkdir(
            parents=True,
            exist_ok=True,
        )
    engine = create_engine(db_url, future=True)
    return sessionmaker(bind=engine, expire_on_commit=False)


def init_db(session_factory: sessionmaker) -> None:
    from price_tracker.infrastructure.persistence import (
        product_model,
        recipe_model,
        snapshot_model,
    )

    _ = (product_model, recipe_model, snapshot_model)
    Base.metadata.create_all(session_factory.kw["bind"])


