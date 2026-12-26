"""Phase 2 — Stratified Account-Level Split & Scaling.

Guide: docs/phases/phase-2-graph-and-features.md
Algorithms:
  - Two-stage stratified split by account (70% train / 15% val / 15% test)
  - Z-score standardization (StandardScaler fit strictly on train_mask)

Inputs:
  - data/features_raw.npz
  - data/feature_meta.json

Outputs:
  - data/features.npz (X, X_raw, y, train_mask, val_mask, test_mask)
  - models/scaler.pkl
"""


def main() -> None:
    raise NotImplementedError("Phase 2 is pending implementation.")


if __name__ == "__main__":
    main()
