"""Phase 2 — Node-Level Feature Engineering.

Guide: docs/phases/phase-2-graph-and-features.md
Algorithms:
  - Structural: degree counts, PageRank (alpha=0.85), clustering coefficient
  - Monetary: inflow, outflow, net flow, out/in ratio, avg/max/std tx size
  - Temporal: inter-arrival gaps, two-pointer 24h sliding-window burst count
  - Motif/Topology: reciprocal edges (2-cycles), triangles, fan-in/out ratio
  - Metadata: is_high_risk_country

Inputs:
  - data/tx_graph.pkl

Outputs:
  - data/features_raw.npz
  - data/feature_meta.json
"""


def main() -> None:
    raise NotImplementedError("Phase 2 is pending implementation.")


if __name__ == "__main__":
    main()
