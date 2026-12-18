# Exercise_1 - Rental Real Estate Calculator

MAXD 5213 - Special Topics in Applied Data Science, Lab Exercise.

This is a one-page interactive Streamlit dashboard based on the supplied **MAXD_5213-STiADS-Lab_Exercise-Rental_Real_Estate_Calculator-v2.pdf**. It uses the six required inputs and calculates the seven required outputs using the lab's formulas. An extra monthly cash flow card, charts, scenario presets and CSV download make it more interactive.

## Files

```text
Exercise_1/
├── .streamlit/
│   └── config.toml      # Green Streamlit theme
├── tests/
│   └── test_calculator.py
├── calculator.py         # Calculations (independent of Streamlit)
├── streamlit_app.py      # App layout and interaction
├── requirements.txt      # Python packages
├── environment.yml       # Conda environment requested by the lab
└── README.md
```

## Run using VS Code and conda (matches the lab requirement)

1. Extract the ZIP and open the **Exercise_1** folder in Visual Studio Code using **File > Open Folder**.
2. Open **Terminal > New Terminal**. Check that `streamlit_app.py` and `environment.yml` are shown by `dir` (Windows) or `ls` (Mac/Linux).
3. Install Miniconda or Anaconda if `conda` is not already installed.
4. Run these commands **inside Exercise_1**:

```powershell
conda env create -f environment.yml
conda activate exercise_1
python -m streamlit run streamlit_app.py
```

Open http://localhost:8501 if the browser does not open automatically.

If your terminal does not recognize `conda activate`, open an **Anaconda Prompt**, change into the `Exercise_1` folder there and run the same commands.

### Alternative: Python virtual environment without conda

Use this if you want to launch the app now but do not have conda. The lab does specify a conda virtual environment, so use the conda instructions for your lab submission.

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

**Mac/Linux:**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run streamlit_app.py
```

Do not type the `Exercise_1` folder path twice. You must be **in the folder** that contains `streamlit_app.py`.

## Interactivity

- Enter house price, monthly rent, down payment, loan years, annual interest and monthly taxes.
- Press **Calculate rental returns** to update the result cards and charts.
- Use the sidebar to load the **lab mortgage example** or reset the values.
- Choose MYR or USD as a **display label**. The app does not convert between currencies.
- Download the results as a CSV file.
- Expand the formula section to inspect the calculation logic.

## Formula notes

The lab uses the term "Principle" for the loan amount. The correct financial term is **Principal**, which the app displays. The mortgage example in the handout gives $2,002.93, derived from rounded intermediate values. Calculating the full formula without intermediate rounding gives **$2,002.94**. The app uses full precision and rounds only when displaying.

The annual profit calculation includes only rent, bank mortgage payments and property taxes, as required by the worksheet. It excludes repairs, vacancy, insurance, service fees and other expenses. It is not a full investment forecast.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## GitHub / Streamlit Community Cloud

Upload the **contents of Exercise_1** to a repository. If `streamlit_app.py` is in the repository root, set Main file path to `streamlit_app.py`. If you upload the entire `Exercise_1` folder as a subfolder, set Main file path to `Exercise_1/streamlit_app.py`.
