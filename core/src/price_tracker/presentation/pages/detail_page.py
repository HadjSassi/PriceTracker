from __future__ import annotations

import streamlit as st

from price_tracker.bootstrap import Container


def render_detail_page(container: Container) -> None:
    st.title("Product Detail")
    products = container.catalog_service.list_products()
    if not products:
        st.info("Ajoutez d'abord un produit depuis la page Add Product.")
        return

    product = st.selectbox(
        "Tracked product",
        products,
        format_func=lambda item: item.title,
    )
    st.write({
        "id": product.id,
        "title": product.title,
        "url": product.url,
        "description": product.description,
        "image_url": product.image_url,
    })


