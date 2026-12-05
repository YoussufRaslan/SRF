import streamlit as st
from config.constants import LOGO_PATH
from utils.helpers import img_to_base64


def render_header():
    """Render the application hero banner with logo, branding, and standard badge."""
    logo_base64 = img_to_base64(LOGO_PATH)
    logo_html = (
        f'<img class="brand-logo" src="data:image/png;base64,{logo_base64}" '
        f'style="height: 82px; width: auto; flex-shrink: 0;">'
        if logo_base64
        else ""
    )

    st.markdown(
        f"""
        <div class="ecofuel-hero" style="
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 16px;
            background: var(--secondary-background-color);
            border: 1px solid rgba(76, 175, 80, 0.3);
            border-left: 5px solid #2E7D32;
            border-radius: 12px;
            padding: 18px 24px;
            margin-bottom: 20px;
        ">
            <div style="display: flex; align-items: center; gap: 18px;">
                {logo_html}
                <div class="brand-text" style="border-left: 3px solid #4CAF50; padding-left: 16px;">
                    <h1 style="color: #4CAF50; margin: 0 0 4px 0; font-size: 2.1rem; line-height: 1.15;">EcoFuel Pro</h1>
                    <p style="color: var(--text-color); opacity: 0.8; margin: 0; font-size: 1rem;">
                        SRF Production Analysis Suite
                    </p>
                </div>
            </div>
            <div style="
                background: rgba(46, 125, 50, 0.15);
                color: #4CAF50;
                border: 1px solid rgba(76, 175, 80, 0.4);
                border-radius: 999px;
                padding: 6px 14px;
                font-size: 0.85rem;
                font-weight: 600;
                letter-spacing: 0.02em;
            ">
                EN ISO 21640 / EN 15359
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
