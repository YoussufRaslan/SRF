import streamlit as st
from config.constants import DRYING_METHODS
from utils.helpers import create_process_flow_html


def render_process_section(initial_moisture: float) -> dict:
    """Render the SRF production process configuration section."""
    with st.container(border=True):
        st.subheader("⚙️ 3. SRF Production Process Configuration")

        process_config = _configure_process_flow(initial_moisture)
        _display_process_flow(process_config["process_flow"])
        _configure_process_parameters(process_config, initial_moisture)

    return process_config


def _configure_process_flow(initial_moisture: float) -> dict:
    """Configure the process flow based on initial moisture content."""
    if initial_moisture < 20:
        mandatory_steps = ["Presorting", "Primary Shredding", "Mechanical Separation"]
    else:
        mandatory_steps = [
            "Presorting",
            "Primary Shredding",
            "Mechanical Separation",
            "Drying",
        ]

    process_flow = mandatory_steps.copy()

    if st.checkbox(
        "Include Secondary Shredding",
        key="include_secondary_shredding",
        help="Optional fine particle size reduction stage",
    ):
        process_flow.append("Secondary Shredding")

    return {
        "process_flow": process_flow,
        "drying_method_1": None,
        "drying_method_2": None,
        "shred_type": None,
        "intermediate_moisture": initial_moisture,
        "final_moisture": initial_moisture,
    }


def _display_process_flow(process_flow: list[str]):
    """Display the responsive process flow diagram."""
    st.markdown("##### Process Flow Diagram")
    flow_html = create_process_flow_html(process_flow)
    st.markdown(flow_html, unsafe_allow_html=True)


def _configure_process_parameters(process_config: dict, initial_moisture: float):
    """Configure detailed process parameters."""
    has_secondary = "Secondary Shredding" in process_config["process_flow"]
    needs_drying = initial_moisture >= 20

    if not has_secondary and not needs_drying:
        return

    with st.expander(
        "⚙️ Process Parameters Configuration",
        expanded=(needs_drying or has_secondary),
    ):
        if has_secondary and needs_drying:
            col_shred, col_dry = st.columns(2)
            with col_shred:
                process_config["shred_type"] = _configure_secondary_shredding()
            with col_dry:
                _configure_drying_methods(process_config, initial_moisture)
        elif has_secondary:
            process_config["shred_type"] = _configure_secondary_shredding()
        elif needs_drying:
            _configure_drying_methods(process_config, initial_moisture)


def _configure_secondary_shredding() -> str:
    """Configure secondary shredding parameters."""
    st.markdown("##### Secondary Shredding Parameters")

    shred_type = st.radio(
        "Particle Size Target:",
        ["Fine (<50mm)", "Medium (50-100mm)", "Rough (>100mm)"],
        key="shred_type",
        help="Final particle size distribution",
    )

    loss_mapping = {
        "Fine (<50mm)": 0.05,
        "Medium (50-100mm)": 0.017,
        "Rough (>100mm)": 0.008,
    }
    loss = loss_mapping[shred_type]
    st.caption(f"Mass loss for selected particle target: {loss * 100:.1f}%")
    return shred_type


def _configure_drying_methods(process_config: dict, initial_moisture: float):
    """Configure primary and optional secondary drying methods."""
    st.markdown("##### Primary Drying Method")

    applicable_methods_1 = [
        method
        for method, details in DRYING_METHODS.items()
        if details["applicable_moisture"][0]
        <= initial_moisture
        <= details["applicable_moisture"][1]
    ]

    if not applicable_methods_1:
        st.warning("No drying method matches the current moisture content.")
        return

    if st.session_state.get("drying_method_1") not in applicable_methods_1:
        st.session_state["drying_method_1"] = applicable_methods_1[0]

    drying_method_1 = st.selectbox(
        "Select Primary Drying Method",
        options=applicable_methods_1,
        key="drying_method_1",
        help="Select a drying method applicable to the current moisture content",
    )
    process_config["drying_method_1"] = drying_method_1

    details_1 = DRYING_METHODS[drying_method_1]
    intermediate_moisture = details_1["output_moisture"]
    process_config["intermediate_moisture"] = intermediate_moisture

    st.caption(details_1["info"])
    st.caption(
        f"Energy: **{details_1['energy']}** | Speed: **{details_1['speed']}** | "
        f"Process Loss: **{details_1['loss'] * 100:.0f}%** | "
        f"Output Moisture: **{intermediate_moisture}%**"
    )
    st.latex(details_1["equation"])

    st.markdown("##### Secondary Drying Method (Optional)")

    applicable_methods_2 = [
        method
        for method, details in DRYING_METHODS.items()
        if details["applicable_moisture"][0]
        <= intermediate_moisture
        <= details["applicable_moisture"][1]
    ]
    options_2 = [None] + applicable_methods_2
    if st.session_state.get("drying_method_2") not in options_2:
        st.session_state["drying_method_2"] = None

    drying_method_2 = st.selectbox(
        "Select Secondary Drying Method",
        options=options_2,
        format_func=lambda m: "None (Single-stage)" if m is None else m,
        key="drying_method_2",
        help="Optional second drying method to further reduce moisture",
    )
    process_config["drying_method_2"] = drying_method_2

    if drying_method_2:
        details_2 = DRYING_METHODS[drying_method_2]
        final_moisture = details_2["output_moisture"]
        process_config["final_moisture"] = final_moisture
        st.caption(details_2["info"])
        st.caption(
            f"Energy: **{details_2['energy']}** | Speed: **{details_2['speed']}** | "
            f"Process Loss: **{details_2['loss'] * 100:.0f}%** | "
            f"Final Moisture: **{final_moisture}%**"
        )
        st.latex(details_2["equation"])
    else:
        process_config["final_moisture"] = intermediate_moisture
