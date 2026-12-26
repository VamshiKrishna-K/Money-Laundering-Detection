# Phase 6 — Optional Interactive UI & Stretch Extensions

**Status:** Pending *(Optional)*  
**Depends on:** [Phase 5 — Evaluation & Orchestration](phase-5-evaluation-and-runner.md)

## Objective
Add an interactive analyst-facing Streamlit dashboard for exploring alerts and "what-if" scenarios, plus optional research algorithm upgrades for stronger demos or reports.

## Algorithms & Components

### 6.1 — Streamlit Analyst Dashboard (`src/app.py`)
- Interactive **threshold slider** updating filtered alerts & KPI counts live.
- Country / triggered-rule / score-range filters.
- Embedded **2-hop ego-graph SVG motif** viewer + NLG caption inspector.
- One-click **CSV export** of filtered alerts.
- **"What-if" Simulation:** Recompute live hybrid risk scores when analysts perturb rule weights, decision threshold, or simulated transaction flags (using saved `models/logreg.pkl` or linear weighting comparison).
- Model evaluation tab displaying `metrics.csv` and `roc_pr_curves.svg`.

### 6.2 — Optional Algorithm Extensions *(pick any)*
| Extension | Algorithm | Benefit |
|-----------|-----------|---------|
| **Attention GNN** | 2-layer **GAT** (`GATConv`, multi-head attention) | Learns edge/neighbor importance weights directly (also usable as attention-based explanation) |
| **Temporal GNN** | **TGAT** (time-encoded message passing) or **EvolveGCN** (RNN-updated GCN weights across time snapshots) | Captures evolving laundering behavior without full static retraining |
| **Heterogeneous GNN** | **RGCN** / **HAN** over multi-type nodes (`Account`, `Device`, `IP`, `Bank`) | Detects shared-device / mule-ring infrastructure beyond raw transfers |
| **Unsupervised Anomaly Detection** | **Graph Autoencoder (GAE / VGAE)** trained on normal accounts; reconstruction error = anomaly score | Flags previously unseen laundering typologies without labeled examples |

## Inputs
- `alerts/alerts.csv`
- `alerts/motifs/index.json` + SVG/TXT motif files
- `alerts/metrics.csv` and `alerts/roc_pr_curves.svg`
- `models/logreg.pkl`, `data/gnn_scores.npy`, `data/rule_flags.json`

## Files to Create
- `src/app.py` *(Streamlit dashboard)*
- Optional extension modules as chosen

## Tasks
- [ ] Build `src/app.py` with Overview KPIs, Alert Explorer, Motif Inspector, What-If Simulator, and Evaluation tab.
- [ ] *(Optional)* Run GAT vs. GCN comparison and log results in `alerts/metrics_comparison.csv`.
- [ ] *(Optional)* Prototype one stretch algorithm (e.g., GAE anomaly detector or EvolveGCN snapshot loop).

## Outputs
- Runnable dashboard: `streamlit run src/app.py`
- Optional comparative experiment results in `alerts/`

## Verification / Exit Criteria
- [ ] `streamlit run src/app.py` loads without errors and renders alerts, SVGs, captions, and charts.
- [ ] Adjusting the threshold slider or what-if controls dynamically updates table rows, rankings, and CSV downloads.
- [ ] Selecting different alerts updates both the SVG graph and caption correctly.

## Suggested Commit / Checkpoint
`phase-6: add interactive Streamlit dashboard and optional model extensions`
