import csv
import sqlite3
from decimal import Decimal
from price_tracker.application.dto import ProductDraft, SnapshotDraft
from price_tracker.domain.entities.recorded_step import RecordedStep
from price_tracker.domain.entities.tracking_recipe import TrackingRecipe
from price_tracker.infrastructure.persistence.product_repository import (
    ProductRepository,
)
from price_tracker.infrastructure.persistence.recipe_repository import (
    TrackingRepository,
)
from price_tracker.infrastructure.persistence.session import (
    build_session_factory,
    init_db,
)
from price_tracker.infrastructure.persistence.snapshot_repository import (
    SnapshotRepository,
)


def test_sqlalchemy_repositories_persist_data(tmp_path) -> None:
    db_url = f"sqlite:///{tmp_path / 'test.db'}"
    session_factory = build_session_factory(db_url)
    init_db(session_factory)

    products = ProductRepository(session_factory)
    snapshots = SnapshotRepository(session_factory)
    recipes = TrackingRepository(session_factory)

    product = products.create_product(
        ProductDraft(title="Test", url="https://example.com")
    )
    snapshots.create_snapshot(
        SnapshotDraft(
            product_id=product.id,
            amount=Decimal("99.99"),
            currency="EUR",
            raw_value="99,99 €",
        )
    )
    recipe = recipes.save_recipe(
        TrackingRecipe(
            product_id=product.id,
            start_url=product.url,
            price_selector=".price",
            steps=[RecordedStep(position=1, action="navigate", url=product.url)],
        )
    )

    assert products.get_product(product.id) is not None
    assert snapshots.list_for_product(product.id)[0].amount == Decimal("99.99")
    assert recipes.get_recipe(product.id) == recipe


def test_delete_product_removes_related_data(tmp_path) -> None:
    db_url = f"sqlite:///{tmp_path / 'test.db'}"
    session_factory = build_session_factory(db_url)
    init_db(session_factory)

    products = ProductRepository(session_factory)
    snapshots = SnapshotRepository(session_factory)
    recipes = TrackingRepository(session_factory)

    product = products.create_product(
        ProductDraft(title="Delete me", url="https://example.com/delete")
    )
    snapshots.create_snapshot(
        SnapshotDraft(
            product_id=product.id,
            amount=Decimal("19.99"),
            currency="EUR",
            raw_value="19,99 EUR",
        )
    )
    recipes.save_recipe(
        TrackingRecipe(
            product_id=product.id,
            start_url=product.url,
            price_selector=".price",
            steps=[RecordedStep(position=1, action="navigate", url=product.url)],
        )
    )

    assert products.delete_product(product.id) is True
    assert products.delete_product(product.id) is False
    assert products.get_product(product.id) is None
    assert snapshots.list_for_product(product.id) == []
    assert recipes.get_recipe(product.id) is None


def test_snapshots_are_appended_to_csv_history(tmp_path) -> None:
    db_url = f"sqlite:///{tmp_path / 'test.db'}"
    session_factory = build_session_factory(db_url)
    init_db(session_factory)

    history_csv = tmp_path / "tracking_history.csv"
    products = ProductRepository(session_factory)
    snapshots = SnapshotRepository(session_factory, history_csv_path=history_csv)

    product = products.create_product(
        ProductDraft(title="CSV history", url="https://example.com/csv")
    )
    snapshots.create_snapshot(
        SnapshotDraft(
            product_id=product.id,
            amount=Decimal("10.50"),
            currency="EUR",
            raw_value="10,50 EUR",
            product_title=product.title,
            product_url=product.url,
        )
    )
    snapshots.create_snapshot(
        SnapshotDraft(
            product_id=product.id,
            amount=Decimal("9.99"),
            currency="EUR",
            raw_value="9,99 EUR",
            product_title=product.title,
            product_url=product.url,
        )
    )

    with history_csv.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 2
    assert rows[0]["amount"] == "10.50"
    assert rows[0]["currency"] == "EUR"
    assert rows[0]["raw_value"] == "10,50 EUR"
    assert rows[0]["product_title"] == "CSV history"
    assert rows[0]["product_url"] == "https://example.com/csv"
    assert rows[1]["amount"] == "9.99"
    assert rows[1]["currency"] == "EUR"
    assert rows[1]["raw_value"] == "9,99 EUR"
    assert rows[1]["product_title"] == "CSV history"
    assert rows[1]["product_url"] == "https://example.com/csv"


def test_init_db_migrates_legacy_products_table(tmp_path) -> None:
    db_path = tmp_path / "legacy.db"
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE products (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                url TEXT NOT NULL,
                description TEXT,
                image_url TEXT,
                created_at TEXT NOT NULL
            )
            """
        )

    session_factory = build_session_factory(f"sqlite:///{db_path}")
    init_db(session_factory)

    with sqlite3.connect(db_path) as conn:
        columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(products)").fetchall()
        }
    assert "check_frequency_hours" in columns



