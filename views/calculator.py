import streamlit as st

from components.classification_section import render_classification_section
from components.composition_section import render_composition_section
from components.header import render_header
from components.input_section import render_input_section
from components.process_section import render_process_section
from components.report_section import render_report_section
from components.results_section import render_results_section
from utils.calculations import calculate_srf_production
from utils.session_state import initialize_session_state


def render_calculator_page():
    """Render the main SRF production calculator page."""
    initialize_session_state()

    render_header()

    waste_type, input_mass = render_input_section()
    initial_moisture = render_composition_section()
    process_config = render_process_section(initial_moisture)

    results = calculate_srf_production(
        input_mass, initial_moisture, process_config, st.session_state
    )

    render_results_section(results, input_mass)
    render_classification_section(results)
    render_report_section(
        waste_type, input_mass, initial_moisture, process_config, results
    )

    st.divider()
    st.caption(
        "ℹ️ Based on EN ISO 21640 (formerly EN 15359 / CEN/TS 15359) standards for SRF classification"
    )
    st.caption("⚠️ Values represent theoretical estimates — actual plant results may vary")
