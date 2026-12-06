import streamlit as st

from config.constants import EMOJIS
from utils.helpers import create_composition_chart, is_dark_theme
from utils.session_state import apply_normalization_callback, get_min_moisture


def render_composition_section():
    """Render the compositional, moisture, and contaminant data section."""
    with st.container(border=True):
        st.subheader("🧪 2. Compositional & Contaminant Data")

        col_inputs, col_overview = st.columns([1.1, 1])

        with col_inputs:
            st.markdown("##### Input Components")
            for component in st.session_state.composition:
                val = st.number_input(
                    f"{EMOJIS[component]} {component} (%)",
                    min_value=0.0,
                    max_value=100.0,
                    step=1.0,
                    key=f"comp_{component}",
                    format="%.2f",
                )
                st.session_state.composition[component] = float(val)

        with col_overview:
            st.markdown("##### Composition Overview")
            total_percentage = sum(st.session_state.composition.values())

            if abs(total_percentage - 100.0) < 0.01:
                accent_color = "#16a34a"
                status_text = "Balanced at 100%"
            elif total_percentage == 0:
                accent_color = "#64748b"
                status_text = "Enter components or load a preset"
            else:
                accent_color = "#ef4444"
                status_text = "Sum should equal 100%"

            st.markdown(
                f"""
                <div style="
                    padding: 12px 14px;
                    border-radius: 10px;
                    background: var(--secondary-background-color);
                    border-left: 4px solid {accent_color};
                    margin-bottom: 8px;
                ">
                    <div style="font-size: 1.25rem; font-weight: 700; color: {accent_color};">
                        Total: {total_percentage:.2f}%
                    </div>
                    <div style="font-size: 0.85rem; color: var(--text-color); opacity: 0.8;">
                        {status_text}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.progress(min(total_percentage / 100.0, 1.0))

            if total_percentage > 0 and abs(total_percentage - 100.0) > 0.01:
                st.button(
                    "✨ Normalize to 100%",
                    key="btn_normalize",
                    on_click=apply_normalization_callback,
                    type="primary",
                    width="stretch",
                )

            chart = create_composition_chart(
                st.session_state.composition,
                dark_mode=is_dark_theme(),
            )
            if chart:
                import matplotlib.pyplot as plt

                st.pyplot(chart, clear_figure=True)
                plt.close(chart)
            else:
                st.markdown(
                    """
                    <div style="
                        border: 2px dashed rgba(148, 163, 184, 0.45);
                        background: var(--secondary-background-color);
                        border-radius: 10px;
                        padding: 36px 16px;
                        text-align: center;
                        color: var(--text-color);
                        opacity: 0.75;
                        margin-top: 8px;
                    ">
                        📭 No composition data yet
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.divider()
        initial_moisture = _render_moisture_input()

        st.divider()
        _render_contaminants_section()

    return initial_moisture


def _render_moisture_input():
    """Render moisture content input with dynamic floor based on organic waste."""
    organic_pct = st.session_state.composition.get("Organic Waste", 0.0)
    min_moisture = get_min_moisture(organic_pct)

    current_val = float(st.session_state.get("initial_moisture", 25.0))
    clamped_val = max(float(min_moisture), min(85.0, current_val))
    st.session_state["initial_moisture"] = clamped_val

    initial_moisture = st.slider(
        "Initial Moisture Content (%)",
        min_value=float(min_moisture),
        max_value=85.0,
        step=0.1,
        format="%.1f",
        key="initial_moisture",
    )

    if min_moisture > 0:
        st.caption(
            f"Minimum moisture floor set to {min_moisture:.1f}% based on {organic_pct:.1f}% organic waste."
        )

    if initial_moisture < 20:
        st.info(
            "✅ No drying required. The initial moisture content is already below 20%, "
            "which is optimal for SRF production."
        )

    return initial_moisture


def _render_contaminants_section():
    """Render contaminants input section in a 3-column layout."""
    st.markdown("##### 🛑 Contaminants (Optional)")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.session_state.contaminants["Chlorine"] = float(
            st.number_input(
                "Chlorine (%)",
                min_value=0.0,
                max_value=100.0,
                step=0.05,
                key="cont_Chlorine",
                format="%.2f",
                help="Chlorine content in waste mixture",
            )
        )
    with c2:
        st.session_state.contaminants["Mercury_median"] = float(
            st.number_input(
                "Mercury (Median) (mg/MJ, ar)",
                min_value=0.0,
                max_value=100.0,
                step=0.005,
                key="cont_Mercury_median",
                format="%.4f",
                help="Mercury content (median) in mg/MJ (as received)",
            )
        )
    with c3:
        st.session_state.contaminants["Mercury_80th"] = float(
            st.number_input(
                "Mercury (80th Percentile) (mg/MJ, ar)",
                min_value=0.0,
                max_value=100.0,
                step=0.005,
                key="cont_Mercury_80th",
                format="%.4f",
                help="Mercury content (80th percentile) in mg/MJ (as received)",
            )
        )
