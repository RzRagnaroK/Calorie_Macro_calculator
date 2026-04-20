"""
utils.py — Unit conversions, input validators, and helper functions.

Keeps the UI code clean by centralising all validation and conversion logic here.
"""

import json
import os
from datetime import datetime


# ══════════════════════════════════════════════════════════════
# Unit Conversion Helpers
# ══════════════════════════════════════════════════════════════

def lbs_to_kg(lbs: float) -> float:
    """Convert pounds to kilograms."""
    return round(lbs * 0.453592, 2)


def kg_to_lbs(kg: float) -> float:
    """Convert kilograms to pounds."""
    return round(kg / 0.453592, 2)


def ft_in_to_cm(feet: float, inches: float) -> float:
    """Convert feet + inches to centimeters."""
    total_inches = feet * 12 + inches
    return round(total_inches * 2.54, 2)


def cm_to_ft_in(cm: float) -> tuple[int, float]:
    """Convert centimeters to (feet, inches)."""
    total_inches = cm / 2.54
    feet = int(total_inches // 12)
    inches = round(total_inches % 12, 1)
    return feet, inches


# ══════════════════════════════════════════════════════════════
# Input Validators
# ══════════════════════════════════════════════════════════════

def validate_positive_number(value: str, field_name: str, min_val: float = 0.1, max_val: float = 999) -> tuple[bool, str, float]:
    """
    Validate that *value* is a positive number within [min_val, max_val].

    Returns:
        (is_valid, error_message, parsed_float)
    """
    try:
        num = float(value)
    except (ValueError, TypeError):
        return False, f"{field_name} must be a number.", 0.0

    if num < min_val or num > max_val:
        return False, f"{field_name} must be between {min_val} and {max_val}.", 0.0

    return True, "", num


def validate_age(value: str) -> tuple[bool, str, int]:
    """Validate age is an integer between 10 and 100."""
    try:
        age = int(float(value))
    except (ValueError, TypeError):
        return False, "Age must be a whole number.", 0

    if age < 10 or age > 100:
        return False, "Age must be between 10 and 100.", 0

    return True, "", age


def validate_name(value: str) -> tuple[bool, str]:
    """Validate the name field is not empty."""
    name = value.strip()
    if not name:
        return False, "Name cannot be empty."
    return True, ""


def validate_all_inputs(data: dict, unit_system: str) -> tuple[bool, list[str], dict]:
    """
    Run all validators on the input dictionary.

    Args:
        data: dict with keys name, age, gender, weight, height (and optionally
              height_ft, height_in for imperial).
        unit_system: "Metric" or "Imperial".

    Returns:
        (all_valid, list_of_errors, parsed_values_dict)
    """
    errors: list[str] = []
    parsed: dict = {}

    # Name
    ok, err = validate_name(data.get("name", ""))
    if not ok:
        errors.append(err)
    else:
        parsed["name"] = data["name"].strip()

    # Age
    ok, err, age = validate_age(data.get("age", ""))
    if not ok:
        errors.append(err)
    else:
        parsed["age"] = age

    # Gender (already from dropdown, just sanity-check)
    gender = data.get("gender", "")
    if gender not in ("Male", "Female"):
        errors.append("Please select a gender.")
    else:
        parsed["gender"] = gender

    # Weight
    if unit_system == "Imperial":
        ok, err, weight = validate_positive_number(data.get("weight", ""), "Weight", 20, 1000)
        if not ok:
            errors.append(err)
        else:
            from utils import lbs_to_kg  # self-import for clarity
            parsed["weight_kg"] = lbs_to_kg(weight)
            parsed["weight_raw"] = weight
    else:
        ok, err, weight = validate_positive_number(data.get("weight", ""), "Weight", 10, 500)
        if not ok:
            errors.append(err)
        else:
            parsed["weight_kg"] = weight
            parsed["weight_raw"] = weight

    # Height
    if unit_system == "Imperial":
        ok_ft, err_ft, feet = validate_positive_number(data.get("height_ft", ""), "Height (ft)", 1, 8)
        ok_in, err_in, inches = validate_positive_number(data.get("height_in", ""), "Height (in)", 0, 11.9)
        if not ok_ft:
            errors.append(err_ft)
        if not ok_in:
            errors.append(err_in)
        if ok_ft and ok_in:
            from utils import ft_in_to_cm
            parsed["height_cm"] = ft_in_to_cm(feet, inches)
            parsed["height_ft"] = feet
            parsed["height_in"] = inches
    else:
        ok, err, height = validate_positive_number(data.get("height", ""), "Height", 50, 300)
        if not ok:
            errors.append(err)
        else:
            parsed["height_cm"] = height
            parsed["height_raw"] = height

    # Activity, Goal, Diet — from dropdowns, basic check
    for key, label in [("activity", "Activity Level"), ("goal", "Goal"), ("diet", "Diet Preference")]:
        val = data.get(key, "")
        if not val:
            errors.append(f"Please select {label}.")
        else:
            parsed[key] = val

    all_valid = len(errors) == 0
    return all_valid, errors, parsed


# ══════════════════════════════════════════════════════════════
# Profile Persistence (JSON)
# ══════════════════════════════════════════════════════════════

PROFILES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
PROFILES_FILE = os.path.join(PROFILES_DIR, "profiles.json")


def _ensure_data_dir() -> None:
    """Create the data/ directory if it doesn't exist."""
    os.makedirs(PROFILES_DIR, exist_ok=True)


def load_all_profiles() -> list[dict]:
    """Load every saved profile from profiles.json."""
    _ensure_data_dir()
    if not os.path.exists(PROFILES_FILE):
        return []
    try:
        with open(PROFILES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def save_profile(profile: dict) -> None:
    """Append a profile (inputs + results + timestamp) to profiles.json."""
    _ensure_data_dir()
    profiles = load_all_profiles()
    profile["saved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    profiles.append(profile)
    with open(PROFILES_FILE, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=2)


def delete_profile(index: int) -> bool:
    """Delete a profile by its list index. Returns True on success."""
    profiles = load_all_profiles()
    if 0 <= index < len(profiles):
        profiles.pop(index)
        with open(PROFILES_FILE, "w", encoding="utf-8") as f:
            json.dump(profiles, f, indent=2)
        return True
    return False


# ══════════════════════════════════════════════════════════════
# Report Export
# ══════════════════════════════════════════════════════════════

def export_txt(results: dict, inputs: dict, filepath: str) -> None:
    """
    Write a plain-text summary report.

    Args:
        results:  output from calculator.run_calculations()
        inputs:   parsed user inputs dict
        filepath: destination .txt path
    """
    lines = [
        "═" * 52,
        "     🏋️  CALORIE & MACRO CALCULATOR — REPORT",
        "═" * 52,
        f"  Date:    {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"  Name:    {inputs.get('name', 'N/A')}",
        f"  Age:     {inputs.get('age', 'N/A')}",
        f"  Gender:  {inputs.get('gender', 'N/A')}",
        f"  Weight:  {inputs.get('weight_kg', 'N/A')} kg",
        f"  Height:  {inputs.get('height_cm', 'N/A')} cm",
        f"  Activity: {inputs.get('activity', 'N/A')}",
        f"  Goal:    {inputs.get('goal', 'N/A')}",
        f"  Diet:    {inputs.get('diet', 'N/A')}",
        "",
        "── Core Metrics ──────────────────────────────────",
        f"  BMR (Mifflin-St Jeor):  {results['bmr_mifflin']} kcal",
        f"  BMR (Harris-Benedict):  {results['bmr_harris']} kcal",
        f"  TDEE:                   {results['tdee']} kcal",
        f"  Target Calories:        {results['target_calories']} kcal",
        f"  BMI:                    {results['bmi']}  ({results['bmi_category']})",
        f"  Water Intake:           {results['water_ml']} ml/day",
        "",
        "── Macronutrient Breakdown ───────────────────────",
        f"  Protein:  {results['macros']['protein_g']}g  ({results['macros']['protein_kcal']} kcal  |  {results['macros']['protein_pct']*100:.0f}%)",
        f"  Carbs:    {results['macros']['carbs_g']}g  ({results['macros']['carbs_kcal']} kcal  |  {results['macros']['carbs_pct']*100:.0f}%)",
        f"  Fat:      {results['macros']['fat_g']}g  ({results['macros']['fat_kcal']} kcal  |  {results['macros']['fat_pct']*100:.0f}%)",
        "",
        "── Weekly Projection ─────────────────────────────",
    ]
    for p in results["projection"]:
        lines.append(f"  Week {p['week']}:  {p['weight_kg']} kg")
    lines += [
        "",
        "── Health Tips ────────────────────────────────────",
    ]
    for tip in results["tips"]:
        lines.append(f"  {tip}")
    lines += ["", "═" * 52, "  Generated by Calorie & Macro Calculator", "═" * 52]

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def export_pdf(results: dict, inputs: dict, filepath: str) -> None:
    """
    Generate a styled PDF report using fpdf2.

    Falls back to TXT export if fpdf2 is not installed.
    """
    try:
        from fpdf import FPDF
    except ImportError:
        # Fallback: save as .txt with the same base name
        export_txt(results, inputs, filepath.replace(".pdf", ".txt"))
        return

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 12, "Calorie & Macro Calculator Report", ln=True, align="C")
    pdf.ln(4)

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True, align="C")
    pdf.ln(8)

    # User Info
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "User Information", ln=True)
    pdf.set_font("Helvetica", "", 11)
    info_lines = [
        f"Name: {inputs.get('name', 'N/A')}",
        f"Age: {inputs.get('age', 'N/A')}   |   Gender: {inputs.get('gender', 'N/A')}",
        f"Weight: {inputs.get('weight_kg', 'N/A')} kg   |   Height: {inputs.get('height_cm', 'N/A')} cm",
        f"Activity: {inputs.get('activity', 'N/A')}",
        f"Goal: {inputs.get('goal', 'N/A')}   |   Diet: {inputs.get('diet', 'N/A')}",
    ]
    for line in info_lines:
        pdf.cell(0, 7, line, ln=True)
    pdf.ln(6)

    # Core Metrics
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Core Metrics", ln=True)
    pdf.set_font("Helvetica", "", 11)
    metrics = [
        f"BMR (Mifflin-St Jeor): {results['bmr_mifflin']} kcal",
        f"BMR (Harris-Benedict): {results['bmr_harris']} kcal",
        f"TDEE: {results['tdee']} kcal",
        f"Target Calories: {results['target_calories']} kcal",
        f"BMI: {results['bmi']} ({results['bmi_category']})",
        f"Water Intake: {results['water_ml']} ml/day",
        f"Protein/kg: {results['protein_per_kg']} g/kg",
    ]
    for line in metrics:
        pdf.cell(0, 7, line, ln=True)
    pdf.ln(6)

    # Macros Table
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Macronutrient Breakdown", ln=True)
    pdf.set_font("Helvetica", "B", 10)
    col_w = [40, 35, 40, 30]
    headers = ["Macro", "Grams/day", "Kcal", "% Total"]
    for i, h in enumerate(headers):
        pdf.cell(col_w[i], 7, h, border=1, align="C")
    pdf.ln()
    pdf.set_font("Helvetica", "", 10)
    m = results["macros"]
    rows = [
        ("Protein", m["protein_g"], m["protein_kcal"], f"{m['protein_pct']*100:.0f}%"),
        ("Carbs",   m["carbs_g"],   m["carbs_kcal"],   f"{m['carbs_pct']*100:.0f}%"),
        ("Fat",     m["fat_g"],     m["fat_kcal"],     f"{m['fat_pct']*100:.0f}%"),
    ]
    for row in rows:
        for i, val in enumerate(row):
            pdf.cell(col_w[i], 7, str(val), border=1, align="C")
        pdf.ln()
    pdf.ln(6)

    # Weekly Projection
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "4-Week Weight Projection", ln=True)
    pdf.set_font("Helvetica", "", 11)
    for p in results["projection"]:
        pdf.cell(0, 7, f"Week {p['week']}:  {p['weight_kg']} kg", ln=True)
    pdf.ln(4)

    # Tips
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Health Tips", ln=True)
    pdf.set_font("Helvetica", "", 11)
    for tip in results["tips"]:
        # Remove emoji for PDF font compatibility
        clean = tip.encode("latin-1", errors="replace").decode("latin-1")
        pdf.cell(0, 7, clean, ln=True)

    pdf.output(filepath)
