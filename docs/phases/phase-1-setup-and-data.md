# Phase 1 — Environment Setup & Data Preparation

**Status:** Done  
**Depends on:** None  
**Next:** [Phase 2 — Graph & Features](phase-2-graph-and-features.md)

## Objective
Create a reproducible Python environment, scaffold the repository layout from [README.md](../../README.md), and prepare clean account and transaction CSVs ready for graph construction.

## Algorithms & Cleaning Techniques Used (`src/01_ingest.py`)
No ML algorithms are used in Phase 1 — cleaning uses deterministic, vectorized data-engineering steps:

| Technique | What It Does | Why |
|-----------|--------------|-----|
| **Chunked Streaming (`chunksize=500,000`)** | Reads `data/tx_log.csv` (`8.60M` rows) in 18 batches instead of loading everything at once | Keeps RAM usage low on a laptop |
| **Schema Validation & Compact Typing** | Verifies all 18 required columns exist and casts to `int8`, `int32`, `float64`, `category` | Catches bad inputs early and saves memory |
| **Rule-Based Filtering** | Drops missing keys (`dropna`), non-positive amounts (`amount <= 0`, `5,612` rows), and self-loops (`src == dst`) | Removes invalid rows that corrupt graph/features |
| **Entity / Role Partitioning** | Separates `INITALBALANCE` (`100K`), `source` (`-2`), and `sink` (`-1`) helper rows from real account-to-account transfers (`src >= 0` & `dst >= 0`) | Prevents fake super-hub nodes while keeping external money totals |
| **Vectorized NumPy Aggregation (`np.add.at`, `np.maximum.at`)** | Accumulates `initial_balance`, `ext_inflow`, `ext_outflow`, counts, max `days_in_bank`, and max `phone_changes` in flat arrays indexed by `account_id` | ~100× faster than Python loops (`33.8s` total) |
| **Exact Deduplication (`drop_duplicates`)** | Drops `15` duplicate A2A transfers matching `(step, type, src, dst, amount, is_sar, alert_id)` | Avoids double-counting volume and degree |
| **Label Roll-Up (`OR` over `isSAR`)** | Sets `risk_flag = 1` if an account appears in **any** `isSAR == 1` row (including cash-outs) | Produces the account-level target (`2,043` SAR accounts) |

*(Note: `step` is kept as integer `0`–`111`; there are no UTC timestamps in `AMLGentex/us_100K_difficult`.)*

## Inputs
- `data/tx_log.csv` — **`AMLGentex/us_100K_difficult`** (`699 MB` / `666.7 MiB`, `8,599,468` rows; auto-downloaded from Hugging Face by `src/01_ingest.py` if missing).
- *(Unused fallback)* `src/00_generate_data.py` is kept only as an optional synthetic generator stub.

## Files Created
- `requirements.txt`
- `data/`, `src/`, `models/`, `alerts/motifs/`, `outputs/` directories
- `src/__init__.py`
- `src/00_generate_data.py` *(unused fallback stub)*
- `src/01_ingest.py` *(implemented)*
- `outputs/show_outputs.py` *(Before vs. After table viewer)*

## Tasks
- [x] Create project directories: `data/`, `src/`, `models/`, `alerts/motifs/`.
- [x] Add `requirements.txt` (`pandas`, `numpy`, `networkx`, `torch`, `torch-geometric`, `scikit-learn`, `matplotlib`, `joblib`, `datasets`, `huggingface_hub`, `pyarrow`; optional `streamlit`, `graphviz`).
- [x] Create `.venv` virtual environment and install dependencies.
- [x] Download `AMLGentex/us_100K_difficult` (`data/tx_log.csv`, 699 MB, 8,599,468 rows) from Hugging Face.
- [x] Implement `src/01_ingest.py` using vectorized NumPy accumulators producing canonical columns:
  - Accounts: `account_id`, `country`, `bank`, `days_in_bank`, `phone_changes`, `initial_balance`, `ext_inflow`, `ext_outflow`, `ext_in_count`, `ext_out_count`, `ext_in_high_cnt`, `ext_out_high_cnt`, `risk_flag`, `alert_id`
  - Transactions: `tx_id`, `step`, `type`, `src`, `dst`, `amount`, `bank_orig`, `bank_dest`, `is_sar`, `alert_id`, `model_type`
- [x] Save cleaned outputs to `data/clean_accounts.csv` (100,000 rows, 2,043 SAR = 2.04%) and `data/clean_transactions.csv` (1,766,434 clean A2A rows, 2,959 SAR).

## Outputs
- Working `.venv` environment (Python 3.14; note `torch 2.16.0` removed `torch.jit.script`, handled in Phase 3)
- `data/clean_accounts.csv` (100,000 accounts, 10 banks `c0`–`c9`, 2.04% `risk_flag == 1`)
- `data/clean_transactions.csv` (1,766,434 clean A2A transfers; steps `0`–`111`; amounts `$0.96`–`$222.43`, median `$71.04`)
- Console summary (row counts, dropped rows, class balance, amount percentiles)

## How to Run (PowerShell, from project root)

```powershell
# Option 1: run directly with .venv
.venv\Scripts\python.exe src\01_ingest.py

# Option 2: activate once, then use normal python
.venv\Scripts\Activate.ps1
python src\01_ingest.py
```

View the **Before vs. After** tables afterwards:
```powershell
.venv\Scripts\python.exe outputs\show_outputs.py
```

## Verification / Exit Criteria
- [x] Core packages installed and importable (`pandas`, `numpy`, `networkx`, `torch`, `scikit-learn`, `matplotlib`, `joblib`, `datasets`, `pyarrow`).
- [x] `python src/01_ingest.py` completes cleanly in ~34s with zero errors.
- [x] Cleaned CSVs have zero nulls, positive amounts, no self-loops, and full account referential integrity.
- [x] Positive class (`risk_flag == 1`) verified: `2,043 / 100,000 (2.04%)`.

## Suggested Commit / Checkpoint
`phase-1: scaffold project structure, dependencies, and data ingestion`
