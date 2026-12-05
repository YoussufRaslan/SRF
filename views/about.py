import streamlit as st

from config.constants import LOGO_PATH
from utils.helpers import resolve_asset_path


def render_about_page():
    """Render the modernized About EcoFuel Pro page."""
    logo_path = resolve_asset_path(LOGO_PATH)

    with st.container(border=True):
        col_logo, col_title = st.columns([1, 4], vertical_alignment="center")
        with col_logo:
            if logo_path.exists():
                st.image(str(logo_path), width=140)
        with col_title:
            st.title("Welcome to EcoFuel Pro")
            st.caption(
                "Solid Recovered Fuel (SRF) Production & Classification Suite — Sustainability Squad"
            )

    with st.container(border=True):
        st.subheader("♻️ About This Tool")
        st.write(
            "Developed by chemical engineering students (**Sustainability Squad**), "
            "**EcoFuel Pro** helps engineers and students model **Solid Recovered Fuel (SRF)** "
            "production, mass and energy recovery, CO₂ savings, and fuel quality classification."
        )

    with st.container(border=True):
        st.subheader("🔍 What is SRF?")
        st.markdown(
            """
            **Solid Recovered Fuel (SRF)** is a standardized waste-to-energy fuel produced from non-hazardous waste streams:

            - 🏙️ **Municipal waste**
            - 🏭 **Industrial waste**
            - 🏢 **Commercial waste**
            - 🗑️ **Mixed waste**

            Through mechanical sorting, shredding, and optional drying, waste streams are upgraded into a consistent fuel.
            """
        )

        with st.expander("📚 Learn more about SRF", expanded=False):
            st.markdown(
                """
                - **Energy Content:** Typically 10–25 MJ/kg (compared to coal at ~24 MJ/kg)
                - **Environmental Benefit:** Reduces landfill disposal and fossil fuel consumption
                - **Contaminants:** Chlorine (corrosion/HCl risk) and mercury (toxic emissions) are strictly regulated under **EN ISO 21640 (formerly EN 15359)**
                """
            )

    with st.container(border=True):
        st.subheader("📊 Report Contents")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                """
                **🔥 Energy Analysis**
                Calorific value (HHV / NCV), total recovered energy, and coal/oil equivalents.
                """
            )
        with c2:
            st.markdown(
                """
                **🌱 Avoided CO₂**
                Estimated CO₂ emissions avoided when substituting conventional coal with SRF.
                """
            )
        with c3:
            st.markdown(
                """
                **🏷️ Quality Classification**
                EN ISO 21640 (formerly EN 15359) rating across NCV, Chlorine, and Mercury.
                """
            )

    with st.container(border=True):
        st.subheader("🛠️ How to Use This Tool")
        steps = [
            ("1️⃣", "Waste Selection", "Choose waste type, total mass, or load a typical preset."),
            ("2️⃣", "Composition Analysis", "Enter component percentages or normalize to 100%."),
            ("3️⃣", "Contaminant Check", "Specify optional chlorine and mercury levels."),
            ("4️⃣", "Process Customization", "Configure shredding targets and drying stages."),
            ("5️⃣", "Results Analysis", "Inspect mass balance, energy yield, and EN ISO 21640 class."),
            ("6️⃣", "Report Generation", "Generate and download a formatted PDF report."),
        ]

        for row_start in range(0, len(steps), 2):
            cols = st.columns(2)
            for idx, col in enumerate(cols):
                icon, title, desc = steps[row_start + idx]
                with col:
                    with st.container(border=True):
                        st.markdown(f"#### {icon} {title}")
                        st.caption(desc)

    with st.container(border=True):
        st.subheader("👥 Sustainability Squad")
        st.markdown(
            "Abdulmoniem Tareq · Fatma Ezz-Eldin · Hager Hosny · "
            "Mennatullah Wageh · Youssef Osama · Youssef Raslan"
        )

    st.markdown(
        """
        <div style="
            text-align: center;
            padding: 18px;
            background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 100%);
            color: #ffffff;
            border-radius: 12px;
            margin-top: 8px;
        ">
            We hope you enjoy using <strong>EcoFuel Pro</strong> and that it supports your SRF production and sustainability analysis! 🌍
        </div>
        """,
        unsafe_allow_html=True,
    )
