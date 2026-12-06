import base64
from html import escape
from pathlib import Path
import streamlit as st

from config.constants import COMPONENT_COLORS, COMPONENT_SHORT_NAMES, EMOJIS


def resolve_asset_path(rel_path: str) -> Path:
    """Resolve an asset path relative to cwd or repository root."""
    candidate = Path(rel_path)
    if candidate.exists():
        return candidate
    return Path(__file__).resolve().parent.parent / rel_path


def is_dark_theme() -> bool:
    """Return True if the active Streamlit client theme is dark."""
    try:
        theme = getattr(st.context, "theme", None)
        return getattr(theme, "type", None) == "dark"
    except Exception:
        return False


def img_to_base64(img_path: str) -> str | None:
    """Convert image to base64 for HTML embedding."""
    path = resolve_asset_path(img_path)
    if path.exists():
        return base64.b64encode(path.read_bytes()).decode()
    st.error(f"Logo image not found at: {img_path}")
    return None


def normalize_composition(composition: dict) -> dict:
    """Normalize composition percentages to sum to exact 100.00%."""
    total = sum(composition.values())
    if total <= 0:
        return composition.copy()

    factor = 100.0 / total
    rounded = {component: round(value * factor, 2) for component, value in composition.items()}
    diff = round(100.0 - sum(rounded.values()), 2)
    if diff != 0:
        largest_key = max(rounded, key=rounded.get)
        rounded[largest_key] = round(rounded[largest_key] + diff, 2)
    return rounded


def create_composition_chart(
    composition: dict,
    figsize: tuple[float, float] = (6.2, 4.0),
    dark_mode: bool = False,
    for_pdf: bool = False,
):
    """Create a clean donut chart for non-zero waste components."""
    non_zero = {k: v for k, v in composition.items() if v > 0}
    if not non_zero:
        return None

    import matplotlib.pyplot as plt

    use_dark = dark_mode and not for_pdf
    edge_color = "#0e1117" if use_dark else "#ffffff"
    text_color = "#e2e8f0" if use_dark else "#1e293b"

    labels = [COMPONENT_SHORT_NAMES.get(k, k) for k in non_zero]
    values = list(non_zero.values())
    colors = [COMPONENT_COLORS.get(k, "#4a8bc9") for k in non_zero]

    fig, ax = plt.subplots(figsize=figsize)
    if for_pdf:
        fig.patch.set_facecolor("white")
        ax.set_facecolor("white")
    else:
        fig.patch.set_alpha(0.0)
        ax.set_facecolor("none")

    wedges, _texts, autotexts = ax.pie(
        values,
        labels=None,
        colors=colors,
        autopct=lambda pct: f"{pct:.1f}%" if pct >= 5 else "",
        startangle=90,
        pctdistance=0.77,
        wedgeprops={"width": 0.45, "linewidth": 1.5, "edgecolor": edge_color},
        textprops={"fontsize": 9, "fontweight": "bold", "color": "#ffffff"},
    )

    for autotext in autotexts:
        autotext.set_bbox(
            dict(facecolor="#0f172a", alpha=0.65, edgecolor="none", boxstyle="round,pad=0.2")
        )

    legend_labels = [f"{name}: {val:.1f}%" for name, val in zip(labels, values)]
    legend = ax.legend(
        wedges,
        legend_labels,
        title="Waste Fractions",
        loc="center left",
        bbox_to_anchor=(1.0, 0.5),
        frameon=False,
        fontsize=9,
        title_fontsize=10,
    )
    legend.get_title().set_color(text_color)
    legend.get_title().set_fontweight("bold")
    for item in legend.get_texts():
        item.set_color(text_color)

    ax.axis("equal")
    fig.tight_layout()
    return fig


def remove_emojis(text: str) -> str:
    """Strip non-ASCII characters and normalize common technical symbols for PDF output."""
    replacements = {
        "CO₂": "CO2",
        "→": "->",
        "≥": ">=",
        "≤": "<=",
        "—": "-",
        "–": "-",
        "·": "-",
    }
    cleaned = text
    for src, dst in replacements.items():
        cleaned = cleaned.replace(src, dst)
    ascii_text = cleaned.encode("ascii", errors="ignore").decode("ascii")
    return ascii_text.lstrip()


def create_process_flow_html(process_flow: list[str]) -> str:
    """Create a responsive wrapping HTML visualization of the process flow."""
    parts = [
        '<div style="display: flex; flex-wrap: wrap; align-items: center; '
        'justify-content: center; gap: 8px; padding: 12px 4px; margin: 6px 0;">'
    ]

    for i, step in enumerate(process_flow):
        emoji = EMOJIS.get(step, "⚙️")
        safe_step = escape(step)
        parts.append(
            f'<div style="'
            f'background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 100%); '
            f'color: #ffffff; '
            f'padding: 10px 14px; '
            f'border-radius: 10px; '
            f'font-weight: 600; '
            f'font-size: 0.9rem; '
            f'text-align: center; '
            f'min-width: 120px; '
            f'box-shadow: 0 2px 6px rgba(0, 0, 0, 0.18); '
            f'border: 1px solid rgba(255, 255, 255, 0.15);'
            f'">'
            f'<div style="font-size: 0.72rem; opacity: 0.85; letter-spacing: 0.04em; '
            f'text-transform: uppercase; margin-bottom: 2px;">Step {i + 1}</div>'
            f'<div>{emoji} {safe_step}</div>'
            f'</div>'
        )
        if i < len(process_flow) - 1:
            parts.append(
                '<div style="font-size: 1.25rem; font-weight: bold; color: #4CAF50; '
                'padding: 0 2px;">→</div>'
            )

    parts.append("</div>")
    return "".join(parts)
