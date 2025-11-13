# BMI Calculator & Tracker (Tkinter)

A desktop graphical BMI calculator with:
- User profiles (add/delete users)
- Weight/height input with unit options (kg/lb, cm/m/in)
- BMI calculation and category (WHO ranges)
- Persistent storage (SQLite)
- History viewing per user
- Statistics (mean, median, min, max)
- Trend plotting (matplotlib embedded)
- Export history to CSV

## Requirements

- Python 3.8+
- Packages: `matplotlib`

Install required package (recommended to use a virtualenv):


## Files

- `main.py` - The main Tkinter application. Run this to start the GUI.
- `bmi_data.db` - Created automatically in the project folder when you run the app.
- `README.md` - This file.

## Run in VS Code (beginner-friendly)

1. Open VS Code and open this folder (`bmi_gui`) as a workspace.
2. Make sure you have Python installed and selected as the interpreter in VS Code
   (bottom-right corner -> select interpreter).
3. (Optional) Create a virtual environment:
   - Windows: `python -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install dependencies: `pip install matplotlib`
5. Run the app:
   - From terminal: `python main.py`
   - Or press F5 in VS Code (create a simple launch configuration if prompted).

## Usage Notes & Validation

- Enter numeric values only. Weight must be >0 and reasonably small (e.g. under 1000).
- Height units: `cm`, `m`, `in`. If you enter cm, the app converts to meters.
- BMI is calculated as `weight_kg / (height_m * height_m)` and rounded to 2 decimals.
- All timestamps are saved in UTC ISO format.

## Extending the project

- Add password-protected user accounts.
- Add data export/import features.
- Use pandas for richer CSV handling and reporting.
- Switch GUI to PyQt for a different look & feel.

## Troubleshooting

- If the GUI doesn't display properly or the plot is empty, ensure `matplotlib` is installed.
- On some platforms, you may need to install additional GUI backend packages for matplotlib; however the provided configuration should work with the default backends.
