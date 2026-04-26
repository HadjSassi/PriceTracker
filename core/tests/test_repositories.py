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



