"""
input_panel.py — Left-side input form for the Calorie & Macro Calculator.

Handles:
    - All user input fields with placeholder text and validation
    - Metric ↔ Imperial toggle with live field recalculation
    - Calculate, Clear, Save/Load profile, and Export buttons
"""

import customtkinter as ctk
from typing import Callable, Optional


# ── Colour tokens ─────────────────────────────────────────────
BG_DARK    = "#1a1a2e"
BG_CARD    = "#16213e"
BG_INPUT   = "#0f3460"
TEAL       = "#00d4aa"
TEAL_HOVER = "#00b894"
AMBER      = "#f5a623"
RED        = "#ff6b6b"
TEXT       = "#e0e0e0"
TEXT_DIM   = "#8899aa"
BORDER     = "#2a2a4a"


class InputPanel(ctk.CTkScrollableFrame):
    """
    Scrollable left panel containing all input fields and action buttons.

    Attributes:
        on_calculate:  callback invoked when the user clicks 'Calculate'.
        on_clear:      callback invoked when the user clicks 'Clear'.
        on_save:       callback invoked when the user clicks 'Save Profile'.
        on_load:       callback invoked when the user clicks 'Load Profile'.
        on_export_txt: callback for TXT export.
        on_export_pdf: callback for PDF export.
    """

    def __init__(
        self,
        master,
        on_calculate: Optional[Callable] = None,
        on_clear: Optional[Callable] = None,
        on_save: Optional[Callable] = None,
        on_load: Optional[Callable] = None,
        on_export_txt: Optional[Callable] = None,
        on_export_pdf: Optional[Callable] = None,
        **kwargs,
    ):
        super().__init__(
            master,
            fg_color=BG_DARK,
            corner_radius=0,
            scrollbar_button_color=TEAL,
            scrollbar_button_hover_color=TEAL_HOVER,
            **kwargs,
        )

        self.on_calculate  = on_calculate
        self.on_clear      = on_clear
        self.on_save       = on_save
        self.on_load       = on_load
        self.on_export_txt = on_export_txt
        self.on_export_pdf = on_export_pdf

        # Current unit system
        self._unit_system = "Metric"   # or "Imperial"

        # ── Storage for entry widgets ──
        self.entries: dict[str, ctk.CTkEntry] = {}
        self.dropdowns: dict[str, ctk.CTkComboBox] = {}
        self.error_labels: dict[str, ctk.CTkLabel] = {}

        self._build_ui()

    # ══════════════════════════════════════════════════════════
    # UI Construction
    # ══════════════════════════════════════════════════════════

    def _build_ui(self) -> None:
        """Construct every widget in the input panel."""

        # ── Section: Unit Toggle ──────────────────────────────
        self._section_label("📏  Unit System")
        self.unit_toggle = ctk.CTkSegmentedButton(
            self,
            values=["Metric", "Imperial"],
            command=self._on_unit_toggle,
            font=ctk.CTkFont(size=13, weight="bold"),
            selected_color=TEAL,
            selected_hover_color=TEAL_HOVER,
            unselected_color=BG_INPUT,
            unselected_hover_color="#1a4a7a",
            text_color="#ffffff",
            corner_radius=8,
        )
        self.unit_toggle.set("Metric")
        self.unit_toggle.pack(fill="x", padx=16, pady=(0, 12))

        # ── Section: Personal Info ────────────────────────────
        self._section_label("👤  Personal Information")
        self._add_entry("name", "Full Name", placeholder="e.g. John Doe")
        self._add_entry("age", "Age", placeholder="10 – 100")
        self._add_dropdown("gender", "Gender", ["Male", "Female"])

        # ── Section: Body Measurements ────────────────────────
        self._section_label("📐  Body Measurements")
        self._build_weight_field()
        self._build_height_field()

        # ── Section: Activity & Goals ─────────────────────────
        self._section_label("🎯  Activity & Goals")
        self._add_dropdown(
            "activity", "Activity Level",
            ["Sedentary", "Lightly Active", "Moderately Active", "Very Active", "Super Active"],
        )
        self._add_dropdown(
            "goal", "Primary Goal",
            ["Fat Loss (Cut)", "Maintain", "Muscle Gain (Bulk)"],
        )
        self._add_dropdown(
            "diet", "Diet Preference",
            ["Balanced", "High Protein", "Keto", "Low Carb", "High Carb"],
        )

        # ── Calculate Button ──────────────────────────────────
        self._spacer(16)
        self.calc_btn = ctk.CTkButton(
            self,
            text="⚡  Calculate",
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=TEAL,
            hover_color=TEAL_HOVER,
            text_color="#000000",
            height=48,
            corner_radius=10,
            command=self._handle_calculate,
        )
        self.calc_btn.pack(fill="x", padx=16, pady=(4, 6))

        # ── Error Area ────────────────────────────────────────
        self.global_error = ctk.CTkLabel(
            self, text="", text_color=RED,
            font=ctk.CTkFont(size=11), wraplength=280, justify="left",
        )
        self.global_error.pack(fill="x", padx=16, pady=(0, 4))

        # ── Action Buttons Row ────────────────────────────────
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=16, pady=(2, 4))
        btn_frame.columnconfigure((0, 1), weight=1)

        self._small_btn(btn_frame, "💾 Save", TEAL, self._handle_save, 0, 0)
        self._small_btn(btn_frame, "📂 Load", AMBER, self._handle_load, 0, 1)

        btn_frame2 = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame2.pack(fill="x", padx=16, pady=(2, 4))
        btn_frame2.columnconfigure((0, 1), weight=1)

        self._small_btn(btn_frame2, "📄 TXT", "#7c8db0", self._handle_export_txt, 0, 0)
        self._small_btn(btn_frame2, "📑 PDF", "#7c8db0", self._handle_export_pdf, 0, 1)

        # ── Clear Button ──────────────────────────────────────
        self.clear_btn = ctk.CTkButton(
            self,
            text="🔄  Clear / Reset",
            font=ctk.CTkFont(size=13),
            fg_color="#2a2a4a",
            hover_color="#3a3a5a",
            text_color=TEXT_DIM,
            height=36,
            corner_radius=8,
            command=self._handle_clear,
        )
        self.clear_btn.pack(fill="x", padx=16, pady=(2, 16))

    # ══════════════════════════════════════════════════════════
    # Widget Builders (private)
    # ══════════════════════════════════════════════════════════

    def _section_label(self, text: str) -> None:
        """Add a styled section header."""
        ctk.CTkLabel(
            self, text=text,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=TEAL, anchor="w",
        ).pack(fill="x", padx=16, pady=(14, 4))

    def _spacer(self, height: int = 8) -> None:
        ctk.CTkFrame(self, fg_color="transparent", height=height).pack(fill="x")

    def _add_entry(self, key: str, label: str, placeholder: str = "") -> ctk.CTkEntry:
        """Add a labelled text entry."""
        ctk.CTkLabel(
            self, text=label,
            font=ctk.CTkFont(size=12), text_color=TEXT_DIM, anchor="w",
        ).pack(fill="x", padx=18, pady=(4, 0))

        entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            font=ctk.CTkFont(size=13),
            fg_color=BG_INPUT,
            border_color=BORDER,
            text_color=TEXT,
            corner_radius=8,
            height=36,
        )
        entry.pack(fill="x", padx=16, pady=(2, 2))
        self.entries[key] = entry

        # Inline error label (hidden initially)
        err = ctk.CTkLabel(self, text="", text_color=RED, font=ctk.CTkFont(size=10), anchor="w")
        err.pack(fill="x", padx=18, pady=0)
        self.error_labels[key] = err

        return entry

    def _add_dropdown(self, key: str, label: str, values: list[str]) -> ctk.CTkComboBox:
        """Add a labelled dropdown / combo box."""
        ctk.CTkLabel(
            self, text=label,
            font=ctk.CTkFont(size=12), text_color=TEXT_DIM, anchor="w",
        ).pack(fill="x", padx=18, pady=(4, 0))

        combo = ctk.CTkComboBox(
            self,
            values=values,
            font=ctk.CTkFont(size=13),
            fg_color=BG_INPUT,
            border_color=BORDER,
            button_color=TEAL,
            button_hover_color=TEAL_HOVER,
            dropdown_fg_color=BG_CARD,
            dropdown_hover_color=TEAL,
            dropdown_text_color=TEXT,
            text_color=TEXT,
            corner_radius=8,
            height=36,
            state="readonly",
        )
        combo.set(values[0])
        combo.pack(fill="x", padx=16, pady=(2, 2))
        self.dropdowns[key] = combo
        return combo

    def _small_btn(self, parent, text, color, cmd, row, col) -> None:
        """Place a small action button in a grid."""
        btn = ctk.CTkButton(
            parent, text=text,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=color, hover_color=self._darken(color),
            text_color="#000000" if color in (TEAL, AMBER) else TEXT,
            height=34, corner_radius=8,
            command=cmd,
        )
        btn.grid(row=row, column=col, padx=4, pady=2, sticky="ew")

    @staticmethod
    def _darken(hex_color: str, factor: float = 0.8) -> str:
        """Darken a hex colour for hover states."""
        c = hex_color.lstrip("#")
        r, g, b = int(c[:2], 16), int(c[2:4], 16), int(c[4:], 16)
        r, g, b = int(r * factor), int(g * factor), int(b * factor)
        return f"#{r:02x}{g:02x}{b:02x}"

    # ── Weight / Height special fields ────────────────────────

    def _build_weight_field(self) -> None:
        """Build weight entry with unit label that updates on toggle."""
        ctk.CTkLabel(
            self, text="Weight",
            font=ctk.CTkFont(size=12), text_color=TEXT_DIM, anchor="w",
        ).pack(fill="x", padx=18, pady=(4, 0))

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(2, 2))
        row.columnconfigure(0, weight=1)

        entry = ctk.CTkEntry(
            row, placeholder_text="e.g. 70",
            font=ctk.CTkFont(size=13), fg_color=BG_INPUT,
            border_color=BORDER, text_color=TEXT, corner_radius=8, height=36,
        )
        entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.entries["weight"] = entry

        self.weight_unit_label = ctk.CTkLabel(
            row, text="kg", font=ctk.CTkFont(size=12, weight="bold"),
            text_color=AMBER, width=36,
        )
        self.weight_unit_label.grid(row=0, column=1)

        err = ctk.CTkLabel(self, text="", text_color=RED, font=ctk.CTkFont(size=10), anchor="w")
        err.pack(fill="x", padx=18, pady=0)
        self.error_labels["weight"] = err

    def _build_height_field(self) -> None:
        """Build height entry/entries — single field for metric, two for imperial."""
        self.height_label = ctk.CTkLabel(
            self, text="Height",
            font=ctk.CTkFont(size=12), text_color=TEXT_DIM, anchor="w",
        )
        self.height_label.pack(fill="x", padx=18, pady=(4, 0))

        # ── Metric row (single cm entry) ──
        self.height_metric_row = ctk.CTkFrame(self, fg_color="transparent")
        self.height_metric_row.pack(fill="x", padx=16, pady=(2, 2))
        self.height_metric_row.columnconfigure(0, weight=1)

        entry_cm = ctk.CTkEntry(
            self.height_metric_row, placeholder_text="e.g. 175",
            font=ctk.CTkFont(size=13), fg_color=BG_INPUT,
            border_color=BORDER, text_color=TEXT, corner_radius=8, height=36,
        )
        entry_cm.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.entries["height"] = entry_cm

        ctk.CTkLabel(
            self.height_metric_row, text="cm",
            font=ctk.CTkFont(size=12, weight="bold"), text_color=AMBER, width=36,
        ).grid(row=0, column=1)

        # ── Imperial row (ft + in) ──
        self.height_imperial_row = ctk.CTkFrame(self, fg_color="transparent")
        # NOT packed yet — shown only when Imperial is selected
        self.height_imperial_row.columnconfigure((0, 2), weight=1)

        entry_ft = ctk.CTkEntry(
            self.height_imperial_row, placeholder_text="ft",
            font=ctk.CTkFont(size=13), fg_color=BG_INPUT,
            border_color=BORDER, text_color=TEXT, corner_radius=8, height=36, width=60,
        )
        entry_ft.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.entries["height_ft"] = entry_ft

        ctk.CTkLabel(
            self.height_imperial_row, text="ft",
            font=ctk.CTkFont(size=11, weight="bold"), text_color=AMBER,
        ).grid(row=0, column=1, padx=(0, 8))

        entry_in = ctk.CTkEntry(
            self.height_imperial_row, placeholder_text="in",
            font=ctk.CTkFont(size=13), fg_color=BG_INPUT,
            border_color=BORDER, text_color=TEXT, corner_radius=8, height=36, width=60,
        )
        entry_in.grid(row=0, column=2, sticky="ew", padx=(0, 4))
        self.entries["height_in"] = entry_in

        ctk.CTkLabel(
            self.height_imperial_row, text="in",
            font=ctk.CTkFont(size=11, weight="bold"), text_color=AMBER,
        ).grid(row=0, column=3)

        err = ctk.CTkLabel(self, text="", text_color=RED, font=ctk.CTkFont(size=10), anchor="w")
        err.pack(fill="x", padx=18, pady=0)
        self.error_labels["height"] = err

    # ══════════════════════════════════════════════════════════
    # Unit Toggle Handler
    # ══════════════════════════════════════════════════════════

    def _on_unit_toggle(self, value: str) -> None:
        """
        Switch between Metric and Imperial layouts and convert existing values.
        """
        from utils import lbs_to_kg, kg_to_lbs, ft_in_to_cm, cm_to_ft_in

        old_system = self._unit_system
        self._unit_system = value

        # ── Convert weight ──
        weight_str = self.entries["weight"].get().strip()
        if weight_str:
            try:
                w = float(weight_str)
                if old_system == "Metric" and value == "Imperial":
                    converted = kg_to_lbs(w)
                elif old_system == "Imperial" and value == "Metric":
                    converted = lbs_to_kg(w)
                else:
                    converted = w
                self.entries["weight"].delete(0, "end")
                self.entries["weight"].insert(0, str(round(converted, 1)))
            except ValueError:
                pass

        # ── Convert height ──
        if old_system == "Metric" and value == "Imperial":
            height_str = self.entries["height"].get().strip()
            if height_str:
                try:
                    cm = float(height_str)
                    ft, inches = cm_to_ft_in(cm)
                    self.entries["height_ft"].delete(0, "end")
                    self.entries["height_ft"].insert(0, str(ft))
                    self.entries["height_in"].delete(0, "end")
                    self.entries["height_in"].insert(0, str(inches))
                except ValueError:
                    pass

        elif old_system == "Imperial" and value == "Metric":
            ft_str = self.entries["height_ft"].get().strip()
            in_str = self.entries["height_in"].get().strip()
            if ft_str and in_str:
                try:
                    cm = ft_in_to_cm(float(ft_str), float(in_str))
                    self.entries["height"].delete(0, "end")
                    self.entries["height"].insert(0, str(round(cm, 1)))
                except ValueError:
                    pass

        # ── Swap visible height rows ──
        if value == "Imperial":
            self.height_metric_row.pack_forget()
            self.height_imperial_row.pack(fill="x", padx=16, pady=(2, 2),
                                          after=self.height_label)
            self.weight_unit_label.configure(text="lbs")
            self.entries["weight"].configure(placeholder_text="e.g. 154")
        else:
            self.height_imperial_row.pack_forget()
            self.height_metric_row.pack(fill="x", padx=16, pady=(2, 2),
                                        after=self.height_label)
            self.weight_unit_label.configure(text="kg")
            self.entries["weight"].configure(placeholder_text="e.g. 70")

    # ══════════════════════════════════════════════════════════
    # Data Collection
    # ══════════════════════════════════════════════════════════

    def get_unit_system(self) -> str:
        """Return current unit system ('Metric' or 'Imperial')."""
        return self._unit_system

    def get_all_inputs(self) -> dict:
        """Gather every input value into a flat dictionary."""
        data = {}
        for key, entry in self.entries.items():
            data[key] = entry.get().strip()
        for key, combo in self.dropdowns.items():
            data[key] = combo.get()
        return data

    def set_all_inputs(self, data: dict) -> None:
        """Populate the form from a data dictionary (for profile loading)."""
        for key, entry in self.entries.items():
            if key in data:
                entry.delete(0, "end")
                entry.insert(0, str(data[key]))
        for key, combo in self.dropdowns.items():
            if key in data:
                combo.set(data[key])
        # Restore unit system
        if "unit_system" in data:
            self.unit_toggle.set(data["unit_system"])
            self._on_unit_toggle(data["unit_system"])

    def clear_all(self) -> None:
        """Reset every field to its default state."""
        for entry in self.entries.values():
            entry.delete(0, "end")
        for key, combo in self.dropdowns.items():
            combo.set(combo.cget("values")[0] if combo.cget("values") else "")
        self.global_error.configure(text="")
        for err in self.error_labels.values():
            err.configure(text="")
        self.unit_toggle.set("Metric")
        self._on_unit_toggle("Metric")

    def show_errors(self, errors: list[str]) -> None:
        """Display validation errors below the Calculate button."""
        self.global_error.configure(text="\n".join(errors))

    def clear_errors(self) -> None:
        """Remove all error messages."""
        self.global_error.configure(text="")
        for err in self.error_labels.values():
            err.configure(text="")

    # ══════════════════════════════════════════════════════════
    # Button Handlers (delegate to callbacks)
    # ══════════════════════════════════════════════════════════

    def _handle_calculate(self) -> None:
        if self.on_calculate:
            self.on_calculate()

    def _handle_clear(self) -> None:
        self.clear_all()
        if self.on_clear:
            self.on_clear()

    def _handle_save(self) -> None:
        if self.on_save:
            self.on_save()

    def _handle_load(self) -> None:
        if self.on_load:
            self.on_load()

    def _handle_export_txt(self) -> None:
        if self.on_export_txt:
            self.on_export_txt()

    def _handle_export_pdf(self) -> None:
        if self.on_export_pdf:
            self.on_export_pdf()
