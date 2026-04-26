from __future__ import annotations

import streamlit as st

from price_tracker.bootstrap import Container
from price_tracker.presentation.pages.add_product_page import render_add_product_page
from price_tracker.presentation.pages.detail_page import render_detail_page
from price_tracker.presentation.pages.edit_product_page import render_edit_product_page
from price_tracker.presentation.pages.home_page import render_home_page
from price_tracker.presentation.pages.schedule_page import render_schedule_page


def render(container: Container) -> None:
    pages = {
        "Home": st.Page(
            lambda: render_home_page(container),
            title="Home",
            icon="🏠",
        ),
        "Add Product": st.Page(
            lambda: render_add_product_page(container),
            title="Add Product",
            icon="➕",
        ),
        "Detail": st.Page(
            lambda: render_detail_page(container),
            title="Detail",
            icon="📈",
        ),
        "Edit": st.Page(
            lambda: render_edit_product_page(container),
            title="Edit",
            icon="✏️",
        ),
        "Schedule": st.Page(
            lambda: render_schedule_page(container),
            title="Schedule",
            icon="⏰",
        ),
    }
    st.navigation(list(pages.values())).run()


