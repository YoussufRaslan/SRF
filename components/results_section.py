import streamlit as st


def render_results_section(results: dict, input_mass: float):
    """Render the production results section with metric cards."""
    with st.container(border=True):
        st.subheader("📊 4. Production Results")

        r1_c1, r1_c2 = st.columns(2)
        with r1_c1:
            mass_delta = results["output_mass"] - input_mass
            st.metric(
                "Final SRF Mass",
                f"{results['output_mass']:.1f} kg",
                delta=f"{mass_delta:+.1f} kg vs input",
                delta_color="off" if input_mass == 0 else "normal",
                border=True,
            )
        with r1_c2:
            st.metric(
                "Effective Moisture",
                f"{results['effective_moisture']:.1f}%",
                border=True,
            )

        r2_c1, r2_c2 = st.columns(2)
        with r2_c1:
            st.metric(
                "Heating Value (HHV)",
                f"{results['hhv']:.1f} MJ/kg",
                border=True,
            )
        with r2_c2:
            st.metric(
                "Total Energy",
                f"{results['total_energy']:,.1f} MJ",
                border=True,
            )

        r3_c1, r3_c2 = st.columns(2)
        with r3_c1:
            st.metric(
                "⛽ Oil Equivalent",
                f"{results['oil_eq']:.1f} kg oil",
                border=True,
            )
        with r3_c2:
            st.metric(
                "⚫ Coal Equivalent",
                f"{results['coal_eq']:.1f} kg coal",
                border=True,
            )

        if results["coal_carbon_emissions"] > 0:
            co2_percent = 100 * (
                1 - results["srf_carbon_emissions"] / results["coal_carbon_emissions"]
            )
        else:
            co2_percent = 0.0

        co2_delta = (
            f"{results['co2_avoided']:.1f} kg CO₂ saved"
            if results["co2_avoided"] != 0
            else None
        )
        st.metric(
            "🌱 CO₂ Avoided",
            f"{co2_percent:.1f}%",
            delta=co2_delta,
            help="CO₂ emissions avoided when using SRF instead of coal",
            border=True,
        )

        if results["effective_moisture"] > 20:
            st.warning(
                f"⚠️ High Moisture Content: {results['effective_moisture']:.1f}% exceeds the "
                "recommended 20% limit. Consider additional drying or selecting a more effective "
                "drying method."
            )
