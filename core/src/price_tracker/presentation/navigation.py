from __future__ import annotations

import streamlit as st

from price_tracker.bootstrap import Container
from price_tracker.presentation.pages.add_product_page import render_add_product_page
from price_tracker.presentation.pages.detail_page import render_detail_page
from price_tracker.presentation.pages.home_page import render_home_page


def render(container: Container) -> None:
    pages = {
        "Home": st.Page(lambda: render_home_page(container), title="Home"),
        "Add Product": st.Page(
            lambda: render_add_product_page(container),
            title="Add Product",
        ),
        "Detail": st.Page(lambda: render_detail_page(container), title="Detail"),
    }
    st.navigation(list(pages.values())).run()

