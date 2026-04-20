"""
app_window.py — Main application window and controller (MVC-style).

Wires the InputPanel and ResultsPanel together, handles profile I/O,
export, and orchestrates the calculation pipeline.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import sys

# Ensure project root is on sys.path so imports work regardless of cwd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from calculator import run_calculations
from utils import (
    validate_all_inputs,
    save_profile,
    load_all_profiles,
    export_txt,
    export_pdf,
)
from ui.input_panel import InputPanel
from ui.results_panel import ResultsPanel


# ── Colour tokens ─────────────────────────────────────────────
BG_DARK    = "#1a1a2e"
BG_HEADER  = "#0f0f23"
TEAL       = "#00d4aa"
AMBER      = "#f5a623"
TEXT       = "#e0e0e0"
TEXT_DIM   = "#8899aa"


class AppWindow(ctk.CTk):
    """
    Root application window.

    Layout:
        ┌──────────────── Header ────────────────────┐
        │  Logo  │  Title + Tagline                  │
        ├────────────┬───────────────────────────────┤
        │ Input      │  Results                      │
        │ Panel      │  Panel                        │
        │ (left)     │  (right)                      │
        └────────────┴───────────────────────────────┘
    """

    def __init__(self):
        super().__init__()

        # ── Window config ─────────────────────────────────────
        self.title("🏋️ Calorie & Macro Calculator")
        self.geometry("1080x720")
        self.minsize(900, 600)
        self.configure(fg_color=BG_DARK)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        # State
        self._last_results: dict | None = None
        self._last_inputs: dict | None = None

        # Build UI
        self._build_header()
        self._build_body()

    # ══════════════════════════════════════════════════════════
    # Header
    # ══════════════════════════════════════════════════════════

    def _build_header(self) -> None:
        """Top header bar with app name, icon, and tagline."""
        header = ctk.CTkFrame(self, fg_color=BG_HEADER, height=64, corner_radius=0)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        # Icon
        ctk.CTkLabel(
            header, text="🏋️",
            font=ctk.CTkFont(size=28),
        ).pack(side="left", padx=(20, 8), pady=10)

        # Title block
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", pady=8)

        ctk.CTkLabel(
            title_frame,
            text="Calorie & Macro Calculator",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=TEXT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame,
            text="Science-backed nutrition planning  •  Mifflin-St Jeor + Harris-Benedict",
            font=ctk.CTkFont(size=11),
            text_color=TEXT_DIM,
        ).pack(anchor="w")

        # Right side — About button
        about_btn = ctk.CTkButton(
            header, text="ℹ️ About", width=80,
            font=ctk.CTkFont(size=12),
            fg_color="#2a2a4a", hover_color="#3a3a5a",
            text_color=TEXT_DIM, corner_radius=8,
            command=self._show_about,
        )
        about_btn.pack(side="right", padx=20, pady=16)

    # ══════════════════════════════════════════════════════════
    # Body (two-panel layout)
    # ══════════════════════════════════════════════════════════

    def _build_body(self) -> None:
        """Create the two-panel layout: Input (left) + Results (right)."""
        body = ctk.CTkFrame(self, fg_color=BG_DARK, corner_radius=0)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=2, minsize=340)   # input panel
        body.columnconfigure(1, weight=3, minsize=500)   # results panel
        body.rowconfigure(0, weight=1)

        # ── Left: Input Panel ─────────────────────────────────
        self.input_panel = InputPanel(
            body,
            on_calculate=self._on_calculate,
            on_clear=self._on_clear,
            on_save=self._on_save,
            on_load=self._on_load,
            on_export_txt=self._on_export_txt,
            on_export_pdf=self._on_export_pdf,
        )
        self.input_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 1))

        # ── Subtle divider ────────────────────────────────────
        divider = ctk.CTkFrame(body, fg_color=TEAL, width=2, corner_radius=0)
        divider.grid(row=0, column=0, sticky="nse")

        # ── Right: Results Panel ──────────────────────────────
        self.results_panel = ResultsPanel(body)
        self.results_panel.grid(row=0, column=1, sticky="nsew")

    # ══════════════════════════════════════════════════════════
    # Callbacks
    # ══════════════════════════════════════════════════════════

    def _on_calculate(self) -> None:
        """Validate inputs, run calculation engine, render results."""
        self.input_panel.clear_errors()

        raw = self.input_panel.get_all_inputs()
        unit_system = self.input_panel.get_unit_system()

        ok, errors, parsed = validate_all_inputs(raw, unit_system)
        if not ok:
            self.input_panel.show_errors(errors)
            return

        # Run pure calculation engine
        results = run_calculations(
            weight_kg=parsed["weight_kg"],
            height_cm=parsed["height_cm"],
            age=parsed["age"],
            gender=parsed["gender"],
            activity_level=parsed["activity"],
            goal=parsed["goal"],
            diet=parsed["diet"],
        )

        # Cache for save/export
        self._last_results = results
        self._last_inputs = parsed

        # Render
        self.results_panel.display(results, parsed)

    def _on_clear(self) -> None:
        """Reset both panels."""
        self.results_panel.clear()
        self.results_panel._show_placeholder()
        self._last_results = None
        self._last_inputs = None

    def _on_save(self) -> None:
        """Save current inputs + results as a profile."""
        if not self._last_results or not self._last_inputs:
            messagebox.showinfo("Save Profile", "Calculate first, then save.")
            return

        profile = {
            "inputs": self._last_inputs,
            "results": self._last_results,
            "unit_system": self.input_panel.get_unit_system(),
            # Also store raw form values for reloading
            "form": self.input_panel.get_all_inputs(),
        }
        save_profile(profile)
        messagebox.showinfo("✅ Saved", f"Profile for {self._last_inputs.get('name', 'User')} saved successfully!")

    def _on_load(self) -> None:
        """Show saved profiles and load the selected one."""
        profiles = load_all_profiles()
        if not profiles:
            messagebox.showinfo("Load Profile", "No saved profiles found.")
            return

        # Build a selection dialog
        dialog = ctk.CTkToplevel(self)
        dialog.title("📂 Load Profile")
        dialog.geometry("400x400")
        dialog.configure(fg_color=BG_DARK)
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog, text="Select a profile to load:",
            font=ctk.CTkFont(size=14, weight="bold"), text_color=TEAL,
        ).pack(padx=16, pady=(16, 8))

        listbox_frame = ctk.CTkScrollableFrame(dialog, fg_color="#16213e", corner_radius=10)
        listbox_frame.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        for idx, p in enumerate(profiles):
            name = p.get("inputs", {}).get("name", "Unknown")
            date = p.get("saved_at", "N/A")
            goal = p.get("inputs", {}).get("goal", "")
            btn_text = f"{name}  •  {goal}  •  {date}"

            def _load(i=idx):
                self._load_profile(profiles[i])
                dialog.destroy()

            ctk.CTkButton(
                listbox_frame, text=btn_text,
                font=ctk.CTkFont(size=12), anchor="w",
                fg_color="#0f3460", hover_color=TEAL,
                text_color=TEXT, height=36, corner_radius=8,
                command=_load,
            ).pack(fill="x", padx=4, pady=3)

    def _load_profile(self, profile: dict) -> None:
        """Populate the form from a saved profile and re-calculate."""
        form_data = profile.get("form", {})
        unit_sys = profile.get("unit_system", "Metric")

        # Set unit system first
        self.input_panel.unit_toggle.set(unit_sys)
        self.input_panel._on_unit_toggle(unit_sys)

        # Fill form fields
        self.input_panel.set_all_inputs(form_data)

        # Re-run calculation
        self._on_calculate()

    def _on_export_txt(self) -> None:
        """Export results to a .txt file."""
        if not self._last_results:
            messagebox.showinfo("Export", "Calculate first, then export.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")],
            initialfile="calorie_report.txt",
        )
        if path:
            export_txt(self._last_results, self._last_inputs, path)
            messagebox.showinfo("✅ Exported", f"Report saved to:\n{path}")

    def _on_export_pdf(self) -> None:
        """Export results to a .pdf file."""
        if not self._last_results:
            messagebox.showinfo("Export", "Calculate first, then export.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("Text files", "*.txt")],
            initialfile="calorie_report.pdf",
        )
        if path:
            export_pdf(self._last_results, self._last_inputs, path)
            messagebox.showinfo("✅ Exported", f"Report saved to:\n{path}")

    def _show_about(self) -> None:
        """Display an About dialog."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("About")
        dialog.geometry("420x340")
        dialog.configure(fg_color=BG_DARK)
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog, text="🏋️", font=ctk.CTkFont(size=44),
        ).pack(pady=(20, 4))

        ctk.CTkLabel(
            dialog, text="Calorie & Macro Calculator",
            font=ctk.CTkFont(size=18, weight="bold"), text_color=TEAL,
        ).pack()

        ctk.CTkLabel(
            dialog, text="v1.0.0",
            font=ctk.CTkFont(size=12), text_color=TEXT_DIM,
        ).pack(pady=(2, 12))

        about_text = (
            "A science-backed nutrition planning tool that uses the\n"
            "Mifflin-St Jeor and Harris-Benedict equations to calculate\n"
            "your BMR, TDEE, and optimal macronutrient distribution.\n\n"
            "Built with Python, CustomTkinter, and Matplotlib.\n\n"
            "⚠️ This tool provides estimates only — not medical advice.\n"
            "Consult a healthcare professional for personalised plans."
        )
        ctk.CTkLabel(
            dialog, text=about_text,
            font=ctk.CTkFont(size=12), text_color=TEXT,
            justify="center", wraplength=380,
        ).pack(padx=20)

        ctk.CTkButton(
            dialog, text="Close", width=100,
            fg_color="#2a2a4a", hover_color="#3a3a5a",
            text_color=TEXT, corner_radius=8,
            command=dialog.destroy,
        ).pack(pady=(16, 16))
