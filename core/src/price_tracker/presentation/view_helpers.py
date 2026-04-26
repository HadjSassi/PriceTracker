from __future__ import annotations

from decimal import Decimal

from price_tracker.domain.entities.product import Product
from price_tracker.domain.entities.tracking_recipe import TrackingRecipe


def format_price(amount: Decimal | None, currency: str | None) -> str:
    if amount is None:
        return "N/A"
    suffix = f" {currency}" if currency else ""
    return f"{amount}{suffix}"


def product_index(products: list[Product], selected_id: str | None) -> int:
    if not selected_id:
        return 0
    for index, product in enumerate(products):
        if product.id == selected_id:
            return index
    return 0


def recipe_rows(recipe: TrackingRecipe | None) -> list[dict[str, str | int | None]]:
    if recipe is None:
        return []
    return [
        {
            "position": step.position,
            "action": step.action,
            "selector": step.selector,
            "value": step.value,
            "url": step.url,
        }
        for step in recipe.steps
    ]

