from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from price_tracker.bootstrap import Container
from price_tracker.presentation.view_helpers import format_price


def render_schedule_page(container: Container) -> None:
    st.title("Verification Schedule")
    st.caption(
        "Configure the frequency and view when each product will be "
        "checked next."
    )

    products = container.catalog_service.list_products()
    if not products:
        st.info("Aucun produit enregistré.")
        return

    st.markdown("### Current configuration")

    data = []
    for product in products:
        snapshots = container.monitoring_service.list_snapshots(product.id)
        last_check = snapshots[-1].recorded_at if snapshots else None
        next_check = (
            last_check + timedelta(hours=product.check_frequency_hours)
            if last_check
            else datetime.now(timezone.utc)
        )
        data.append({
            "Product": product.title,
            "Frequency (hours)": product.check_frequency_hours,
            "Last check": (
                last_check.strftime("%Y-%m-%d %H:%M") if last_check else "Never"
            ),
            "Next check": next_check.strftime("%Y-%m-%d %H:%M"),
            "Ready": (
                "✅"
                if container.tracking_service.get_recipe(product.id)
                else "❌"
            ),
        })

    st.dataframe(pd.DataFrame(data), use_container_width=True)

    st.markdown("### Manual verification")
    product = st.selectbox(
        "Product to check now",
        products,
        format_func=lambda item: item.title,
    )
    if st.button("Run check now", type="primary"):
        recipe = container.tracking_service.get_recipe(product.id)
        if recipe is None:
            st.error("No tracking recipe configured for this product.")
        else:
            with st.spinner("Collecting price..."):
                try:
                    snapshot = container.monitoring_service.collect_snapshot(product.id)
                    st.success(
                        f"Collected: {format_price(snapshot.amount, snapshot.currency)}"
                    )
                except Exception as exc:
                    st.error(str(exc))




