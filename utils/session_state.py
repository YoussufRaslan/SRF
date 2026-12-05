import streamlit as st
from config.constants import (
    DEFAULT_COMPOSITION,
    DEFAULT_CONTAMINANTS,
    DRYING_METHODS,
    WASTE_TYPE_PRESETS,
)
from utils.helpers import normalize_composition


def get_min_moisture(organic_pct: float) -> float:
    """Return the organic-waste-derived minimum moisture floor (capped at 50%)."""
    if organic_pct > 0:
        return round(min(0.7 * float(organic_pct), 50.0), 1)
    return 0.0


def _sync_drying_keys_for_moisture(moisture: float):
    """Ensure drying_method_1 and drying_method_2 match the given moisture level."""
    if moisture < 20:
        st.session_state["drying_method_1"] = "Rotary Drum"
        st.session_state["drying_method_2"] = None
        return

    applicable_1 = [
        method
        for method, details in DRYING_METHODS.items()
        if details["applicable_moisture"][0] <= moisture <= details["applicable_moisture"][1]
    ]
    if applicable_1 and st.session_state.get("drying_method_1") not in applicable_1:
        st.session_state["drying_method_1"] = applicable_1[0]

    selected_1 = st.session_state.get("drying_method_1")
    if selected_1 in DRYING_METHODS:
        intermediate = DRYING_METHODS[selected_1]["output_moisture"]
        applicable_2 = [
            method
            for method, details in DRYING_METHODS.items()
            if details["applicable_moisture"][0] <= intermediate <= details["applicable_moisture"][1]
        ]
        if st.session_state.get("drying_method_2") not in [None] + applicable_2:
            st.session_state["drying_method_2"] = None


def initialize_session_state():
    """Initialize session state variables and widget keys if missing."""
    if "composition" not in st.session_state:
        st.session_state.composition = DEFAULT_COMPOSITION.copy()

    if "contaminants" not in st.session_state:
        st.session_state.contaminants = DEFAULT_CONTAMINANTS.copy()

    defaults = {
        "waste_type": "Municipal",
        "input_mass": 0.0,
        "initial_moisture": 25.0,
        "include_secondary_shredding": False,
        "shred_type": "Fine (<50mm)",
        "drying_method_1": "Rotary Drum",
        "drying_method_2": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    for component, value in st.session_state.composition.items():
        widget_key = f"comp_{component}"
        if widget_key not in st.session_state:
            st.session_state[widget_key] = float(value)

    for cont_key, value in st.session_state.contaminants.items():
        widget_key = f"cont_{cont_key}"
        if widget_key not in st.session_state:
            st.session_state[widget_key] = float(value)


def reset_session_state():
    """Reset all session state variables and widget keys to default values."""
    st.session_state.composition = DEFAULT_COMPOSITION.copy()
    st.session_state.contaminants = DEFAULT_CONTAMINANTS.copy()

    st.session_state["waste_type"] = "Municipal"
    st.session_state["input_mass"] = 0.0
    st.session_state["initial_moisture"] = 25.0
    st.session_state["include_secondary_shredding"] = False
    st.session_state["shred_type"] = "Fine (<50mm)"
    st.session_state["drying_method_1"] = "Rotary Drum"
    st.session_state["drying_method_2"] = None

    for component in DEFAULT_COMPOSITION:
        st.session_state[f"comp_{component}"] = 0.0

    for cont_key in DEFAULT_CONTAMINANTS:
        st.session_state[f"cont_{cont_key}"] = 0.0

    for transient_key in ("co2_avoided", "generated_pdf"):
        st.session_state.pop(transient_key, None)


def apply_normalization_callback():
    """Normalize component percentages to 100.00% before widgets re-instantiate."""
    current = {
        component: float(st.session_state[f"comp_{component}"])
        for component in DEFAULT_COMPOSITION
    }
    normalized = normalize_composition(current)
    st.session_state.composition.update(normalized)
    for component, value in normalized.items():
        st.session_state[f"comp_{component}"] = float(value)

    min_moisture = get_min_moisture(normalized.get("Organic Waste", 0.0))
    current_moisture = float(st.session_state.get("initial_moisture", 25.0))
    clamped_moisture = max(min_moisture, min(85.0, current_moisture))
    st.session_state["initial_moisture"] = clamped_moisture
    _sync_drying_keys_for_moisture(clamped_moisture)
    st.session_state.pop("generated_pdf", None)


def apply_waste_preset_callback():
    """Load typical composition and moisture preset for the selected waste type."""
    waste_type = st.session_state.get("waste_type", "Municipal")
    preset = WASTE_TYPE_PRESETS.get(waste_type)
    if not preset:
        return

    comp = preset["composition"]
    st.session_state.composition = comp.copy()
    for component, value in comp.items():
        st.session_state[f"comp_{component}"] = float(value)

    min_moisture = get_min_moisture(comp.get("Organic Waste", 0.0))
    new_moisture = max(min_moisture, float(preset["moisture"]))
    st.session_state["initial_moisture"] = new_moisture
    _sync_drying_keys_for_moisture(new_moisture)
    st.session_state.pop("generated_pdf", None)
