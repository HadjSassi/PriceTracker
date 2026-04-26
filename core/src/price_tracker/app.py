from __future__ import annotations

import streamlit as st

from price_tracker.bootstrap import build_container
from price_tracker.presentation.navigation import render


@st.cache_resource
def get_container():
    return build_container()


def main() -> None:
    st.set_page_config(page_title="Price Tracker By Hadj Sassi", layout="wide")
    render(get_container())


if __name__ == "__main__":
    main()

