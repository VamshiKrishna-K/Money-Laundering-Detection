"""Phase 3 — Hand-Crafted AML Rule Engine.

Guide: docs/phases/phase-3-models-and-scoring.md
Rules:
  - R1: High-value velocity burst (>= 3 outgoing tx > $10,000 in 24h)
  - R2: Structuring / smurfing (>= 3 tx in [$8,000, $10,000) in 48h)
  - R3: Round-trip cycle (bounded DFS, length 2-4)
  - R4: Rapid pass-through (0.80 <= outflow/inflow <= 1.20 within 48h)
  - R5: High-risk jurisdiction exposure

Inputs:
  - data/tx_graph.pkl
  - data/clean_transactions.csv
  - data/feature_meta.json

Outputs:
  - data/rule_flags.json
"""


def main() -> None:
    raise NotImplementedError("Phase 3 is pending implementation.")


if __name__ == "__main__":
    main()
