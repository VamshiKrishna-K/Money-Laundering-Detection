# Explainable Graph-Based Money-Laundering Detection & Alert Prioritisation 

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-GNN-EE4C2C?logo=pytorch&logoColor=white)
![NetworkX](https://img.shields.io/badge/NetworkX-Graph_Analytics-1E88E5)
![Dataset](https://img.shields.io/badge/Dataset-AMLGentex%2Fus__100K__difficult-FFD21E?logo=huggingface&logoColor=black)
![Status](https://img.shields.io/badge/Progress-Phase_1_Complete-2EA44F)

An end-to-end, reproducible Anti-Money Laundering (AML) prototype that models financial transactions as a **directed graph**, combines a **Graph Neural Network (GNN)** with **interpretable domain rules** via calibrated logistic regression, and produces **ranked alerts** accompanied by **2-hop ego-graph SVG explanations** and deterministic natural-language summaries.

---

## Architecture Overview

```mermaid
flowchart LR
    P1["Phase 1\nData Ingestion &\nCleaning"] --> P2["Phase 2\nDirected Graph &\nFeature Engineering"]
    P2 --> P3A["Phase 3A\nGNN Model\n(GCN / GAT)"]
    P2 --> P3B["Phase 3B\nAML Rule Engine\n(R1–R5)"]
    P3A --> P3C["Phase 3C\nLogistic Regression\nHybrid Scorer"]
    P3B --> P3C
    P3C --> P4["Phase 4\nAlert Ranking,\nSVG Motifs & Captions"]
    P4 --> P5["Phase 5\nTest Evaluation &\nPipeline Runner"]
    P5 --> P6["Phase 6 (Optional)\nStreamlit Analyst UI"]
```

---

## Implementation Status

| Phase | Scope | Documentation | Status |
|-------|-------|---------------|--------|
| **Phase 1** | Environment setup, `AMLGentex/us_100K_difficult` ingestion & cleaning | [phase-1-setup-and-data.md](docs/phases/phase-1-setup-and-data.md) | Complete |
| **Phase 2** | Directed transaction graph, node features & stratified account split | [phase-2-graph-and-features.md](docs/phases/phase-2-graph-and-features.md) | Pending |
| **Phase 3** | 2-layer GCN (optional GAT), AML rule engine (R1–R5) & hybrid scorer | [phase-3-models-and-scoring.md](docs/phases/phase-3-models-and-scoring.md) | Pending |
| **Phase 4** | Alert prioritisation, 2-hop ego-graph SVGs & NLG captions | [phase-4-alerts-and-explainability.md](docs/phases/phase-4-alerts-and-explainability.md) | Pending |
| **Phase 5** | Held-out test evaluation, ROC/PR curves & single-command runner | [phase-5-evaluation-and-runner.md](docs/phases/phase-5-evaluation-and-runner.md) | Pending |
| **Phase 6** | Interactive Streamlit dashboard & stretch GNN variants | [phase-6-ui-and-extensions.md](docs/phases/phase-6-ui-and-extensions.md) | Optional |

---

## Methodology & Algorithms

| Stage | Module | Algorithms & Key Design Choices |
|-------|--------|---------------------------------|
| **Data Ingestion** | `src/01_ingest.py` | Chunked streaming (`chunksize=500,000`), schema validation, compact dtype casting, rule-based filtering, entity/role partitioning (`source`/`sink`/`INITALBALANCE`), vectorized NumPy aggregation (`np.add.at`, `np.maximum.at`), exact deduplication, and `OR` roll-up of `isSAR` → `risk_flag`. |
| **Graph Construction** | `src/02_graph.py` | Directed weighted transaction graph (`networkx.DiGraph`). Nodes represent real accounts (`100,000`); edges aggregate `tx_count`, `total_amount`, `avg_amount`, and step distributions. |
| **Feature Engineering** | `src/03_features.py` | Structural (in/out/total degree, unique counterparties, **PageRank** `α=0.85`, clustering coefficient), monetary (A2A inflow/outflow, net flow, out/in ratio, avg/max/std size, `initial_balance`, `ext_inflow`/`ext_outflow`), temporal (active span, inter-step gaps, sliding-window burst count), motif (reciprocal 2-cycles, triangles, fan-in/out ratio), and account attributes (`days_in_bank`, `phone_changes`). |
| **Split & Scaling** | `src/04_split.py` | Stratified account-level split (**70% train / 15% val / 15% test**, `seed=42`) preserving the 2.04% SAR ratio. Z-score standardization (`StandardScaler`) fit strictly on `train_mask`. |
| **GNN Risk Model** | `src/05_train.py` | **2-layer GCN** baseline (optional **GAT** variant) with ReLU/ELU and Dropout. Trained with class-weighted `BCEWithLogitsLoss(pos_weight = N_neg / N_pos)`, **Adam** optimizer, and early stopping on validation **PR-AUC**. |
| **AML Rule Engine** | `src/06_rules.py` | Five deterministic compliance heuristics calibrated to the dataset distribution: velocity burst (`R1`), structuring/smurfing (`R2`), bounded **DFS cycle detection** of length 2–4 (`R3`), rapid pass-through (`R4`), and external/multi-bank anomaly (`R5`). |
| **Hybrid Scorer** | `src/07_hybrid.py` | L2-regularized **Logistic Regression** combining `[gnn_score, rule_score, rule_flag]` into a single calibrated probability `final_score ∈ [0, 1]`. Fit strictly on `val_mask` to avoid overfitting to training logits or leaking test labels. |
| **Alert Prioritisation** | `src/08_alerts.py` | Threshold selection via top-k quantile or validation max-F1 operating point; descending sort into `alerts/alerts.csv`. |
| **Explainability** | `src/09_motifs.py` | **2-hop ego-graph extraction** (BFS, top-weighted edge pruning), force-directed **SVG rendering** (`matplotlib` backend; optional Graphviz), and deterministic template-based **NLG captions** grounded in graph statistics and triggered rules. |
| **Evaluation** | `src/10_evaluate.py` | Held-out test-mask benchmarking of **Rule-only** vs. **GNN-only** vs. **Hybrid** using Precision, Recall, F1, **ROC-AUC**, **PR-AUC (Average Precision)**, and **Precision@K** (`K=10, 25, 50`). |

### Data Integrity & Anti-Leakage Safeguards
- **Label isolation:** `is_sar`, `alert_id`, and `model_type` are excluded from all node features and AML rules.
- **Temporal shortcut prevention:** Raw `step`-minimum features are excluded (SAR transfers start at `step=0` in `tx_log.csv`).
- **Strict split boundaries:** `StandardScaler` is fit on `train_mask`; early stopping, hybrid logistic regression, and decision thresholds use `val_mask`; `test_mask` is evaluated once in Phase 5.
- **Imbalance-aware optimization:** Uses class-weighted BCE loss and prioritizes **PR-AUC** and **Precision@K** over accuracy.
- **Reproducibility:** Shared fixed seed (`42`) across data splits, training, and layouts.

---

## Repository Structure

```text
.
├── docs/
│   ├── GUIDE.md              # PowerShell command reference cheat-sheet
│   └── phases/               # Phase-by-phase implementation guides & checklists
│       ├── phase-1-setup-and-data.md
│       ├── phase-2-graph-and-features.md
│       ├── phase-3-models-and-scoring.md
│       ├── phase-4-alerts-and-explainability.md
│       ├── phase-5-evaluation-and-runner.md
│       └── phase-6-ui-and-extensions.md
├── data/                     # Raw & cleaned datasets (git-ignored)
├── src/                      # Modular pipeline scripts (matched to docs/phases/)
│   ├── __init__.py
│   ├── 00_generate_data.py   # [Optional fallback] Synthetic data generator stub
│   ├── 01_ingest.py          # [Phase 1] Download, clean & partition AMLGentex data
│   ├── 02_graph.py           # [Phase 2] Build NetworkX DiGraph
│   ├── 03_features.py        # [Phase 2] Node feature engineering
│   ├── 04_split.py           # [Phase 2] Stratified split & train-only scaling
│   ├── 05_train.py           # [Phase 3] GNN training (GCN / optional GAT)
│   ├── 06_rules.py           # [Phase 3] AML rule engine (R1–R5)
│   ├── 07_hybrid.py          # [Phase 3] Logistic-regression hybrid scorer
│   ├── 08_alerts.py          # [Phase 4] Thresholding & alerts.csv export
│   ├── 09_motifs.py          # [Phase 4] 2-hop ego-graph SVG + NLG captions
│   ├── 10_evaluate.py        # [Phase 5] Test-mask evaluation & ROC/PR curves
│   ├── run_all.py            # [Phase 5] End-to-end pipeline runner
│   └── app.py                # [Phase 6, optional] Streamlit analyst dashboard
├── models/                   # Saved scalers & model weights (git-ignored)
├── alerts/                   # Ranked alerts, metrics & motif SVGs
│   └── motifs/
├── outputs/
│   └── show_outputs.py       # Quick Before vs. After CSV inspection script
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1. Environment Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Run Phase 1 (Data Ingestion & Cleaning)

`src/01_ingest.py` automatically downloads `AMLGentex/us_100K_difficult` (`data/tx_log.csv`) if missing and produces `data/clean_accounts.csv` and `data/clean_transactions.csv`:

```powershell
python src\01_ingest.py
python outputs\show_outputs.py   # Preview Before vs. After tables
```

### 3. Subsequent Pipeline Stages *(under implementation)*

```powershell
python src/02_graph.py
python src/03_features.py
python src/04_split.py
python src/05_train.py
python src/06_rules.py
python src/07_hybrid.py
python src/08_alerts.py
python src/09_motifs.py
python src/10_evaluate.py
# Or end-to-end once Phase 5 is complete:
python -m src.run_all
# Optional Streamlit analyst UI (Phase 6):
streamlit run src/app.py
```

---

## Comparison with Legacy AML Systems

| Dimension | Legacy AML | This Prototype |
|-----------|------------|----------------|
| Data representation | Flat relational tables | **Directed transaction graph** preserving multi-hop structure |
| Core detector | Rule engine **or** tabular ML | **Graph Neural Network** (GCN / optional GAT) |
| Rules vs. ML | Siloed rules or black-box ML | **Calibrated hybrid logistic regression** fusing both signals |
| Explainability | Rule text or post-hoc feature weights | **2-hop ego-graph SVG motifs** + deterministic NLG captions |
| Imbalance handling | Raw accuracy / fixed thresholds | Class-weighted loss, **PR-AUC** early stopping & **Precision@K** |
| Analyst workflow | Static reports | Optional interactive **Streamlit** dashboard with what-if controls |

---

## Evaluation *(Illustrative)*

Final held-out test-mask metrics will replace these reference targets upon completing Phase 5:

| Model | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|-------|----------:|-------:|---:|--------:|-------:|
| Rule-only | ~0.57 | ~0.48 | ~0.52 | ~0.71 | ~0.34 |
| GNN-only | ~0.68 | ~0.55 | ~0.61 | ~0.84 | ~0.48 |
| **Hybrid (Rule + GNN)** | **~0.73** | **~0.61** | **~0.67** | **~0.89** | **~0.55** |

---

## Future Extensions
- **Temporal GNNs** (`TGAT` / `EvolveGCN`) for near-real-time risk updates across evolving snapshots.
- **Heterogeneous graphs** (`RGCN` / `HAN`) incorporating devices, IPs, and beneficiary institutions.
- **Unsupervised anomaly detection** (Graph Autoencoder) to surface previously unseen laundering typologies.
- **Federated graph learning** allowing participating banks to train collaboratively without sharing raw records.

## Acknowledgements & License
Developed for educational and portfolio use. Dataset provided by **AMLGentex** ([`AMLGentex/us_100K_difficult`](https://huggingface.co/datasets/AMLGentex/us_100K_difficult), MIT License). Please cite AMLGentex appropriately when referencing or extending this work.

Team - Vamshi Krishna, Sreekar, Yashash Chandra
