from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import sessionmaker

from price_tracker.domain.entities.recorded_step import RecordedStep
from price_tracker.domain.entities.tracking_recipe import TrackingRecipe
from price_tracker.infrastructure.persistence.recipe_model import (
    RecordedStepModel,
    TrackingRecipeModel,
)


class TrackingRepository:
    def __init__(self, session_factory: sessionmaker) -> None:
        self._session_factory = session_factory

    def save_recipe(self, recipe: TrackingRecipe) -> TrackingRecipe:
        with self._session_factory() as session:
            model = session.get(TrackingRecipeModel, recipe.product_id)
            if model is None:
                model = TrackingRecipeModel(
                    product_id=recipe.product_id,
                    start_url=recipe.start_url,
                    price_selector=recipe.price_selector,
                    created_at=datetime.now(timezone.utc),
                )
                session.add(model)
            else:
                model.start_url = recipe.start_url
                model.price_selector = recipe.price_selector
                model.steps.clear()
            model.steps.extend(self._build_steps(recipe))
            session.commit()
        return recipe

    def get_recipe(self, product_id: str) -> TrackingRecipe | None:
        with self._session_factory() as session:
            model = session.get(TrackingRecipeModel, product_id)
            if model is None:
                return None
            steps = [
                RecordedStep(
                    position=item.position,
                    action=item.action,
                    selector=item.selector,
                    value=item.value,
                    url=item.url,
                )
                for item in model.steps
            ]
        return TrackingRecipe(
            product_id=model.product_id,
            start_url=model.start_url,
            price_selector=model.price_selector,
            steps=steps,
        )

    @staticmethod
    def _build_steps(recipe: TrackingRecipe) -> list[RecordedStepModel]:
        return [
            RecordedStepModel(
                position=step.position,
                action=step.action,
                selector=step.selector,
                value=step.value,
                url=step.url,
            )
            for step in recipe.steps
        ]

