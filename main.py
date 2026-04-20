"""
main.py — Entry point for the Calorie & Macro Calculator.

Usage:
    python main.py
"""

import sys
import os

# Ensure project root is on sys.path so all imports resolve cleanly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app_window import AppWindow


def main() -> None:
    """Launch the application."""
    app = AppWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
