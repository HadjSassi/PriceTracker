from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import delete, select
from sqlalchemy.orm import sessionmaker

from price_tracker.application.dto import ProductDraft
from price_tracker.domain.entities.product import Product
from price_tracker.infrastructure.persistence.product_model import ProductModel
from price_tracker.infrastructure.persistence.recipe_model import TrackingRecipeModel
from price_tracker.infrastructure.persistence.snapshot_model import PriceSnapshotModel


class ProductRepository:
    def __init__(self, session_factory: sessionmaker) -> None:
        self._session_factory = session_factory

    def create_product(self, draft: ProductDraft) -> Product:
        product = ProductModel(
            id=str(uuid4()),
            title=draft.title,
            url=draft.url,
            description=draft.description,
            image_url=draft.image_url,
            created_at=datetime.now(timezone.utc),
            check_frequency_hours=draft.check_frequency_hours,
        )
        with self._session_factory() as session:
            session.add(product)
            session.commit()
        return self._to_entity(product)

    def list_products(self) -> list[Product]:
        statement = select(ProductModel).order_by(ProductModel.created_at.desc())
        with self._session_factory() as session:
            return [self._to_entity(item) for item in session.scalars(statement)]

    def get_product(self, product_id: str) -> Product | None:
        with self._session_factory() as session:
            model = session.get(ProductModel, product_id)
        return None if model is None else self._to_entity(model)

    def delete_product(self, product_id: str) -> bool:
        with self._session_factory() as session:
            model = session.get(ProductModel, product_id)
            if model is None:
                return False
            session.execute(
                delete(PriceSnapshotModel).where(
                    PriceSnapshotModel.product_id == product_id
                )
            )
            recipe = session.get(TrackingRecipeModel, product_id)
            if recipe is not None:
                session.delete(recipe)
            session.delete(model)
            session.commit()
        return True

    @staticmethod
    def _to_entity(model: ProductModel) -> Product:
        return Product(
            id=model.id,
            title=model.title,
            url=model.url,
            description=model.description,
            image_url=model.image_url,
            created_at=model.created_at,
            check_frequency_hours=model.check_frequency_hours,
        )


