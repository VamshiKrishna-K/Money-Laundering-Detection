# Phase 4 — Alert Prioritisation & Explainability

**Status:** Pending  
**Depends on:** [Phase 3 — Models & Hybrid Scoring](phase-3-models-and-scoring.md)  
**Next:** [Phase 5 — Evaluation & Orchestration](phase-5-evaluation-and-runner.md)

## Objective
Generate a prioritized queue of analyst-ready alerts (`alerts.csv`) and attach visual 2-hop ego-graph SVG motifs paired with plain-English explanations for each alert.

## Algorithms & Design Choices
| Step | Algorithm / Method | Details |
|------|-------------------|---------|
| **Threshold Selection** | **Quantile thresholding** (default top `10%`) or **Max-F1 operating point** on the Validation PR curve | Threshold `τ` is selected using **only `val_mask`** (or fixed quantile budget matching analyst capacity). Accounts with `final_score >= τ` become alerts. |
| **Alert Ranking** | Descending sort by calibrated `final_score` | Tie-break by `rule_score`, then `total_outflow`. Assigns `rank = 1..M`. |
| **Sub-Graph Extraction** | **2-Hop Ego-Graph (BFS radius = 2)** via `nx.ego_graph(G.to_undirected(), ego, radius=2)` projected back onto directed `DiGraph` | To avoid unreadable hairball plots on hubs, prune to top `K=25` highest-value directed edges (always retaining 1-hop edges connected to `ego` when possible). |
| **Graph Layout & Rendering** | **Fruchterman–Reingold Force-Directed Layout** (`nx.spring_layout`, seeded) exported via `matplotlib` SVG backend | Zero extra binary dependency on Windows (optional `--backend graphviz` using `dot`/`sfdp`). Visual encoding:<br>- Alerted ego node: large star/highlighted border<br>- Neighbor colors: high-risk country / flagged rule / low-risk<br>- Edge width proportional to `log1p(total_amount)` with directional arrows |
| **Natural-Language Captions** | **Deterministic Template-Based NLG** | Computes structured facts directly from the ego-graph & rule engine (inflow/outflow tx counts, unique senders/receivers, high-risk jurisdictions, cycles, triggered rules) and formats a concise, audit-safe paragraph. No hallucination risk. |

## Inputs
- `data/tx_graph.pkl`
- `data/clean_accounts.csv`
- `data/clean_transactions.csv`
- `data/gnn_scores.npy`
- `data/rule_flags.json`
- `data/final_score.npy`
- `data/feature_meta.json`

## Files to Create
- `src/08_alerts.py`
- `src/09_motifs.py`

## Tasks
- [ ] Implement `src/08_alerts.py` exporting `alerts/alerts.csv` with columns:
  `rank`, `account_id`, `final_score`, `gnn_score`, `rule_score`, `rule_flag`, `triggered_rules`, `country`, `total_inflow`, `total_outflow`, `tx_count`, `threshold_used`, `split`.
- [ ] Implement `src/09_motifs.py`:
  - Generate motifs for top `N` alerts (default `--top-n 25`, configurable to all alerts).
  - Save SVG files to `alerts/motifs/<account_id>.svg`.
  - Save caption text files to `alerts/motifs/<account_id>.txt`.
  - Save consolidated metadata index to `alerts/motifs/index.json`.

## Outputs
- `alerts/alerts.csv`
- `alerts/motifs/<account_id>.svg`
- `alerts/motifs/<account_id>.txt`
- `alerts/motifs/index.json`

## Verification / Exit Criteria
- [ ] `alerts/alerts.csv` is sorted strictly descending by `final_score` with no duplicate `account_id`s.
- [ ] Opening generated `.svg` files displays clear, legible sub-graphs with highlighted ego nodes and directional arrows.
- [ ] Every SVG has a matching human-readable caption explaining why the account was flagged.

## Suggested Commit / Checkpoint
`phase-4: generate ranked alerts CSV, 2-hop SVG motifs, and natural-language captions`
