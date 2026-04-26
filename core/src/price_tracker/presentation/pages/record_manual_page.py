from __future__ import annotations

import streamlit as st

from price_tracker.bootstrap import Container
from price_tracker.presentation.keys import SELECTED_PRODUCT_KEY
from price_tracker.presentation.view_helpers import product_index


def render_record_manual_page(container: Container) -> None:
    st.title("Manual Recipe Registration")
    st.caption(
        "Record your navigation steps manually or use CLIfrom your local machine."
    )

    col1, col2 = st.tabs(["Manual Steps", "Local CLI"])

    with col1:
        products = container.catalog_service.list_products()
        if not products:
            st.info("Create a product first in the Add Product page.")
            return

        selected_id = st.session_state.get(SELECTED_PRODUCT_KEY)
        selected_product = st.selectbox(
            "Product",
            products,
            index=product_index(products, selected_id),
            format_func=lambda item: item.title,
        )
        st.session_state[SELECTED_PRODUCT_KEY] = selected_product.id

        st.markdown("### Record steps manually")
        st.markdown(
            """
            1. Visit the product page in your browser
            2. Note the CSS selector of the price element
            3. Fill in the steps below
            """
        )

        with st.form("manual_recipe"):
            start_url = st.text_input(
                "Start URL",
                value=selected_product.url,
            )
            price_selector = st.text_input(
                "Price CSS selector (e.g., .price, #product-price, span[data-price])",
                placeholder=".price",
            )
            steps_text = st.text_area(
                "Steps (navigate URL | click SELECTOR | fill SELECTOR VALUE)",
                placeholder="navigate https://example.com/product\n"
                "click .expand-details\nfill .quantity 1",
                height=150,
            )
            submitted = st.form_submit_button("Save recipe", type="primary")

        if submitted:
            if not start_url or not price_selector or not steps_text.strip():
                st.error("All fields are required.")
                return

            try:
                from price_tracker.domain.entities.recorded_step import RecordedStep
                from price_tracker.domain.entities.tracking_recipe import (
                    TrackingRecipe,
                )

                steps = []
                position = 1
                for line in steps_text.strip().split("\n"):
                    if not line.strip():
                        continue
                    parts = line.strip().split("|")
                    action = parts[0].strip()
                    if action == "navigate":
                        url = parts[1].strip() if len(parts) > 1 else start_url
                        steps.append(
                            RecordedStep(
                                position=position,
                                action="navigate",
                                url=url,
                            )
                        )
                    elif action == "click":
                        selector = parts[1].strip() if len(parts) > 1 else None
                        steps.append(
                            RecordedStep(
                                position=position,
                                action="click",
                                selector=selector,
                            )
                        )
                    elif action == "fill":
                        selector = parts[1].strip() if len(parts) > 1 else None
                        value = parts[2].strip() if len(parts) > 2 else ""
                        steps.append(
                            RecordedStep(
                                position=position,
                                action="fill",
                                selector=selector,
                                value=value,
                            )
                        )
                    position += 1

                if not steps:
                    st.error("No valid steps parsed.")
                    return

                recipe = TrackingRecipe(
                    product_id=selected_product.id,
                    start_url=start_url,
                    price_selector=price_selector,
                    steps=steps,
                )
                container.tracking_service._tracking_gateway.save_recipe(recipe)
                st.success(f"Recipe saved with {len(steps)} step(s).")
            except Exception as exc:
                st.error(f"Error: {exc}")

    with col2:
        st.markdown("### Local CLI usage")
        st.markdown(
            """
            On your local machine, use the CLI to record interactively:

            ```bash
            cd /path/to/PriceTracker
            PYTHONPATH=core/src python -m price_tracker.cli record \\
              --product-id <PRODUCT_ID> \\
              --start-url <URL>
            ```

            The browser will open and you can:
            1. Navigate manually to the price element
            2. Hover it and press `Alt + Shift + P` to mark the price
            3. Close the browser to save

            Then sync back to Docker.
            """
        )


