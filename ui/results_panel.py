"""
results_panel.py — Right-side results display for the Calorie & Macro Calculator.

Shows:
    - Summary metric cards (Target Calories, BMR, TDEE, BMI)
    - Macro breakdown table
    - Embedded matplotlib charts (donut + bar)
    - Health tips
    - 4-week weight projection table
"""

import customtkinter as ctk
from ui.charts import render_macro_donut, render_calorie_bars


# ── Colour tokens ─────────────────────────────────────────────
BG_DARK   = "#1a1a2e"
BG_CARD   = "#16213e"
BG_INPUT  = "#0f3460"
TEAL      = "#00d4aa"
AMBER     = "#f5a623"
CORAL     = "#ff6b6b"
PURPLE    = "#a855f7"
TEXT      = "#e0e0e0"
TEXT_DIM  = "#8899aa"
WHITE     = "#ffffff"


class ResultsPanel(ctk.CTkScrollableFrame):
    """
    Scrollable right panel that renders all calculation results.

    Call `display(results, inputs)` after a successful calculation to populate.
    Call `clear()` to reset to the empty placeholder state.
    """

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=BG_DARK,
            corner_radius=0,
            scrollbar_button_color=TEAL,
            scrollbar_button_hover_color="#00b894",
            **kwargs,
        )

        self._chart_frames: list[ctk.CTkFrame] = []   # for cleanup
        self._content_widgets: list = []               # everything to destroy on clear

        self._show_placeholder()

    # ══════════════════════════════════════════════════════════
    # Public API
    # ══════════════════════════════════════════════════════════

    def display(self, results: dict, inputs: dict) -> None:
        """Render the full results dashboard."""
        self.clear()

        self._section("📊  Your Results", size=18)

        # ── Summary Cards ─────────────────────────────────────
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.pack(fill="x", padx=12, pady=(4, 8))
        cards_frame.columnconfigure((0, 1), weight=1)

        self._metric_card(cards_frame, "🔥 Target Calories",
                          f"{results['target_calories']:.0f}", "kcal/day", TEAL, 0, 0)
        self._metric_card(cards_frame, "💓 BMR (Mifflin)",
                          f"{results['bmr_mifflin']:.0f}", "kcal/day", AMBER, 0, 1)
        self._metric_card(cards_frame, "⚡ TDEE",
                          f"{results['tdee']:.0f}", "kcal/day", PURPLE, 1, 0)
        self._metric_card(cards_frame, "📏 BMI",
                          f"{results['bmi']}", results['bmi_category'], CORAL, 1, 1)

        self._content_widgets.append(cards_frame)

        # ── Secondary BMR reference ───────────────────────────
        hb_label = ctk.CTkLabel(
            self,
            text=f"Harris-Benedict BMR (reference): {results['bmr_harris']:.0f} kcal/day",
            font=ctk.CTkFont(size=11), text_color=TEXT_DIM,
        )
        hb_label.pack(padx=16, pady=(0, 8))
        self._content_widgets.append(hb_label)

        # ── Extra metrics row ─────────────────────────────────
        extras = ctk.CTkFrame(self, fg_color="transparent")
        extras.pack(fill="x", padx=12, pady=(0, 8))
        extras.columnconfigure((0, 1, 2), weight=1)

        self._mini_card(extras, "💧 Water", f"{results['water_ml']:.0f} ml", 0)
        self._mini_card(extras, "🥩 Protein/kg", f"{results['protein_per_kg']} g/kg", 1)
        wk = results['weekly_change_kg']
        sign = "+" if wk >= 0 else ""
        self._mini_card(extras, "📉 Weekly Δ", f"{sign}{wk} kg", 2)
        self._content_widgets.append(extras)

        # ── Macro Breakdown Table ─────────────────────────────
        self._section("🍽️  Macronutrient Breakdown")
        table = self._build_macro_table(results["macros"])
        self._content_widgets.append(table)

        # ── Charts ────────────────────────────────────────────
        self._section("📈  Visual Breakdown")
        charts_row = ctk.CTkFrame(self, fg_color="transparent")
        charts_row.pack(fill="x", padx=8, pady=(0, 8))
        charts_row.columnconfigure((0, 1), weight=1)

        donut = render_macro_donut(charts_row, results["macros"])
        donut.grid(row=0, column=0, padx=4, pady=4, sticky="nsew")
        self._chart_frames.append(donut)

        bars = render_calorie_bars(
            charts_row,
            results["bmr_mifflin"], results["tdee"], results["target_calories"],
        )
        bars.grid(row=0, column=1, padx=4, pady=4, sticky="nsew")
        self._chart_frames.append(bars)

        self._content_widgets.append(charts_row)

        # ── Weekly Projection ─────────────────────────────────
        self._section("📅  4-Week Weight Projection")
        proj = self._build_projection_table(results["projection"])
        self._content_widgets.append(proj)

        # ── Health Tips ───────────────────────────────────────
        self._section("💡  Health Tips")
        tips_frame = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=12)
        tips_frame.pack(fill="x", padx=12, pady=(0, 16))
        for tip in results["tips"]:
            lbl = ctk.CTkLabel(
                tips_frame, text=tip,
                font=ctk.CTkFont(size=12), text_color=TEXT,
                anchor="w", wraplength=380, justify="left",
            )
            lbl.pack(fill="x", padx=14, pady=5)
        self._content_widgets.append(tips_frame)

    def clear(self) -> None:
        """Destroy all result widgets and show placeholder again."""
        for w in self._content_widgets:
            try:
                w.destroy()
            except Exception:
                pass
        for cf in self._chart_frames:
            try:
                cf.destroy()
            except Exception:
                pass
        self._content_widgets.clear()
        self._chart_frames.clear()

        # Also destroy placeholder if present
        if hasattr(self, "_placeholder") and self._placeholder:
            try:
                self._placeholder.destroy()
            except Exception:
                pass
            self._placeholder = None

    # ══════════════════════════════════════════════════════════
    # Private builders
    # ══════════════════════════════════════════════════════════

    def _show_placeholder(self) -> None:
        """Show 'enter your details' empty state."""
        self._placeholder = ctk.CTkFrame(self, fg_color="transparent")
        self._placeholder.pack(fill="both", expand=True, pady=80)

        ctk.CTkLabel(
            self._placeholder, text="🏋️",
            font=ctk.CTkFont(size=52),
        ).pack(pady=(0, 8))
        ctk.CTkLabel(
            self._placeholder,
            text="Enter your details and click\n⚡ Calculate to see results",
            font=ctk.CTkFont(size=15), text_color=TEXT_DIM,
            justify="center",
        ).pack()

    def _section(self, title: str, size: int = 15) -> None:
        """Add a section header label."""
        lbl = ctk.CTkLabel(
            self, text=title,
            font=ctk.CTkFont(size=size, weight="bold"), text_color=TEAL, anchor="w",
        )
        lbl.pack(fill="x", padx=14, pady=(14, 4))
        self._content_widgets.append(lbl)

    def _metric_card(self, parent, title, value, subtitle, accent, row, col) -> None:
        """Render a single summary metric card in a grid cell."""
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=12, height=100)
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        card.grid_propagate(False)

        ctk.CTkLabel(
            card, text=title,
            font=ctk.CTkFont(size=11), text_color=TEXT_DIM,
        ).pack(padx=10, pady=(10, 0), anchor="w")

        ctk.CTkLabel(
            card, text=value,
            font=ctk.CTkFont(size=26, weight="bold"), text_color=accent,
        ).pack(padx=10, pady=(2, 0), anchor="w")

        ctk.CTkLabel(
            card, text=subtitle,
            font=ctk.CTkFont(size=10), text_color=TEXT_DIM,
        ).pack(padx=10, pady=(0, 8), anchor="w")

    def _mini_card(self, parent, title, value, col) -> None:
        """Small metric card for secondary info."""
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=10, height=60)
        card.grid(row=0, column=col, padx=4, pady=2, sticky="nsew")
        card.grid_propagate(False)

        ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=10),
                     text_color=TEXT_DIM).pack(padx=8, pady=(8, 0), anchor="w")
        ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=WHITE).pack(padx=8, pady=(0, 6), anchor="w")

    def _build_macro_table(self, macros: dict) -> ctk.CTkFrame:
        """Build a table showing Macro | Grams | Kcal | % of total."""
        table = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=12)
        table.pack(fill="x", padx=12, pady=(0, 8))

        # Column config
        for c in range(4):
            table.columnconfigure(c, weight=1)

        # Header
        headers = ["Macro", "g / day", "kcal", "% Total"]
        for c, h in enumerate(headers):
            ctk.CTkLabel(
                table, text=h,
                font=ctk.CTkFont(size=11, weight="bold"), text_color=TEAL,
            ).grid(row=0, column=c, padx=8, pady=(10, 4))

        # Rows
        rows = [
            ("🥩 Protein", macros["protein_g"], macros["protein_kcal"], macros["protein_pct"]),
            ("🍞 Carbs",   macros["carbs_g"],   macros["carbs_kcal"],   macros["carbs_pct"]),
            ("🥑 Fat",     macros["fat_g"],      macros["fat_kcal"],    macros["fat_pct"]),
        ]
        colors = [TEAL, AMBER, CORAL]
        for r, (name, grams, kcal, pct) in enumerate(rows, start=1):
            ctk.CTkLabel(table, text=name, font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=colors[r-1]).grid(row=r, column=0, padx=8, pady=4)
            ctk.CTkLabel(table, text=f"{grams}",
                         font=ctk.CTkFont(size=12), text_color=TEXT).grid(row=r, column=1, padx=8, pady=4)
            ctk.CTkLabel(table, text=f"{kcal}",
                         font=ctk.CTkFont(size=12), text_color=TEXT).grid(row=r, column=2, padx=8, pady=4)
            ctk.CTkLabel(table, text=f"{pct*100:.0f}%",
                         font=ctk.CTkFont(size=12, weight="bold"), text_color=colors[r-1]).grid(row=r, column=3, padx=8, pady=4)

        # Bottom spacer
        ctk.CTkFrame(table, fg_color="transparent", height=8).grid(row=len(rows)+1, column=0, columnspan=4)

        return table

    def _build_projection_table(self, projection: list[dict]) -> ctk.CTkFrame:
        """Build the weekly weight-projection table."""
        table = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=12)
        table.pack(fill="x", padx=12, pady=(0, 8))

        for c in range(len(projection)):
            table.columnconfigure(c, weight=1)

        # Header row
        for c, p in enumerate(projection):
            header = "Now" if p["week"] == 0 else f"Wk {p['week']}"
            ctk.CTkLabel(
                table, text=header,
                font=ctk.CTkFont(size=10, weight="bold"), text_color=TEAL,
            ).grid(row=0, column=c, padx=4, pady=(10, 2))

        # Values row
        for c, p in enumerate(projection):
            ctk.CTkLabel(
                table, text=f"{p['weight_kg']} kg",
                font=ctk.CTkFont(size=13, weight="bold"), text_color=WHITE,
            ).grid(row=1, column=c, padx=4, pady=(0, 10))

        return table
