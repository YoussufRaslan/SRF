import streamlit as st
from utils.pdf_generator import create_pdf_report
from utils.session_state import reset_session_state


def _build_report_fingerprint(
    waste_type, input_mass, initial_moisture, process_config
) -> tuple:
    """Build a deterministic fingerprint of the current inputs for report staleness checks."""
    return (
        waste_type,
        float(input_mass),
        float(initial_moisture),
        str(process_config),
        tuple(sorted(st.session_state.composition.items())),
        tuple(sorted(st.session_state.contaminants.items())),
    )


def render_report_section(
    waste_type, input_mass, initial_moisture, process_config, results
):
    """Render the in-memory PDF report generation and reset controls section."""
    with st.container(border=True):
        st.subheader("📄 6. Export & Controls")

        fingerprint = _build_report_fingerprint(
            waste_type, input_mass, initial_moisture, process_config
        )

        col_gen, col_reset = st.columns(2)
        with col_gen:
            generate_clicked = st.button(
                "🖨 Generate PDF Report",
                key="btn_generate_pdf",
                type="primary",
                width="stretch",
            )
        with col_reset:
            st.button(
                "🧹 Reset All Inputs",
                key="btn_reset_all",
                on_click=reset_session_state,
                width="stretch",
            )

        if generate_clicked:
            try:
                report_data = {
                    "waste_type": waste_type,
                    "input_mass": input_mass,
                    "initial_moisture": initial_moisture,
                    "process_config": process_config,
                    "results": results,
                    "composition": st.session_state.composition.copy(),
                    "contaminants": st.session_state.contaminants.copy(),
                }
                filename, pdf_bytes = create_pdf_report(report_data)
                st.session_state["generated_pdf"] = {
                    "fingerprint": fingerprint,
                    "filename": filename,
                    "bytes": pdf_bytes,
                }
            except Exception as exc:
                st.error(f"Error generating report: {exc}")

        saved = st.session_state.get("generated_pdf")
        if saved:
            if saved["fingerprint"] == fingerprint:
                st.success("✅ Report ready for download.")
            else:
                st.caption(
                    "ℹ️ Inputs changed since last report — click **Generate PDF Report** to refresh."
                )

            st.download_button(
                "⬇️ Download PDF Report",
                data=saved["bytes"],
                file_name=saved["filename"],
                mime="application/pdf",
                type="primary",
                on_click="ignore",
                width="stretch",
            )
