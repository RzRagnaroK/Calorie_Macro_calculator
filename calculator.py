"""
calculator.py — Pure calculation engine for the Calorie & Macro Calculator.

All functions are pure (no side effects, no UI dependencies) and fully unit-testable.
Implements:
    - BMR via Mifflin-St Jeor and Harris-Benedict equations
    - TDEE from BMR × activity multiplier
    - Goal-based calorie adjustment
    - Macronutrient distribution by diet preference
    - BMI, water intake, weekly weight projection
"""

# ──────────────────────────────────────────────────────────────
# Activity-level multipliers (TDEE = BMR × multiplier)
# ──────────────────────────────────────────────────────────────
ACTIVITY_MULTIPLIERS: dict[str, float] = {
    "Sedentary":        1.2,
    "Lightly Active":   1.375,
    "Moderately Active": 1.55,
    "Very Active":      1.725,
    "Super Active":     1.9,
}

# ──────────────────────────────────────────────────────────────
# Goal adjustments (kcal added to TDEE)
# ──────────────────────────────────────────────────────────────
GOAL_ADJUSTMENTS: dict[str, int] = {
    "Fat Loss (Cut)":    -500,
    "Maintain":           0,
    "Muscle Gain (Bulk)": 300,
}

# ──────────────────────────────────────────────────────────────
# Macro ratios by diet preference  (protein%, carbs%, fat%)
# ──────────────────────────────────────────────────────────────
DIET_RATIOS: dict[str, tuple[float, float, float]] = {
    "Balanced":     (0.30, 0.40, 0.30),
    "High Protein": (0.40, 0.35, 0.25),
    "Keto":         (0.25, 0.05, 0.70),
    "Low Carb":     (0.35, 0.25, 0.40),
    "High Carb":    (0.25, 0.55, 0.20),
}

# ──────────────────────────────────────────────────────────────
# BMI category thresholds
# ──────────────────────────────────────────────────────────────
BMI_CATEGORIES: list[tuple[float, str]] = [
    (18.5, "Underweight"),
    (25.0, "Normal"),
    (30.0, "Overweight"),
    (float("inf"), "Obese"),
]


# ══════════════════════════════════════════════════════════════
# 1. BMR Calculations
# ══════════════════════════════════════════════════════════════

def bmr_mifflin(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
    """
    Mifflin-St Jeor BMR (primary).

    Male:   10 × weight(kg) + 6.25 × height(cm) − 5 × age + 5
    Female: 10 × weight(kg) + 6.25 × height(cm) − 5 × age − 161

    Args:
        weight_kg: Body weight in kilograms.
        height_cm: Height in centimeters.
        age:       Age in years.
        gender:    "Male" or "Female".

    Returns:
        BMR in kcal/day (float).
    """
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return base + 5 if gender == "Male" else base - 161


def bmr_harris_benedict(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
    """
    Revised Harris-Benedict BMR (secondary reference).

    Male:   88.362 + 13.397 × weight + 4.799 × height − 5.677 × age
    Female: 447.593 + 9.247 × weight + 3.098 × height − 4.330 × age

    Args:
        weight_kg: Body weight in kilograms.
        height_cm: Height in centimeters.
        age:       Age in years.
        gender:    "Male" or "Female".

    Returns:
        BMR in kcal/day (float).
    """
    if gender == "Male":
        return 88.362 + 13.397 * weight_kg + 4.799 * height_cm - 5.677 * age
    return 447.593 + 9.247 * weight_kg + 3.098 * height_cm - 4.330 * age


# ══════════════════════════════════════════════════════════════
# 2. TDEE
# ══════════════════════════════════════════════════════════════

def calculate_tdee(bmr: float, activity_level: str) -> float:
    """
    Total Daily Energy Expenditure = BMR × activity multiplier.

    Args:
        bmr:            Basal Metabolic Rate in kcal/day.
        activity_level: Key from ACTIVITY_MULTIPLIERS.

    Returns:
        TDEE in kcal/day.
    """
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)
    return bmr * multiplier


# ══════════════════════════════════════════════════════════════
# 3. Goal-Based Calorie Adjustment
# ══════════════════════════════════════════════════════════════

def adjust_calories(tdee: float, goal: str) -> float:
    """
    Apply a caloric surplus or deficit based on the user's goal.

    Args:
        tdee: Total Daily Energy Expenditure.
        goal: Key from GOAL_ADJUSTMENTS.

    Returns:
        Target daily calories (always ≥ 1200 for safety).
    """
    adjustment = GOAL_ADJUSTMENTS.get(goal, 0)
    return max(1200.0, tdee + adjustment)


# ══════════════════════════════════════════════════════════════
# 4. Macro Distribution
# ══════════════════════════════════════════════════════════════

def calculate_macros(target_calories: float, diet: str) -> dict:
    """
    Compute grams of protein, carbs, and fat from a diet-preference ratio.

    Conversion: Protein & Carbs = kcal / 4;  Fat = kcal / 9.

    Args:
        target_calories: Daily calorie target.
        diet:            Key from DIET_RATIOS.

    Returns:
        {
          "protein_pct", "carbs_pct", "fat_pct",       # percentages (0-1)
          "protein_kcal", "carbs_kcal", "fat_kcal",     # calorie contribution
          "protein_g", "carbs_g", "fat_g",              # grams per day
        }
    """
    prot_pct, carb_pct, fat_pct = DIET_RATIOS.get(diet, (0.30, 0.40, 0.30))

    prot_kcal = target_calories * prot_pct
    carb_kcal = target_calories * carb_pct
    fat_kcal  = target_calories * fat_pct

    return {
        "protein_pct":  prot_pct,
        "carbs_pct":    carb_pct,
        "fat_pct":      fat_pct,
        "protein_kcal": round(prot_kcal, 1),
        "carbs_kcal":   round(carb_kcal, 1),
        "fat_kcal":     round(fat_kcal, 1),
        "protein_g":    round(prot_kcal / 4, 1),
        "carbs_g":      round(carb_kcal / 4, 1),
        "fat_g":        round(fat_kcal / 9, 1),
    }


# ══════════════════════════════════════════════════════════════
# 5. Derived Metrics
# ══════════════════════════════════════════════════════════════

def calculate_bmi(weight_kg: float, height_cm: float) -> tuple[float, str]:
    """
    Body Mass Index = weight(kg) / height(m)².

    Returns:
        (bmi_value, category_label)
    """
    if height_cm <= 0:
        return 0.0, "N/A"
    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    category = "N/A"
    for threshold, label in BMI_CATEGORIES:
        if bmi < threshold:
            category = label
            break
    return round(bmi, 1), category


def water_intake_ml(weight_kg: float) -> float:
    """Recommended daily water intake: weight(kg) × 35 ml."""
    return round(weight_kg * 35, 0)


def protein_per_kg(protein_g: float, weight_kg: float) -> float:
    """Protein-to-bodyweight ratio (g/kg)."""
    if weight_kg <= 0:
        return 0.0
    return round(protein_g / weight_kg, 2)


def weekly_weight_change_kg(calorie_diff: float) -> float:
    """
    Estimated weekly weight change.

    ~7700 kcal ≈ 1 kg of body weight.

    Args:
        calorie_diff: daily surplus (+) or deficit (−) in kcal.

    Returns:
        kg gained/lost per week (positive = gain, negative = loss).
    """
    return round((calorie_diff * 7) / 7700, 2)


def weekly_projection(current_weight_kg: float, weekly_change_kg: float, weeks: int = 4) -> list[dict]:
    """
    Project weight over *weeks* weeks.

    Returns:
        List of {"week": int, "weight_kg": float} dicts.
    """
    projection = []
    for w in range(weeks + 1):
        projected = round(current_weight_kg + weekly_change_kg * w, 1)
        projection.append({"week": w, "weight_kg": projected})
    return projection


# ══════════════════════════════════════════════════════════════
# 6. Health Tips
# ══════════════════════════════════════════════════════════════

def get_health_tips(goal: str) -> list[str]:
    """
    Return 3 dynamic tips based on the user's goal.

    Args:
        goal: Key from GOAL_ADJUSTMENTS.

    Returns:
        List of 3 tip strings.
    """
    tips_db = {
        "Fat Loss (Cut)": [
            "💪 Prioritize protein to preserve muscle during a deficit.",
            "🥗 Fill half your plate with vegetables to stay full on fewer calories.",
            "🚶 Add 30 min of daily walking — it accelerates fat loss without muscle loss.",
        ],
        "Maintain": [
            "⚖️ Track your weight weekly to catch trends early.",
            "🍎 Focus on nutrient-dense whole foods for sustained energy.",
            "😴 Aim for 7–9 hours of quality sleep to support recovery.",
        ],
        "Muscle Gain (Bulk)": [
            "🏋️ Train with progressive overload to make the most of your surplus.",
            "🍗 Spread protein intake across 4–5 meals for optimal muscle synthesis.",
            "💧 Stay well-hydrated — muscle tissue is ~75 % water.",
        ],
    }
    return tips_db.get(goal, tips_db["Maintain"])


# ══════════════════════════════════════════════════════════════
# 7. Full Calculation Pipeline
# ══════════════════════════════════════════════════════════════

def run_calculations(
    weight_kg: float,
    height_cm: float,
    age: int,
    gender: str,
    activity_level: str,
    goal: str,
    diet: str,
) -> dict:
    """
    Execute the entire calculation pipeline and return a results dictionary.

    This is the single entry-point for the UI to call with validated inputs.

    Returns:
        A comprehensive dict with all computed values.
    """
    bmr_msj = bmr_mifflin(weight_kg, height_cm, age, gender)
    bmr_hb  = bmr_harris_benedict(weight_kg, height_cm, age, gender)
    tdee    = calculate_tdee(bmr_msj, activity_level)
    target  = adjust_calories(tdee, goal)
    macros  = calculate_macros(target, diet)

    bmi_val, bmi_cat = calculate_bmi(weight_kg, height_cm)
    water   = water_intake_ml(weight_kg)
    ppkg    = protein_per_kg(macros["protein_g"], weight_kg)

    calorie_diff = target - tdee  # surplus or deficit
    wk_change    = weekly_weight_change_kg(calorie_diff)
    projection   = weekly_projection(weight_kg, wk_change, weeks=4)
    tips         = get_health_tips(goal)

    return {
        "bmr_mifflin":      round(bmr_msj, 1),
        "bmr_harris":       round(bmr_hb, 1),
        "tdee":             round(tdee, 1),
        "target_calories":  round(target, 1),
        "macros":           macros,
        "bmi":              bmi_val,
        "bmi_category":     bmi_cat,
        "water_ml":         water,
        "protein_per_kg":   ppkg,
        "weekly_change_kg": wk_change,
        "projection":       projection,
        "tips":             tips,
    }
