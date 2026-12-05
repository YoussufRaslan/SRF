import streamlit as st
from config.constants import WASTE_TYPE_PRESETS
from utils.session_state import apply_waste_preset_callback


def render_input_section():
    """Render the input waste data section."""
    with st.container(border=True):
        st.subheader("🔢 1. Input Waste Data")

        col1, col2 = st.columns(2)
        with col1:
            waste_type = st.selectbox(
                "Type of Waste",
                ["Municipal", "Industrial", "Commercial", "Mixed"],
                key="waste_type",
            )
        with col2:
            input_mass = st.number_input(
                "Total Waste Mass (kg)",
                min_value=0.0,
                step=100.0,
                format="%.2f",
                key="input_mass",
            )

        preset = WASTE_TYPE_PRESETS.get(waste_type)
        if preset:
            p_col1, p_col2 = st.columns([1.4, 1], vertical_alignment="center")
            with p_col1:
                st.caption(f"ℹ️ **Typical {waste_type} stream:** {preset['description']}")
            with p_col2:
                st.button(
                    "📋 Load Typical Preset",
                    key="btn_load_preset",
                    on_click=apply_waste_preset_callback,
                    help=f"Populate typical component percentages and moisture for {waste_type} waste",
                    width="stretch",
                )

    return waste_type, input_mass
