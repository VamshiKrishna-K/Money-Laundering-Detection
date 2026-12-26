# Project Run Guide (PowerShell)

All copy-paste commands from the project root (`c:\Users\vamsh\OneDrive\Desktop\Minor`).

## 1. Setup & Install Requirements

Create `.venv` *(only needed once on a fresh clone)*:
```powershell
python -m venv .venv
```

Install all requirements *(single command)*:
```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

*(Optional)* Activate `.venv` so you can type `python` instead of `.venv\Scripts\python.exe`:
```powershell
.venv\Scripts\Activate.ps1
```

## 2. Run Phase 1 — Data Ingestion & Cleaning *(Done)*

Downloads `AMLGentex/us_100K_difficult` (`data/tx_log.csv`) if missing, cleans it, and generates `data/clean_accounts.csv` and `data/clean_transactions.csv`:
```powershell
.venv\Scripts\python.exe src\01_ingest.py
```

Show **Before vs. After** tables:
```powershell
.venv\Scripts\python.exe outputs\show_outputs.py
```

## 3. Upcoming Phases *(Not Implemented Yet)*

| Phase | Commands |
|-------|----------|
| **Phase 2 — Graph & Features** | `.venv\Scripts\python.exe src\02_graph.py`<br>`.venv\Scripts\python.exe src\03_features.py`<br>`.venv\Scripts\python.exe src\04_split.py` |
| **Phase 3 — Models & Scoring** | `.venv\Scripts\python.exe src\05_train.py`<br>`.venv\Scripts\python.exe src\06_rules.py`<br>`.venv\Scripts\python.exe src\07_hybrid.py` |
| **Phase 4 — Alerts & Motifs** | `.venv\Scripts\python.exe src\08_alerts.py`<br>`.venv\Scripts\python.exe src\09_motifs.py` |
| **Phase 5 — Evaluate & Full Run** | `.venv\Scripts\python.exe src\10_evaluate.py`<br>`.venv\Scripts\python.exe -m src.run_all` |
| **Phase 6 — Optional UI** | `.venv\Scripts\streamlit.exe run src\app.py` |
