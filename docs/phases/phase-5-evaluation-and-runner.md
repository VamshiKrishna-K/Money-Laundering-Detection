# Phase 5 — Evaluation, Pipeline Runner & Documentation

**Status:** Pending  
**Depends on:** [Phase 4 — Alerts & Explainability](phase-4-alerts-and-explainability.md)  
**Next:** [Phase 6 — Optional UI & Extensions](phase-6-ui-and-extensions.md)

## Objective
Honestly evaluate Rule-only, GNN-only, and Hybrid models on the held-out test mask, provide a one-command pipeline runner, and update documentation with verified results.

## Evaluation Algorithms & Metrics
Evaluated **strictly on `test_mask`** (with binary decision thresholds tuned strictly on `val_mask`):

| Metric | Algorithm / Function | Why It Matters |
|--------|---------------------|----------------|
| **Precision** | `TP / (TP + FP)` | Measures false-positive burden on AML analysts |
| **Recall** | `TP / (TP + FN)` | Measures how many true laundering accounts are caught |
| **F1-Score** | `2 * P * R / (P + R)` | Harmonic balance at the chosen operating threshold |
| **ROC-AUC** | `roc_auc_score` (trapezoidal area under TPR vs FPR) | Threshold-independent ranking quality |
| **PR-AUC** | `average_precision_score` (area under Precision–Recall curve) | Primary metric under severe class imbalance |
| **Precision@K** | Fraction of true positives in top-`K` ranked test accounts (`K = 10, 25, 50`) | Direct measure of alert-prioritisation usefulness |

**Baselines Compared Side-by-Side:**
1. **Rule-only** (`rule_score`)
2. **GNN-only** (`gnn_score`)
3. **Hybrid** (`final_score` = Logistic Regression over GNN + Rules)

## Inputs
- `data/features.npz` (`y`, `val_mask`, `test_mask`)
- `data/gnn_scores.npy`
- `data/rule_flags.json`
- `data/final_score.npy`
- `alerts/alerts.csv`

## Files to Create / Update
- `src/10_evaluate.py`
- `src/run_all.py`
- `README.md` (update Evaluation section with actual metrics)

## Tasks
- [ ] Implement `src/10_evaluate.py`:
  - Select each model's binary threshold via max-F1 sweep on `val_mask` and apply unchanged to `test_mask`.
  - Compute Precision, Recall, F1, ROC-AUC, PR-AUC, Precision@K, and confusion matrices.
  - Save `alerts/metrics.json`, `alerts/metrics.csv`, and combined ROC + PR curve plot `alerts/roc_pr_curves.svg`.
- [ ] Implement `src/run_all.py`:
  - Orchestrate optional `00_generate_data.py` (`--generate-data`) followed by `01` → `10` with per-step timing, logging, and fail-fast exit codes.
  - Accept CLI flags such as `--model gcn|gat`, `--seed 42`, `--top-n 25`.
- [ ] Update [README.md](../../README.md):
  - Replace illustrative table with actual test-set results (noting dataset details).
  - Document exact command to reproduce (`python -m src.run_all`).

## Outputs
- `alerts/metrics.json` and `alerts/metrics.csv`
- `alerts/roc_pr_curves.svg`
- Working `python -m src.run_all` end-to-end execution
- Updated `README.md`

## Verification / Exit Criteria
- [ ] Clean run via `python -m src.run_all` succeeds from start to finish with exit code 0.
- [ ] Evaluation prints all metrics for all 3 models with zero test-set leakage.
- [ ] Second run with the same seed reproduces consistent metrics.

## Suggested Commit / Checkpoint
`phase-5: add test-set evaluation, curves, single-command runner, and final results`
