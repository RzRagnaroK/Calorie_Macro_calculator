# 🏋️ Calorie & Macro Calculator

## 📌 Overview

The **Calorie & Macro Calculator** is a Python desktop application that helps users estimate their daily calorie requirements and macronutrient distribution based on personal fitness goals.

It uses scientifically accepted formulas — the **Mifflin-St Jeor** and **Harris-Benedict** equations — to calculate Basal Metabolic Rate (BMR) and Total Daily Energy Expenditure (TDEE).

Built with **CustomTkinter** for a polished, modern dark-themed UI, **Matplotlib** for embedded charts, and **fpdf2** for PDF report export.

---

## 🚀 Quick Start

### 1. Clone / download the project
```bash
git clone https://github.com/your-username/calorie-macro-calculator.git
cd calorie-macro-calculator
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv env
# Windows:
env\Scripts\activate
# macOS/Linux:
source env/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the application
```bash
python main.py
```

---

## 🎯 Features

* **Dual BMR formulas** — Mifflin-St Jeor (primary) + Harris-Benedict (reference)
* **TDEE calculation** with 5 activity levels (Sedentary → Super Active)
* **Goal-based calorie adjustment** — Fat Loss / Maintain / Muscle Gain
* **5 diet preferences** — Balanced, High Protein, Keto, Low Carb, High Carb
* **Macro breakdown** — Protein, Carbs, Fat in grams, kcal, and percentages
* **BMI calculation** with category label
* **Water intake recommendation**
* **4-week weight projection**
* **Dynamic health tips** based on your selected goal
* **Donut chart** — visual macro ratio (embedded matplotlib)
* **Bar chart** — BMR vs TDEE vs Target comparison
* **Metric ↔ Imperial toggle** with live unit conversion
* **Save / Load profiles** — persist to local JSON
* **Export reports** — TXT and PDF formats
* **Input validation** with inline error messages
* **Premium dark-themed UI** — CustomTkinter with teal/amber accents

---

## 📖 User Guide

### Getting Started
1.  **Launch the App**: Run `python main.py`.
2.  **Enter Your Stats**: Fill in your name, age, weight, and height.
3.  **Select Your Settings**:
    - **Unit System**: Choose between **Metric** (kg/cm) and **Imperial** (lbs/ft/in).
    - **Activity Level**: This significantly affects your calorie burn.
    - **Goal**: Fat loss, maintain, or build muscle.
    - **Diet Preference**: Choose a macro ratio that fits your lifestyle.
4.  **Calculate**: Click **"Calculate My Macros"**.

### Understanding Your Results
- **Daily Calorie Target**: The energy required to reach your goal (e.g., Fat Loss = TDEE - 500).
- **Macronutrient Breakdown**: Distribution of Protein, Carbs, and Fats.
- **Body Mass Index (BMI)**: Height/weight metric (note: doesn't account for muscle mass).
- **4-Week Projection**: Estimated weight in one month if you stick to the target.

### Saving & Exporting
- **Save Profile**: Persist your results to the "Profiles" tab.
- **Export PDF/TXT**: Generate high-quality reports for sharing or printing.

### Pro Tips
- **Hydration**: Follow the Water Intake recommendation for better metabolism.
- **Consistency**: Re-calculate every 5–10 lbs of weight change.

---

## 🛠️ Technical Documentation

### Architecture Overview
The application follows a **Decoupled Architecture**, separating logic from UI:
- **Core Engine (`calculator.py`)**: Pure mathematical functions for BMR, TDEE, and macros.
- **Utilities (`utils.py`)**: Validation, unit conversion, JSON persistence, and report export.
- **UI Layer (`ui/`)**: Built with `CustomTkinter`. Components include `app_window.py`, `input_panel.py`, `results_panel.py`, and `charts.py`.

### Formulas Used
#### 1. BMR — Mifflin-St Jeor Equation (Primary)
- **Male**: `10 × weight(kg) + 6.25 × height(cm) − 5 × age + 5`
- **Female**: `10 × weight(kg) + 6.25 × height(cm) − 5 × age − 161`

#### 2. TDEE = BMR × Activity Multiplier
Ranges from **1.2** (Sedentary) to **1.9** (Super Active).

#### 3. Macro Distribution
| Diet | Protein | Carbs | Fat |
| :--- | :--- | :--- | :--- |
| Balanced | 30% | 40% | 30% |
| High Protein | 40% | 35% | 25% |
| Keto | 25% | 5% | 70% |
| Low Carb | 35% | 25% | 40% |
| High Carb | 25% | 55% | 20% |

### Project Structure
```
calorie-macro-calculator/
├── main.py               # Entry point
├── calculator.py         # Calculation logic
├── utils.py              # Helpers & Export
├── ui/                   # UI components
├── data/                 # Local storage (profiles.json)
├── requirements.txt      # dependencies (customtkinter, matplotlib, fpdf2)
└── README.md             # This documentation
```

### Extending the App
- **New Diet**: Add a ratio to `DIET_RATIOS` in `calculator.py` and update the dropdown in `ui/input_panel.py`.
- **New Export**: Create a function in `utils.py` and link it to a button in `ui/results_panel.py`.

### Testing
Core logic in `calculator.py` consists of pure functions, easily testable with `pytest`.
```python
def test_bmr():
    val = bmr_mifflin(70, 175, 25, "Male")
    assert round(val) == 1674
```

---

## 🤝 Contributing

We welcome contributions!
1. **Report Bugs**: Use GitHub Issues.
2. **Pull Requests**: Fork, create a feature branch, and submit a PR.
3. **Style Guide**: Follow **PEP 8** and use **Google-style docstrings**.

---

## 📜 Changelog

### [1.0.0] - 2026-04-20
- Initial release with BMR/TDEE calculation, macro breakdown, and data visualization.
- Added PDF/TXT export and local profile persistence.

---

## ⚠️ Limitations & Disclaimer

- Provides **estimated values** — not medical advice.
- Does not account for individual metabolic differences.
- Always consult with a healthcare professional before starting a new diet or exercise program.

---

## 📄 License & Author

- **License**: MIT License.
- **Author**: Developed with ❤️ using Python, CustomTkinter, and Matplotlib.
