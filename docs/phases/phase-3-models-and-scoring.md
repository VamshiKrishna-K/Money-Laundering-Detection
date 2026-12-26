# Phase 3 — Core Detection Models (GNN + Rules + Hybrid)

**Status:** Pending  
**Depends on:** [Phase 2 — Graph & Features](phase-2-graph-and-features.md)  
**Next:** [Phase 4 — Alerts & Explainability](phase-4-alerts-and-explainability.md)

## Objective
Train a Graph Neural Network risk model, run an interpretable hand-crafted AML rule engine, and fuse both signals via a calibrated logistic-regression hybrid scorer without leaking test labels.

## Algorithms & Hyperparameters

### 1. GNN Baseline — 2-Layer GCN (`src/05_train.py`)
- **Architecture:** Kipf & Welling Graph Convolutional Network (`torch_geometric.nn.GCNConv`):
  - `GCNConv(in_dim, 64)` → `ReLU` → `Dropout(p=0.3)` → `GCNConv(64, 1)` (output logit `z_i`).
  - Optional `--model gat` variant: `GATConv(in_dim, 16, heads=4, dropout=0.3)` → `ELU` → `Dropout(0.3)` → `GATConv(64, 1, heads=1)`.
- **Edge Direction:** Include directed `edge_index` (and optionally test reverse/undirected edges so upstream receivers & downstream senders both exchange messages).
- **Loss Function:** Class-weighted Binary Cross-Entropy:
  - `BCEWithLogitsLoss(pos_weight = N_neg_train / N_pos_train)` applied **only on `train_mask`**.
- **Optimizer & Training:** **Adam** (`lr=1e-3`, `weight_decay=5e-4`), max `300` epochs, **early stopping** (patience `25`) monitoring **Validation PR-AUC** (`average_precision_score`).
- **Output Score:** `gnn_score_i = sigmoid(z_i) ∈ [0, 1]`.

### 2. Hand-Crafted AML Rule Engine (`src/06_rules.py`)
Deterministic expert-system rules evaluated per account:
| Rule ID | Name | Algorithm / Condition | Weight |
|---------|------|----------------------|--------|
| `R1` | High-Value Velocity Burst | Sliding `24h` window: `>= 3` outgoing tx with `amount > $10,000` | `0.25` |
| `R2` | Structuring / Smurfing | Sliding `48h` window: `>= 3` outgoing or incoming tx in `[$8,000, $10,000)` | `0.25` |
| `R3` | Round-Trip Cycle | **Bounded Depth-First Search (DFS)** detecting directed simple cycles of length `2–4` containing the account | `0.25` |
| `R4` | Rapid Pass-Through | Total inflow `> $10,000` and `0.80 <= outflow / inflow <= 1.20` with outflow occurring within `48h` of inflow | `0.15` |
| `R5` | High-Risk Jurisdiction | Direct transaction(s) sent to or received from flagged high-risk country tiers | `0.10` |

- `rule_score = min(1.0, sum(weights of triggered rules))`
- `rule_flag = 1 if len(triggered_rules) >= 1 else 0`

### 3. Hybrid Meta-Scorer (`src/07_hybrid.py`)
- **Algorithm:** L2-regularized **Logistic Regression** (`sklearn.linear_model.LogisticRegression(C=1.0, class_weight="balanced", solver="lbfgs")`).
- **Meta-features:** `[gnn_score, rule_score, rule_flag]` (optionally individual `R1..R5` flags).
- **Anti-leakage Fitting:** Fit strictly on **`val_mask`** (never on `train_mask`, where GNN logits can be overconfident, and never on `test_mask`).
- **Output Score:** `final_score = predict_proba(...)[:, 1] ∈ [0, 1]`.

## Inputs
- `data/tx_graph.pkl`
- `data/features.npz`
- `data/feature_meta.json`
- `data/clean_transactions.csv`

## Files to Create
- `src/05_train.py`
- `src/06_rules.py`
- `src/07_hybrid.py`

## Tasks
- [ ] Implement `src/05_train.py` with GCN baseline (+ optional `--model gat` flag), save `models/best_gcn.pt` and `data/gnn_scores.npy`.
- [ ] Implement `src/06_rules.py` with R1–R5 rules, save `data/rule_flags.json`.
- [ ] Implement `src/07_hybrid.py` fitting L2 Logistic Regression on `val_mask`, save `models/logreg.pkl` and `data/final_score.npy`.

## Outputs
- `models/best_gcn.pt`
- `data/gnn_scores.npy`
- `data/rule_flags.json`
- `models/logreg.pkl`
- `data/final_score.npy`

## Verification / Exit Criteria
- [ ] GNN training logs show decreasing loss and save `models/best_gcn.pt`.
- [ ] `gnn_scores.npy` and `final_score.npy` align with `len(node_ids)` and stay within `[0, 1]`.
- [ ] `rule_flags.json` covers every account with `triggered_rules`, `rule_score`, and `rule_flag`.
- [ ] Logistic regression coefficients are printed; `test_mask` labels are never read during fitting.

## Suggested Commit / Checkpoint
`phase-3: train GCN model, implement AML rule engine, and add hybrid logistic scorer`
