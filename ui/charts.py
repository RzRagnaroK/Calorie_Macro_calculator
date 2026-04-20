"""
charts.py — Matplotlib chart rendering embedded in CustomTkinter frames.

Provides:
    - Donut (pie) chart for macro ratio
    - Horizontal bar chart comparing BMR / TDEE / Target Calories
"""

import matplotlib
matplotlib.use("Agg")                           # non-interactive backend

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import customtkinter as ctk


# ── Colour tokens (match the app palette) ────────────────────
BG_DARK   = "#1a1a2e"
BG_CARD   = "#16213e"
TEAL      = "#00d4aa"
AMBER     = "#f5a623"
CORAL     = "#ff6b6b"
PURPLE    = "#a855f7"
TEXT      = "#e0e0e0"


def _apply_dark_style(fig: Figure) -> None:
    """Apply the app's dark theme to a matplotlib Figure."""
    fig.patch.set_facecolor(BG_CARD)
    for ax in fig.axes:
        ax.set_facecolor(BG_CARD)
        ax.tick_params(colors=TEXT, labelsize=9)
        for spine in ax.spines.values():
            spine.set_color("#2a2a4a")


def render_macro_donut(parent: ctk.CTkFrame, macros: dict) -> ctk.CTkFrame:
    """
    Render a donut/pie chart showing protein / carbs / fat ratio.

    Args:
        parent: CTkFrame to embed the chart in.
        macros: dict with protein_g, carbs_g, fat_g keys.

    Returns:
        The frame containing the canvas (for later cleanup).
    """
    frame = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=12)

    values = [macros["protein_g"], macros["carbs_g"], macros["fat_g"]]
    labels = ["Protein", "Carbs", "Fat"]
    colors = [TEAL, AMBER, CORAL]

    fig = Figure(figsize=(3.2, 3.2), dpi=100)
    ax = fig.add_subplot(111)
    _apply_dark_style(fig)

    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        colors=colors,
        autopct="%1.0f%%",
        startangle=90,
        pctdistance=0.78,
        wedgeprops=dict(width=0.42, edgecolor=BG_CARD, linewidth=2),
    )

    # Style the text
    for t in texts:
        t.set_color(TEXT)
        t.set_fontsize(9)
        t.set_fontweight("bold")
    for t in autotexts:
        t.set_color("#ffffff")
        t.set_fontsize(8)
        t.set_fontweight("bold")

    # Centre label
    ax.text(0, 0, "Macros", ha="center", va="center",
            fontsize=11, fontweight="bold", color=TEXT)

    fig.tight_layout(pad=0.5)

    canvas = FigureCanvasTkAgg(fig, master=frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

    return frame


def render_calorie_bars(parent: ctk.CTkFrame, bmr: float, tdee: float, target: float) -> ctk.CTkFrame:
    """
    Render a horizontal bar chart comparing BMR, TDEE, and Target Calories.

    Args:
        parent: CTkFrame to embed the chart in.
        bmr:    Basal Metabolic Rate.
        tdee:   Total Daily Energy Expenditure.
        target: Adjusted calorie target.

    Returns:
        The frame containing the canvas.
    """
    frame = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=12)

    labels = ["BMR", "TDEE", "Target"]
    values = [bmr, tdee, target]
    colors = [PURPLE, AMBER, TEAL]

    fig = Figure(figsize=(3.8, 2.2), dpi=100)
    ax = fig.add_subplot(111)
    _apply_dark_style(fig)

    bars = ax.barh(labels, values, color=colors, height=0.55, edgecolor=BG_CARD, linewidth=1.5)

    # Value labels on bars
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_width() + 20, bar.get_y() + bar.get_height() / 2,
            f"{val:.0f}",
            va="center", ha="left", color=TEXT, fontsize=9, fontweight="bold",
        )

    ax.set_xlabel("kcal / day", color=TEXT, fontsize=9)
    ax.set_xlim(0, max(values) * 1.25)
    ax.invert_yaxis()

    for label in ax.get_yticklabels():
        label.set_color(TEXT)
        label.set_fontweight("bold")

    fig.tight_layout(pad=0.8)

    canvas = FigureCanvasTkAgg(fig, master=frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

    return frame
