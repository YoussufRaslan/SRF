# Copyright (c) 2025 Youssef Raslan. All rights reserved.
# Unauthorized use, reproduction, or distribution is strictly prohibited.

import streamlit as st

from config.constants import LOGO_PATH
from utils.helpers import resolve_asset_path
from views.about import render_about_page
from views.calculator import render_calculator_page


def main():
    """Main application entrypoint configuring navigation and shared layout."""
    st.set_page_config(
        page_title="EcoFuel Pro · SRF Analysis Suite",
        page_icon="♻️",
        layout="wide",
    )

    st.markdown(
        """
        <style>
            .stMainBlockContainer, .block-container {
                max-width: 1120px;
                padding-top: 4rem;
                padding-bottom: 2.5rem;
                padding-left: 2rem;
                padding-right: 2rem;
            }
            @media (max-width: 768px) {
                .stMainBlockContainer, .block-container {
                    padding-left: 1rem;
                    padding-right: 1rem;
                }
                .brand-logo { height: 52px !important; }
                .brand-text h1 { font-size: 1.55rem !important; }
                .brand-text p { font-size: 0.9rem !important; }
                .ecofuel-hero { padding: 14px 16px !important; }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    logo_path = resolve_asset_path(LOGO_PATH)
    if logo_path.exists():
        st.logo(str(logo_path), size="large")

    pg = st.navigation(
        [
            st.Page(render_calculator_page, title="Calculator", icon="♻️", default=True),
            st.Page(
                render_about_page,
                title="About the App",
                icon="ℹ️",
                url_path="About_the_app",
            ),
        ]
    )
    pg.run()


if __name__ == "__main__":
    main()
