from __future__ import annotations

import streamlit as st

from price_tracker.application.dto import ProductDraft
from price_tracker.bootstrap import Container
from price_tracker.presentation.keys import SELECTED_PRODUCT_KEY
from price_tracker.presentation.view_helpers import product_index


def render_edit_product_page(container: Container) -> None:
    st.title("Edit Product")
    products = container.catalog_service.list_products()
    if not products:
        st.info("Aucun produit à éditer.")
        return

    selected_id = st.session_state.get(SELECTED_PRODUCT_KEY)
    product = st.selectbox(
        "Select product to edit",
        products,
        index=product_index(products, selected_id),
        format_func=lambda item: item.title,
    )
    st.session_state[SELECTED_PRODUCT_KEY] = product.id

    with st.form("edit-product"):
        title = st.text_input("Title", value=product.title)
        url = st.text_input("Product or service URL", value=product.url)
        image_url = st.text_input(
            "Image URL",
            value=product.image_url or "",
        )
        description = st.text_area(
            "Description",
            value=product.description or "",
        )
        check_frequency = st.slider(
            "Check frequency (hours)",
            min_value=1,
            max_value=168,
            value=product.check_frequency_hours,
            step=1,
        )
        col1, col2 = st.columns(2)
        submitted = col1.form_submit_button("Save changes", type="primary")
        cancelled = col2.form_submit_button("Cancel")

    if cancelled:
        st.info("Modification cancelled.")
        return

    if not submitted:
        return

    if not title or not url:
        st.error("Title and URL are required.")
        return

    updated_product = container.catalog_service.create_product(
        ProductDraft(
            title=title,
            url=url,
            image_url=image_url or None,
            description=description or None,
            check_frequency_hours=check_frequency,
        )
    )
    st.success(f"Product updated: {updated_product.title}")
    st.rerun()

