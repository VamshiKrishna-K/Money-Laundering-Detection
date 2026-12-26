"""Phase 3 — Hybrid Logistic-Regression Scorer.

Guide: docs/phases/phase-3-models-and-scoring.md
Algorithm:
  - L2-regularized LogisticRegression combining [gnn_score, rule_score, rule_flag]
  - Fit strictly on val_mask (never on train logits or test_mask)

Inputs:
  - data/features.npz
  - data/feature_meta.json
  - data/gnn_scores.npy
  - data/rule_flags.json

Outputs:
  - models/logreg.pkl
  - data/final_score.npy
"""


def main() -> None:
    raise NotImplementedError("Phase 3 is pending implementation.")


if __name__ == "__main__":
    main()
