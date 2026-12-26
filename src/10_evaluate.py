"""Phase 5 — Held-Out Test-Set Evaluation.

Guide: docs/phases/phase-5-evaluation-and-runner.md
Metrics (strictly on test_mask; binary thresholds tuned on val_mask):
  - Precision, Recall, F1, ROC-AUC, PR-AUC (Average Precision), Precision@K
  - Compares Rule-only vs. GNN-only vs. Hybrid (Rule + GNN)

Inputs:
  - data/features.npz
  - data/feature_meta.json
  - data/gnn_scores.npy
  - data/rule_flags.json
  - data/final_score.npy
  - alerts/alerts.csv

Outputs:
  - alerts/metrics.json
  - alerts/metrics.csv
  - alerts/roc_pr_curves.svg
"""


def main() -> None:
    raise NotImplementedError("Phase 5 is pending implementation.")


if __name__ == "__main__":
    main()
