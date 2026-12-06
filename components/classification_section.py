import streamlit as st

from config.constants import CLASS_COLORS
from utils.helpers import is_dark_theme


def render_classification_section(results: dict):
    """Render the SRF quality classification section."""
    with st.container(border=True):
        st.subheader("📈 5. SRF Quality Classification (EN ISO 21640)")

        overall_class = results["srf_class"]
        badge_color = CLASS_COLORS.get(overall_class, "#64748b")
        st.markdown(
            f"""
            <div style="
                display: inline-flex;
                align-items: center;
                gap: 10px;
                padding: 8px 16px;
                border-radius: 999px;
                background: {badge_color}22;
                border: 1px solid {badge_color};
                color: {badge_color};
                font-weight: 700;
                font-size: 0.95rem;
                margin-bottom: 12px;
            ">
                Overall SRF Class {overall_class} (1 = Best, 5 = Worst)
            </div>
            """,
            unsafe_allow_html=True,
        )

        m1, m2 = st.columns(2)
        with m1:
            st.metric(
                "Net Calorific Value (NCV)",
                f"{results['ncv']:.1f} MJ/kg",
                delta=f"Class {results['ncv_class']}",
                delta_color="off",
                border=True,
            )
        with m2:
            st.metric(
                "Chlorine",
                f"{results['cl_percent']:.2f}%",
                delta=f"Class {results['cl_class']}",
                delta_color="off",
                border=True,
            )
        st.metric(
            "Mercury (Median / 80th Percentile)",
            f"{results['hg_median']:.3f} / {results['hg_80th']:.3f} mg/MJ",
            delta=f"Class {results['hg_class']}",
            delta_color="off",
            border=True,
        )

        class_data = {
            "Parameter": ["NCV", "Chlorine", "Mercury"],
            "Class": [results["ncv_class"], results["cl_class"], results["hg_class"]],
            "Values": [
                f"{results['ncv']:.2f} MJ/kg",
                f"{results['cl_percent']:.2f}%",
                f"{results['hg_median']:.3f}/{results['hg_80th']:.3f}",
            ],
        }
        _create_classification_chart(class_data, dark_mode=is_dark_theme())
        _display_classification_warnings(results)


def _create_classification_chart(class_data: dict, dark_mode: bool = False):
    """Create and display the theme-aware classification chart."""
    import matplotlib.pyplot as plt

    text_color = "#e2e8f0" if dark_mode else "#1e293b"
    grid_color = "#475569" if dark_mode else "#cbd5e1"
    edge_color = "#e2e8f0" if dark_mode else "#1e293b"

    fig, ax = plt.subplots(figsize=(9.5, 4.2))
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")

    bar_colors = [CLASS_COLORS[c] for c in class_data["Class"]]
    ax.barh(
        class_data["Parameter"],
        class_data["Class"],
        color=bar_colors,
        edgecolor=edge_color,
        linewidth=0.8,
        height=0.55,
    )

    for i, (class_val, value) in enumerate(zip(class_data["Class"], class_data["Values"])):
        ax.text(
            class_val + 0.1,
            i,
            f"Class {class_val} ({value})",
            va="center",
            ha="left",
            fontweight="bold",
            fontsize=9.5,
            color=text_color,
        )

    ax.set_xlim(0, 6.4)
    ax.set_xticks(range(1, 6))
    ax.set_xlabel("Quality Class (1 = Best, 5 = Worst)", color=text_color, fontsize=10)
    ax.set_title(
        "SRF Quality Classification — EN ISO 21640 (formerly EN 15359)",
        color=text_color,
        fontsize=11.5,
        fontweight="bold",
        pad=10,
    )
    ax.tick_params(colors=text_color)
    ax.grid(axis="x", linestyle="--", alpha=0.55, color=grid_color)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("bottom", "left"):
        ax.spines[spine].set_color(grid_color)

    legend_labels = ["Class 1 (Best)", "Class 2", "Class 3", "Class 4", "Class 5 (Worst)"]
    legend = ax.legend(
        handles=[plt.Rectangle((0, 0), 1, 1, color=CLASS_COLORS[i]) for i in range(1, 6)],
        labels=legend_labels,
        title="Classification Scale",
        bbox_to_anchor=(1.02, 1),
        loc="upper left",
        frameon=False,
        fontsize=9,
        title_fontsize=9.5,
    )
    legend.get_title().set_color(text_color)
    legend.get_title().set_fontweight("bold")
    for item in legend.get_texts():
        item.set_color(text_color)

    fig.tight_layout()
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)


def _display_classification_warnings(results: dict):
    """Display classification-related warnings."""
    if results["cl_class"] == 5:
        st.warning(
            "⚠️ High Chlorine Content: Exceeds 1.5% (Class 5) — may cause corrosion and HCl/emissions issues"
        )

    if results["hg_class"] >= 4:
        st.warning(
            f"⚠️ High Mercury Content: Class {results['hg_class']} — potential environmental hazard"
        )

    if results["srf_class"] >= 4:
        st.error(
            "🚨 Class 4/5 SRF — May not meet quality requirements for most energy recovery applications"
        )
