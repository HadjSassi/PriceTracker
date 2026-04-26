from __future__ import annotations

import streamlit as st

from price_tracker.bootstrap import Container
from price_tracker.presentation.pages.add_product_page import render_add_product_page
from price_tracker.presentation.pages.detail_page import render_detail_page
from price_tracker.presentation.pages.edit_product_page import render_edit_product_page
from price_tracker.presentation.pages.home_page import render_home_page
from price_tracker.presentation.pages.record_manual_page import (
    render_record_manual_page,
)
from price_tracker.presentation.pages.schedule_page import render_schedule_page


def render(container: Container) -> None:
    def page_home() -> None:
        render_home_page(container)

    def page_add_product() -> None:
        render_add_product_page(container)

    def page_detail() -> None:
        render_detail_page(container)

    def page_edit() -> None:
        render_edit_product_page(container)

    def page_schedule() -> None:
        render_schedule_page(container)

    def page_record_manual() -> None:
        render_record_manual_page(container)

    pages = {
        "Home": st.Page(page_home, title="Home", icon="🏠"),
        "Add Product": st.Page(page_add_product, title="Add Product", icon="➕"),
        "Detail": st.Page(page_detail, title="Detail", icon="📈"),
        "Edit": st.Page(page_edit, title="Edit", icon="✏️"),
        "Schedule": st.Page(page_schedule, title="Schedule", icon="⏰"),
        "Record Manual": st.Page(
            page_record_manual,
            title="Record Manual",
            icon="📝",
        ),
    }
    st.navigation(list(pages.values())).run()


