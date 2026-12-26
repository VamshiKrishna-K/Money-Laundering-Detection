# Phase 2 — Graph Construction & Feature Engineering

**Status:** Pending  
**Depends on:** [Phase 1 — Setup & Data](phase-1-setup-and-data.md)  
**Next:** [Phase 3 — Models & Hybrid Scoring](phase-3-models-and-scoring.md)

## Objective
Convert cleaned tabular data into a directed transaction graph, engineer node-level features (structural, monetary, temporal, motif), and produce a leakage-free stratified account-level train/val/test split.

## Algorithms & Feature Definitions
| Category | Algorithm / Method | Features & Formula |
|----------|-------------------|-------------------|
| **Graph Representation** | Directed aggregated graph (`networkx.DiGraph`) | Node = account (`country`, `risk_flag`, `is_high_risk_country`). Edge `(u, v)` aggregates `tx_count`, `total_amount`, `avg_amount`, `timestamps[]`, `amounts[]`. |
| **Structural** | Degree counts, **PageRank** (power iteration, `α = 0.85`), **Local Clustering Coefficient** (undirected projection) | `in_degree`, `out_degree`, `total_degree`, `unique_in_neighbors`, `unique_out_neighbors`, `pagerank`, `clustering_coef` |
| **Monetary** | Aggregated flow statistics | `total_inflow`, `total_outflow`, `net_flow`, `in_out_ratio = total_outflow / (total_inflow + 1e-6)`, `avg_tx_size`, `max_tx_size`, `std_tx_size` |
| **Temporal** | Sorted-timestamp gap analysis + **Two-pointer sliding window** (`O(n log n)`) | `active_span_hours`, `avg_gap_hours`, `min_gap_hours`, `max_tx_24h` (peak number of transactions within any 24h window) |
| **Motif / Topology** | Reciprocal edge count + undirected **Triangle Counting** (`nx.triangles`) | `cycle_2_count` (neighbors with both `u→v` and `v→u`), `triangle_count`, `fan_in_out_ratio = unique_in / (unique_out + 1)` |
| **Account Metadata** | Jurisdiction risk encoding | `is_high_risk_country` (`0`/`1` binary indicator) |
| **Split Algorithm** | **Stratified Random Split** (`sklearn.model_selection.train_test_split`, two-stage) | `70%` train / `15%` val / `15%` test stratified by `risk_flag`, `seed=42`, strictly **by account** |
| **Scaling** | **Z-score Standardization** (`sklearn.preprocessing.StandardScaler`) | Fit on `train_mask` **only**: `X_scaled = (X_raw - μ_train) / σ_train` (avoids train/test distribution leakage) |

## Inputs
- `data/clean_accounts.csv`
- `data/clean_transactions.csv`

## Files to Create
- `src/02_graph.py`
- `src/03_features.py`
- `src/04_split.py`

## Tasks
- [ ] Implement `src/02_graph.py`: build NetworkX `DiGraph`, print stats (nodes, edges, density, weakly connected components), save `data/tx_graph.pkl`.
- [ ] Implement `src/03_features.py`: compute all structural, monetary, temporal, motif, and metadata features in deterministic `node_ids` order; save `data/features_raw.npz` and `data/feature_meta.json`.
- [ ] Implement `src/04_split.py`: generate stratified `train_mask`, `val_mask`, `test_mask`, fit `StandardScaler` on `train_mask` only, save `data/features.npz` (`X`, `X_raw`, `y`, `train_mask`, `val_mask`, `test_mask`) and `models/scaler.pkl`.

## Outputs
- `data/tx_graph.pkl`
- `data/features.npz`
- `data/feature_meta.json`
- `models/scaler.pkl`

## Verification / Exit Criteria
- [ ] `02_graph.py`, `03_features.py`, and `04_split.py` run sequentially with zero errors.
- [ ] `X` has shape `(num_accounts, num_features)` with zero `NaN` or `inf` values.
- [ ] `train_mask`, `val_mask`, and `test_mask` are mutually exclusive and cover 100% of accounts.
- [ ] Positive class rate is consistent across train, val, and test splits.

## Suggested Commit / Checkpoint
`phase-2: build transaction graph, engineer node features, and create stratified masks`
