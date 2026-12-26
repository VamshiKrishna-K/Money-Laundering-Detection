# Command Reference Guide (PowerShell)

Copy-paste commands to run from the project root (`c:\Users\vamsh\OneDrive\Desktop\Minor`).

## 1. Environment Setup

Create `.venv` *(fresh clone only)*:
```powershell
python -m venv .venv
```

Install all dependencies *(single command)*:
```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

*(Optional)* Activate `.venv` so you can type `python` instead of `.venv\Scripts\python.exe`:
```powershell
.venv\Scripts\Activate.ps1
```

## 2. Dataset Placement

Place the raw dataset inside the **`data/`** folder:
```text
data/tx_log.csv   # AMLGentex/us_100K_difficult (699 MB)
```
- **Automatic (recommended):** Skip manual downloading — `src\01_ingest.py` automatically downloads `tx_log.csv` from Hugging Face into `data/` if missing.
- **Manual:** Download `tx_log.csv` from [`AMLGentex/us_100K_difficult`](https://huggingface.co/datasets/AMLGentex/us_100K_difficult) and place it directly in `data/`.
- `data/` is git-ignored so large CSVs are never pushed to GitHub.

## 3. Phase 1 — Data Ingestion & Cleaning *(Complete)*

Auto-downloads `AMLGentex/us_100K_difficult` (`data/tx_log.csv`) if missing, cleans it, and writes `data/clean_accounts.csv` and `data/clean_transactions.csv`:
```powershell
.venv\Scripts\python.exe src\01_ingest.py
```

Preview Before vs. After CSV tables:
```powershell
.venv\Scripts\python.exe outputs\show_outputs.py
```

## 4. Upcoming Phases *(Pending Implementation)*

| Phase | Commands |
|-------|----------|
| **Phase 2 — Graph & Features** | `.venv\Scripts\python.exe src\02_graph.py`<br>`.venv\Scripts\python.exe src\03_features.py`<br>`.venv\Scripts\python.exe src\04_split.py` |
| **Phase 3 — Models & Scoring** | `.venv\Scripts\python.exe src\05_train.py`<br>`.venv\Scripts\python.exe src\06_rules.py`<br>`.venv\Scripts\python.exe src\07_hybrid.py` |
| **Phase 4 — Alerts & Explainability** | `.venv\Scripts\python.exe src\08_alerts.py`<br>`.venv\Scripts\python.exe src\09_motifs.py` |
| **Phase 5 — Evaluation & Runner** | `.venv\Scripts\python.exe src\10_evaluate.py`<br>`.venv\Scripts\python.exe -m src.run_all` |
| **Phase 6 — Optional Streamlit UI** | `.venv\Scripts\streamlit.exe run src\app.py` |

## 5. Push Updates to GitHub

```powershell
git add .
git commit -m "<phase summary>"
git push
```
*(Datasets in `data/`, `.venv/`, and model binaries in `models/` are automatically ignored via `.gitignore`.)*
