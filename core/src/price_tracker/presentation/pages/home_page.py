from __future__ import annotations

import streamlit as st

from price_tracker.bootstrap import Container
from price_tracker.presentation.view_helpers import format_price


def render_home_page(container: Container) -> None:
    st.title("Price Tracker By Hadj Sassi")
    st.caption("Suivi de prix pour produits et services avec historique local.")

    items = container.dashboard_service.build_items()
    if not items:
        st.info("Aucun produit enregistré pour le moment.")
        return

    total_products = len(items)
    tracked_products = sum(1 for item in items if item.has_recipe)
    total_snapshots = sum(item.snapshot_count for item in items)
    col1, col2, col3 = st.columns(3)
    col1.metric("Produits", total_products)
    col2.metric("Recettes configurées", tracked_products)
    col3.metric("Snapshots collectés", total_snapshots)

    for item in items:
        with st.container(border=True):
            left, right = st.columns([2, 1])
            left.subheader(item.title)
            right.metric(
                "Dernier prix",
                format_price(item.latest_price, item.currency),
            )
            st.caption(
                "Recette prête" if item.has_recipe else "Recette non configurée"
            )
            st.write(f"Snapshots enregistrés : {item.snapshot_count}")
            if item.points:
                st.bar_chart(item.points)
            else:
                st.info("Aucun historique pour ce produit pour le moment.")



