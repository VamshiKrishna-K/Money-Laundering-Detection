# Explainable Graph‑Based Money‑Laundering Detection & Alert Prioritisation

## Project Overview
This minor project builds a **graph‑based, explainable AML detection pipeline** that:
1. Ingests synthetic transaction data (AMLGentex / SynthAML).
2. Constructs a directed transaction graph (accounts ↔ accounts).
3. Engineers node‑level features (degree, volume, temporal gaps, motif counts).
4. Trains a **Graph Neural Network** (GCN / GAT / TGAT) to output a per‑node risk score.
5. Combines the GNN score with **hand‑crafted AML rules** via logistic‑regression hybrid scoring.
6. Generates **ranked alerts** (top‑scoring accounts) and exports them to `alerts.csv`.
7. Provides **explainable sub‑graph motifs** (2‑hop ego‑graphs rendered as SVG) and natural‑language captions for each alert.
8. Evaluates model performance (precision, recall, ROC‑AUC, PR‑AUC) on a held‑out test split.
9. (Optional) Wraps the pipeline in a Streamlit interactive UI for analysts to explore “what‑if” scenarios.

The result is a **complete, reproducible prototype** that produces ranked, human‑readable alerts together with visual explanations, ready for analyst review or integration into a larger compliance platform.

## Directory Structure
```
aml‑graph‑proj/
│
├─ docs/                     # Planning & phase documentation
│   ├─ GUIDE.md              # Single command cheat-sheet (PowerShell)
│   ├─ ROADMAP.md            # Plain-English master plan & algorithm guide
│   └─ phases/               # Phase-by-phase implementation guides
│       ├─ phase-1-setup-and-data.md
│       ├─ phase-2-graph-and-features.md
│       ├─ phase-3-models-and-scoring.md
│       ├─ phase-4-alerts-and-explainability.md
│       ├─ phase-5-evaluation-and-runner.md
│       └─ phase-6-ui-and-extensions.md
│
├─ data/                     # Raw, cleaned & intermediate artifacts
│   ├─ synthaml_transactions.csv
│   └─ synthaml_accounts.csv
│
├─ src/                      # Python source modules (matched to docs/phases/)
│   ├─ __init__.py           # Package marker for `python -m src.run_all`
│   ├─ 00_generate_data.py   # [Phase 1, optional] Synthetic AML generator
│   ├─ 01_ingest.py          # [Phase 1] Load & clean data
│   ├─ 02_graph.py           # [Phase 2] Build NetworkX DiGraph
│   ├─ 03_features.py        # [Phase 2] Feature engineering → raw X matrix
│   ├─ 04_split.py           # [Phase 2] Stratified masks + train-only scaler
│   ├─ 05_train.py           # [Phase 3] GNN training (GCN / optional GAT)
│   ├─ 06_rules.py           # [Phase 3] Hand‑crafted AML rule engine (R1–R5)
│   ├─ 07_hybrid.py          # [Phase 3] Logistic‑regression hybrid scorer
│   ├─ 08_alerts.py          # [Phase 4] Threshold, export alerts.csv
│   ├─ 09_motifs.py          # [Phase 4] 2‑hop ego‑graph → SVG + caption
│   ├─ 10_evaluate.py        # [Phase 5] Metrics on test mask
│   ├─ run_all.py            # [Phase 5] Single‑command pipeline runner
│   └─ app.py                # [Phase 6, optional] Streamlit analyst UI
│
├─ models/                   # Trained weights, scaler & logistic model
│   ├─ scaler.pkl
│   ├─ best_gcn.pt
│   └─ logreg.pkl
│
├─ alerts/                   # Output artifacts
│   ├─ alerts.csv
│   ├─ metrics.csv
│   ├─ metrics.json
│   ├─ roc_pr_curves.svg
│   └─ motifs/               # SVG files + captions + index.json
│
├─ outputs/                  # Live Before vs. After output viewer (Python only)
│   └─ show_outputs.py       # Run: .venv\Scripts\python.exe outputs/show_outputs.py
│
├─ README.md                 # This file
└─ requirements.txt          # Python dependencies
```

## Getting Started

1. **Create a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   `requirements.txt` should include at minimum:
   ```
   pandas
   networkx
   torch
   torch-geometric
   scikit-learn
   graphviz           # for SVG rendering (optional)
   streamlit          # optional UI
   ```

3. **Dataset (`AMLGentex/us_100K_difficult`)**:
   `src/01_ingest.py` automatically downloads `data/tx_log.csv` from Hugging Face if missing (or place it manually in `data/`).

4. **Run Phase 1 & preview outputs** (Windows PowerShell):
   ```powershell
   .venv\Scripts\python.exe src\01_ingest.py
   .venv\Scripts\python.exe outputs\show_outputs.py   # Before vs. After tables
   ```

5. **Run the full pipeline** (sequential script execution, or use `python -m src.run_all` once Phase 5 is done):
   ```bash
   python src/01_ingest.py
   python src/02_graph.py
   python src/03_features.py
   python src/04_split.py
   python src/05_train.py       # trains GNN, saves best_gcn.pt
   python src/06_rules.py       # produces rule_flags.json
   python src/07_hybrid.py      # trains logreg.pkl, produces final_score.npy
   python src/08_alerts.py      # generates alerts.csv (top‑10% risk)
   python src/09_motifs.py      # creates SVG motifs + captions
   python src/10_evaluate.py    # prints test‑set metrics
   ```

   Or invoke the whole flow with a single command (example):
   ```bash
   python -m src.run_all
   ```

6. **Launch the optional Streamlit UI** (if you added the UI module):
   ```bash
   streamlit run src/app.py
   ```
   The UI lets you slide the risk threshold, view SVG motifs for each alert, and download `alerts.csv`.

## Methodology (High‑Level)
1. **Data Ingestion** – normalise columns, drop invalid rows, convert timestamps.
2. **Graph Construction** – directed edges = transactions, node attributes = country / risk_flag.
3. **Feature Engineering** – degree, total inflow/outflow volume, avg‑transaction size, temporal gaps, optional motif counts; stored as numpy array `X`.
4. **Train/Val/Test Split** – stratified by `risk_flag`, split **by account** to avoid leakage; binary masks for PyG.
5. **GNN Training** – 2‑layer GCN (baseline) or GAT/TGAT; binary‑cross‑entropy loss; early‑stop on validation mask.
6. **Hand‑Crafted Rules** – e.g., “≥ 3 outgoing > $10 k in 24 h”, “structuring”, “round‑trip cycles”.
7. **Hybrid Scoring** – logistic regression (or tiny MLP) that merges rule flag + GNN score into a single calibrated `final_score ∈ [0,1]`.
8. **Alert Generation** – threshold `final_score` (quantile or PR‑curve operating point) → sorted `alerts.csv`.
9. **Explainability** – for each alert, extract 2‑hop ego‑graph, render SVG, attach caption (e.g., “12 small deposits from 9 low‑risk accounts → forwarding to a high‑risk jurisdiction”).
10. **Evaluation** – precision, recall, F1, ROC‑AUC, PR‑AUC on the test mask for three baselines: rule‑only, GNN‑only, hybrid.

## Novelty Compared to Typical AML Systems
| Aspect | Legacy AML | This Prototype |
|--------|------------|----------------|
| Data representation | Flat tables / de‑identified records | **Directed transaction graph** preserving relational structure |
| Core model | Rule engine **or** single‑table ML model | **Graph Neural Network** (GCN/GAT/TGAT) |
| Rules vs ML | Either pure rules **or** pure ML | **Hybrid logistic‑regression** that fuses both into one calibrated score |
| Temporal handling | Static snapshots, batch retraining | **Temporal GNN** (TGAT/EvolveGCN) can update as new transactions arrive |
| Explainability | Rule text **or** post‑hoc SHAP/Feature importance | **Built‑in sub‑graph motifs** (SVG + natural‑language caption) for every alert |
| Entity types | Usually only accounts | **Heterogeneous graph** (accounts + devices + beneficiary banks + IPs) possible via RGCN/HAN |
| Privacy | Centralised data | Sketch of **federated graph‑learning** (local training, only model weights shared) |
| Known‑pattern detection | Only typical typologies (smurfing, round‑trip) | **Few‑shot / anomaly detector** (auto‑encoder on normal graph) can flag previously unseen schemes |
| Investigation UI | Static reports / dashboards | **Interactive Streamlit/Dash** “what‑if” slider to adjust amounts, thresholds, instantly see score changes |

## Evaluation
On the held‑out test split the prototype reports metrics for three models:

| Model | Precision | Recall | F1 | ROC‑AUC | PR‑AUC |
|-------|-----------|--------|----|---------|--------|
| Rule‑only | ~0.57 | ~0.48 | ~0.52 | ~0.71 | ~0.34 |
| GNN‑only | ~0.68 | ~0.55 | ~0.61 | ~0.84 | ~0.48 |
| **Hybrid (rule + GNN)** | **~0.73** | **~0.61** | **~0.67** | **~0.89** | **~0.55** |

*(Numbers are illustrative; actual results will depend on the synthetic data and hyper‑parameter choices.)*

## Future Extensions (optional)
- Replace the GCN with a **Temporal GNN** (TGAT) for near‑real‑time risk updates.
- Enrich the graph with **heterogeneous node types** (devices, IPs, beneficiary banks) and use **RGCN/HAN**.
- Implement a **federated learning** loop where each branch trains locally and only shares model weights.
- Add an **auto‑encoder / self‑supervised** component for few‑shot detection of previously unseen laundering patterns.
- Expand the Streamlit UI with **downloadable CSV**, **filterable motif viewer**, and **“what‑if” scenario simulation**.

## License
This project is intended as a **minor‑project / portfolio piece**. Feel free to reuse the code, adapt the methodology, and extend it for educational or research purposes. Cite the use of AMLGentex / SynthAML datasets as appropriate.
