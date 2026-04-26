from __future__ import annotations

import streamlit as st

from price_tracker.bootstrap import Container


def render_home_page(container: Container) -> None:
    st.title("Price Tracker By Hadj Sassi")
    st.caption("Dashboard initial — la persistance et le scraping arrivent ensuite.")

    items = container.dashboard_service.build_items()
    if not items:
        st.info("Aucun produit enregistré pour le moment.")
        return

    for item in items:
        with st.container(border=True):
            st.subheader(item.title)
            price = (
                f"{item.latest_price} {item.currency}"
                if item.latest_price
                else "N/A"
            )
            st.metric("Dernier prix", price)
            if item.points:
                st.bar_chart(item.points)


