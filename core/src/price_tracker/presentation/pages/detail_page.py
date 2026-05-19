from __future__ import annotations

import pandas as pd
import streamlit as st

from price_tracker.bootstrap import Container
from price_tracker.presentation.keys import SELECTED_PRODUCT_KEY
from price_tracker.presentation.view_helpers import (
    format_price,
    product_index,
    recipe_rows,
)


def render_detail_page(container: Container) -> None:
    st.title("Product Detail")
    st.caption(
        f"Historique CSV local: {container.settings.data_dir / 'tracking_history.csv'}"
    )
    products = container.catalog_service.list_products()
    if not products:
        st.info("Ajoutez d'abord un produit depuis la page Add Product.")
        return

    selected_id = st.session_state.get(SELECTED_PRODUCT_KEY)
    product = st.selectbox(
        "Tracked product",
        products,
        index=product_index(products, selected_id),
        format_func=lambda item: item.title,
    )
    st.session_state[SELECTED_PRODUCT_KEY] = product.id
    recipe = container.tracking_service.get_recipe(product.id)
    snapshots = container.monitoring_service.list_snapshots(product.id)

    left, right = st.columns([2, 1])
    left.subheader(product.title)
    left.write(product.description or "Aucune description fournie.")
    left.write(product.url)
    if product.image_url:
        right.image(product.image_url, use_container_width=True)
    right.metric(
        "Dernier prix",
        format_price(
            snapshots[-1].amount if snapshots else None,
            snapshots[-1].currency if snapshots else None,
        ),
    )

    action1, action2 = st.columns(2)
    if action1.button("Record or update recipe"):
        with st.spinner("Ouverture du navigateur Playwright..."):
            try:
                container.tracking_service.record_recipe(product.id)
            except Exception as exc:  # pragma: no cover - UI feedback
                st.error(str(exc))
            else:
                st.success("Recette enregistrée avec succès.")
                st.rerun()
    if action2.button("Run price check now", disabled=recipe is None):
        with st.spinner("Collecte du prix en cours..."):
            try:
                snapshot = container.monitoring_service.collect_snapshot(product.id)
            except Exception as exc:  # pragma: no cover - UI feedback
                st.error(str(exc))
            else:
                st.success(
                    f"Snapshot enregistré : {snapshot.amount} {snapshot.currency}"
                )
                st.rerun()

    st.markdown("### Tracking recipe")
    if recipe is None:
        st.warning("Aucune recette enregistrée pour ce produit.")
    else:
        st.code(recipe.price_selector)
        st.dataframe(pd.DataFrame(recipe_rows(recipe)), use_container_width=True)

    st.markdown("### Price history")
    if not snapshots:
        st.info("Aucun snapshot enregistré pour ce produit.")
        return
    frame = pd.DataFrame(
        {
            "recorded_at": [item.recorded_at for item in snapshots],
            "amount": [float(item.amount) for item in snapshots],
            "currency": [item.currency for item in snapshots],
            "raw_value": [item.raw_value for item in snapshots],
        }
    )
    st.line_chart(frame.set_index("recorded_at")["amount"])
    st.dataframe(frame, use_container_width=True)




