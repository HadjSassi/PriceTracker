from __future__ import annotations

import streamlit as st

from price_tracker.application.dto import ProductDraft
from price_tracker.bootstrap import Container


def render_add_product_page(container: Container) -> None:
    st.title("Add Product")
    with st.form("add-product"):
        title = st.text_input("Title")
        url = st.text_input("Product or service URL")
        image_url = st.text_input("Image URL", value="")
        description = st.text_area("Description", value="")
        submitted = st.form_submit_button("Save draft")

    if not submitted:
        return
    if not title or not url:
        st.error("Le titre et l'URL sont obligatoires.")
        return

    product = container.catalog_service.create_product(
        ProductDraft(
            title=title,
            url=url,
            image_url=image_url or None,
            description=description or None,
        )
    )
    st.success(f"Produit ajouté : {product.title}")

