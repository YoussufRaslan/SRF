from pathlib import Path
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

from config.constants import DEFAULT_COMPOSITION, DEFAULT_CONTAMINANTS, DRYING_METHODS
from utils.calculations import calculate_srf_production
from utils.helpers import create_process_flow_html, normalize_composition
from utils.pdf_generator import create_pdf_report


def _make_session_state(composition=None, contaminants=None):
    return SimpleNamespace(
        composition=(composition or DEFAULT_COMPOSITION).copy(),
        contaminants=(contaminants or DEFAULT_CONTAMINANTS).copy(),
        co2_avoided=0.0,
    )


def test_high_moisture_mechanical_press_coverage():
    """Moisture between 65% and 85% should allow Mechanical Press and dry to 40%."""
    min_m, max_m = DRYING_METHODS["Mechanical Press"]["applicable_moisture"]
    assert min_m == 55 and max_m == 85

    comp = DEFAULT_COMPOSITION.copy()
    comp["Plastic"] = 50.0
    comp["Paper & Cardboard"] = 50.0
    ss = _make_session_state(composition=comp)

    process_config = {
        "process_flow": ["Presorting", "Primary Shredding", "Mechanical Separation", "Drying"],
        "drying_method_1": "Mechanical Press",
        "drying_method_2": None,
        "shred_type": None,
    }
    results = calculate_srf_production(1000.0, 75.0, process_config, ss)
    assert results["effective_moisture"] == 40
    # 1000 * 0.95 * 0.97 = 921.5; dry mass = 921.5 * 0.25 = 230.375;
    # after drying to 40% moisture: 230.375 / 0.60 = 383.95833; * 0.95 loss = 364.7604
    assert results["output_mass"] == pytest.approx(364.7604, rel=1e-4)


def test_secondary_shredding_single_loss():
    """Secondary shredding should apply only the selected particle-size loss (no double 3% deduction)."""
    comp = DEFAULT_COMPOSITION.copy()
    comp["Plastic"] = 100.0
    ss = _make_session_state(composition=comp)

    process_config = {
        "process_flow": [
            "Presorting",
            "Primary Shredding",
            "Mechanical Separation",
            "Secondary Shredding",
        ],
        "drying_method_1": None,
        "drying_method_2": None,
        "shred_type": "Fine (<50mm)",
    }
    results = calculate_srf_production(1000.0, 15.0, process_config, ss)
    expected_mass = 1000.0 * 0.95 * 0.97 * 0.95
    assert results["output_mass"] == pytest.approx(expected_mass, rel=1e-6)


def test_classification_thresholds():
    """Verify EN ISO 21640 / EN 15359 classification boundaries."""
    comp = DEFAULT_COMPOSITION.copy()
    comp["Plastic"] = 100.0
    contam = {"Chlorine": 1.6, "Mercury_median": 0.01, "Mercury_80th": 0.02}
    ss = _make_session_state(composition=comp, contaminants=contam)

    process_config = {
        "process_flow": ["Presorting", "Primary Shredding", "Mechanical Separation"],
        "drying_method_1": None,
        "drying_method_2": None,
        "shred_type": None,
    }
    results = calculate_srf_production(1000.0, 10.0, process_config, ss)
    assert results["cl_class"] == 5
    assert results["ncv_class"] == 1
    assert results["hg_class"] == 1
    assert results["srf_class"] == 5


def test_normalize_composition_exact_sum():
    """Normalized components should sum to exact 100.00%."""
    raw = {
        "Plastic": 10.0,
        "Paper & Cardboard": 10.0,
        "Metals": 10.0,
        "Textiles": 0.0,
        "Organic Waste": 0.0,
        "Inert Materials (wood, glass, diapers,...)": 0.0,
        "Other Materials": 0.0,
    }
    normalized = normalize_composition(raw)
    assert round(sum(normalized.values()), 2) == 100.00


def test_pdf_generation_in_memory_zero_disk_artifacts(tmp_path, monkeypatch):
    """PDF generation should return valid PDF bytes for both empty and populated data without disk files."""
    monkeypatch.chdir(tmp_path)

    for comp in (
        DEFAULT_COMPOSITION.copy(),
        {**DEFAULT_COMPOSITION, "Plastic": 60.0, "Paper & Cardboard": 40.0},
    ):
        ss = _make_session_state(composition=comp, contaminants={**DEFAULT_CONTAMINANTS, "Chlorine": 1.6})
        process_config = {
            "process_flow": [
                "Presorting",
                "Primary Shredding",
                "Mechanical Separation",
                "Drying",
                "Secondary Shredding",
            ],
            "drying_method_1": "Rotary Drum",
            "drying_method_2": None,
            "shred_type": "Fine (<50mm)",
            "intermediate_moisture": 10,
            "final_moisture": 10,
        }
        results = calculate_srf_production(1000.0, 25.0, process_config, ss)
        filename, pdf_bytes = create_pdf_report(
            {
                "waste_type": "Municipal",
                "input_mass": 1000.0,
                "initial_moisture": 25.0,
                "process_config": process_config,
                "results": results,
                "composition": comp,
                "contaminants": ss.contaminants,
            }
        )
        assert filename.startswith("SRF_Report_") and filename.endswith(".pdf")
        assert pdf_bytes.startswith(b"%PDF-")
        assert list(Path(tmp_path).iterdir()) == []


def test_process_flow_html_wrapping():
    """Process flow diagram should wrap cleanly without horizontal clipping."""
    html = create_process_flow_html(
        ["Presorting", "Primary Shredding", "Mechanical Separation", "Drying", "Secondary Shredding"]
    )
    assert "flex-wrap: wrap" in html
    assert "Secondary Shredding" in html


def test_apptest_calculator_flows():
    """End-to-end Streamlit AppTest covering preset, normalize, reset, and PDF generation."""
    home_path = Path(__file__).resolve().parent.parent / "Home.py"
    at = AppTest.from_file(str(home_path), default_timeout=15)
    at.run()
    assert len(at.exception) == 0

    # Load preset
    load_btn = next(b for b in at.button if "Load Typical" in b.label)
    load_btn.click().run()
    assert len(at.exception) == 0
    assert at.session_state["comp_Plastic"] == 18.0
    assert sum(at.session_state["composition"].values()) == pytest.approx(100.0, abs=0.01)

    # Modify a component and normalize back to 100%
    plastic_input = next(n for n in at.number_input if "Plastic" in n.label)
    plastic_input.set_value(50.0).run()
    norm_btn = next(b for b in at.button if "Normalize to 100%" in b.label)
    norm_btn.click().run()
    assert len(at.exception) == 0
    assert sum(at.session_state["composition"].values()) == pytest.approx(100.0, abs=0.01)

    # Set mass and secondary shredding, generate PDF
    mass_input = next(n for n in at.number_input if "Total Waste Mass" in n.label)
    mass_input.set_value(1000.0).run()
    shred_cb = next(c for c in at.checkbox if "Include Secondary Shredding" in c.label)
    shred_cb.check().run()
    gen_btn = next(b for b in at.button if "Generate PDF Report" in b.label)
    gen_btn.click().run()
    assert len(at.exception) == 0
    assert "generated_pdf" in at.session_state
    assert at.session_state["generated_pdf"]["bytes"].startswith(b"%PDF-")

    # Reset all inputs
    reset_btn = next(b for b in at.button if "Reset All Inputs" in b.label)
    reset_btn.click().run()
    assert len(at.exception) == 0
    assert at.session_state["input_mass"] == 0.0
    assert at.session_state["initial_moisture"] == 25.0
    assert at.session_state["include_secondary_shredding"] is False
    assert at.session_state["drying_method_1"] == "Rotary Drum"
    assert at.session_state["drying_method_2"] is None
    assert all(at.session_state[f"comp_{k}"] == 0.0 for k in DEFAULT_COMPOSITION)
    assert "generated_pdf" not in at.session_state

    # Normalize arbitrary non-preset inputs (Plastic=20, Textiles=30 -> 40/60)
    plastic_input = next(n for n in at.number_input if "Plastic" in n.label)
    plastic_input.set_value(20.0).run()
    textiles_input = next(n for n in at.number_input if "Textiles" in n.label)
    textiles_input.set_value(30.0).run()
    norm_btn = next(b for b in at.button if "Normalize to 100%" in b.label)
    norm_btn.click().run()
    assert len(at.exception) == 0
    assert at.session_state["comp_Plastic"] == pytest.approx(40.0, abs=0.01)
    assert at.session_state["comp_Textiles"] == pytest.approx(60.0, abs=0.01)
    assert sum(at.session_state["composition"].values()) == pytest.approx(100.0, abs=0.01)

    # Change drying method and contaminant, then reset again
    dry_select = next(s for s in at.selectbox if "Primary Drying Method" in s.label)
    dry_select.set_value("Belt Dryer").run()
    cl_input = next(n for n in at.number_input if "Chlorine" in n.label)
    cl_input.set_value(0.8).run()
    reset_btn = next(b for b in at.button if "Reset All Inputs" in b.label)
    reset_btn.click().run()
    assert len(at.exception) == 0
    assert at.session_state["drying_method_1"] == "Rotary Drum"
    assert at.session_state["drying_method_2"] is None
    assert at.session_state["cont_Chlorine"] == 0.0
    assert at.session_state["input_mass"] == 0.0
    assert all(at.session_state[f"comp_{k}"] == 0.0 for k in DEFAULT_COMPOSITION)


def test_home_lazy_startup_imports_and_chart():
    """Home.py should not eagerly import utils.helpers or views at module import time."""
    import ast
    import matplotlib.pyplot as plt
    from utils.helpers import create_composition_chart

    home_source = (Path(__file__).resolve().parent.parent / "Home.py").read_text(encoding="utf-8")
    tree = ast.parse(home_source)
    top_level_imports = []
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module:
            top_level_imports.append(node.module)
        elif isinstance(node, ast.Import):
            top_level_imports.extend(alias.name for alias in node.names)

    assert "utils.helpers" not in top_level_imports
    assert "views.calculator" not in top_level_imports
    assert "views.about" not in top_level_imports

    assert create_composition_chart(DEFAULT_COMPOSITION.copy()) is None
    fig = create_composition_chart({**DEFAULT_COMPOSITION, "Plastic": 100.0})
    assert fig is not None
    plt.close(fig)
