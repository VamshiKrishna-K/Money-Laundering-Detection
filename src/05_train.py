"""Phase 3 — GNN Training (GCN Baseline / Optional GAT).

Guide: docs/phases/phase-3-models-and-scoring.md
Algorithms:
  - 2-layer GCNConv (default) or GATConv (--model gat)
  - Class-weighted BCEWithLogitsLoss (pos_weight = N_neg / N_pos on train_mask)
  - Adam optimizer + early stopping on validation PR-AUC

Inputs:
  - data/tx_graph.pkl
  - data/features.npz
  - data/feature_meta.json

Outputs:
  - models/best_gcn.pt
  - data/gnn_scores.npy
"""


def main() -> None:
    raise NotImplementedError("Phase 3 is pending implementation.")


if __name__ == "__main__":
    main()
