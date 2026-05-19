from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine, inspect, text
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
    engine = session_factory.kw["bind"]
    Base.metadata.create_all(engine)
    _migrate_products_check_frequency_hours(engine)


def _migrate_products_check_frequency_hours(engine) -> None:
    if engine.dialect.name != "sqlite":
        return
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    if "products" not in tables:
        return
    column_names = {column["name"] for column in inspector.get_columns("products")}
    if "check_frequency_hours" in column_names:
        return
    with engine.begin() as connection:
        connection.execute(
            text(
                "ALTER TABLE products "
                "ADD COLUMN check_frequency_hours INTEGER NOT NULL DEFAULT 24"
            )
        )


