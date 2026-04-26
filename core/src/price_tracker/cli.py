from __future__ import annotations

import sys
from argparse import ArgumentParser

from price_tracker.bootstrap import build_container


def record_recipe_cli() -> None:
    parser = ArgumentParser(description="Record a product tracking recipe")
    parser.add_argument("--product-id", required=True, help="Product ID")
    parser.add_argument("--start-url", required=True, help="Initial URL to record from")
    args = parser.parse_args()

    container = build_container()
    try:
        recipe = container.tracking_service.record_recipe(args.product_id)
        print(f"✅ Recipe saved with {len(recipe.steps)} step(s)")
        print(f"   Selector: {recipe.price_selector}")
    except Exception as exc:
        print(f"❌ Error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    record_recipe_cli()

