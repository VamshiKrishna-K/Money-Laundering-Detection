"""Phase 4 — Ranked Alert Generation.

Guide: docs/phases/phase-4-alerts-and-explainability.md
Algorithms:
  - Threshold via top-k quantile (default 10%) or max-F1 on val_mask
  - Descending rank by final_score (tie-break: rule_score, total_outflow)

Inputs:
  - data/clean_accounts.csv
  - data/clean_transactions.csv
  - data/features.npz
  - data/feature_meta.json
  - data/gnn_scores.npy
  - data/rule_flags.json
  - data/final_score.npy

Outputs:
  - alerts/alerts.csv
"""


def main() -> None:
    raise NotImplementedError("Phase 4 is pending implementation.")


if __name__ == "__main__":
    main()
