# Project Roadmap — Easy-to-Follow Plan

This document explains our **Explainable Money-Laundering Detection** project in simple terms: **what we are building, which algorithms we will use, why we chose them, and the 6 phases we will build them in.**

For step-by-step checklists, see the [`phases/`](phases/) folder.

---

## The Big Picture (How It Works)

Think of the project as a smart detective system for bank transactions:

```mermaid
flowchart LR
    P1["1. Get Data\nClean bank accounts\n& transfers"] --> P2["2. Draw the Network\nConnect accounts &\nmeasure suspicious stats"]
    P2 --> P3["3. Detect Risk\nAI (GNN) + Bank Rules\ncombined into 1 score"]
    P3 --> P4["4. Explain Alerts\nRank top suspects,\ndraw mini-map & caption"]
    P4 --> P5["5. Check Accuracy\nTest on unseen data\n& run in 1 command"]
    P5 --> P6["6. Demo App (Optional)\nInteractive dashboard\nto explore alerts"]
```

---

## Which Algorithms We Will Use (Explained Simply)

### Phase 1 — Prepare the Data
- **Synthetic Data Generator (`00_generate_data.py`, optional):** If we don't have the SynthAML/AMLGentex CSV files yet, we write a script that creates fake bank accounts and transfers. We mix in realistic laundering tricks so the system has real patterns to learn:
  - *Smurfing / structuring:* splitting big money into many small transfers (just under `$10,000`) to avoid getting noticed.
  - *Fan-in → Fan-out:* many accounts sending money into one "middleman" account, which quickly sends it abroad.
  - *Rapid pass-through:* money arrives and leaves almost immediately.
  - *Round-trip cycles:* money bounces around A → B → C → A to hide where it came from.
- **Data Cleaning (`01_ingest.py`):** Fixes column names and dates, removes blank/duplicate/invalid rows, and makes sure every transfer links to real accounts.

### Phase 2 — Build the Network & Compute Clues
- **Directed Graph (`networkx.DiGraph`):** Every **account** is a dot (node), and every **money transfer** is an arrow (edge) showing who paid whom and how much.
- **Clues / Features for Each Account (`03_features.py`):**
  - *Connection clues:* How many accounts send/receive money here? Plus **PageRank** (measures how "central" or important an account is in the money network) and **Clustering** (measures if its neighbors also trade tightly with each other, like a secret group).
  - *Money clues:* Total money in, total money out, average/biggest transfer, and whether money out ≈ money in.
  - *Timing clues:* Time gaps between transfers, and a **24-hour sliding window** to count sudden bursts of activity.
  - *Pattern clues:* How many two-way trades (`A ↔ B`) or triangles (`A-B-C`) the account belongs to.
  - *Country clue:* Whether the account is in a high-risk country.
- **Fair Split & Scaling (`04_split.py`):**
  - **Stratified Split (`70%` train / `15%` val / `15%` test):** Splits accounts evenly so each group has the same fraction of suspicious accounts. This prevents "cheating" by keeping test accounts completely hidden until the end.
  - **StandardScaler (Z-score):** Puts all numbers (like `$50,000` volume and `3` transfers) on the same scale so the AI learns smoothly. Learned **only** from training accounts.

### Phase 3 — Detect Suspicious Accounts (AI + Rules)
We use **two different detectors** and combine them so we get both smart pattern-finding *and* clear reasons:

1. **AI Model — Graph Neural Network (`05_train.py`):**
   - **2-Layer GCN (Graph Convolutional Network):** Our main AI model. It looks at each account's own clues **plus** the clues of the accounts connected to it (its neighbors), so suspicious groups stand out together.
   - *(Optional upgrade)* **GAT (Graph Attention Network):** Like GCN, except it learns which neighbors to pay *more* attention to.
   - **Weighted Loss (`BCEWithLogitsLoss` with `pos_weight`):** Because most bank accounts are normal (say 95% normal vs. 5% suspicious), this gives extra weight to catching the rare suspicious ones.
   - **Adam Optimizer + Early Stopping:** Updates the model step by step and automatically stops when performance on validation accounts stops improving (prevents memorizing).
   - **Output:** `gnn_score` between `0` (looks safe) and `1` (looks very suspicious).

2. **Hand-Crafted Bank Rules (`06_rules.py`):**
   Five simple, easy-to-explain checks banks actually care about:
   - **R1 — Fast Big Transfers:** `3+` outgoing transfers over `$10,000` within `24 hours`.
   - **R2 — Structuring (Smurfing):** `3+` transfers between `$8,000` and `$10,000` within `48 hours` (just under reporting limits).
   - **R3 — Money Loop (Cycle Detection via DFS):** Searches up to `4` steps ahead to see if money loops back to the starting account (`A → B → C → A`).
   - **R4 — Rapid Pass-Through:** Large money comes in and almost the same amount (`80%–120%`) leaves within `48 hours`.
   - **R5 — High-Risk Country:** Direct transfer involving a flagged high-risk country.
   - **Output:** Which rules fired, a `rule_flag` (`0` or `1`), and a `rule_score` from `0` to `1`.

3. **Combining Both — Hybrid Scorer (`07_hybrid.py`):**
   - **Logistic Regression:** A simple, trustworthy math formula that takes the AI score (`gnn_score`) and the rule outputs (`rule_score`, `rule_flag`) and blends them into one final risk score (`final_score` from `0` to `1`).
   - Trained **only** on validation accounts so it stays honest and never peeks at test accounts.

### Phase 4 — Rank Alerts & Explain Why
- **Alert Prioritisation (`08_alerts.py`):** Picks the riskiest accounts (e.g., top `10%`, or the best cutoff found on validation data), sorts them from highest to lowest risk, and saves `alerts/alerts.csv`.
- **Visual Mini-Map (`09_motifs.py`):**
  - **2-Hop Ego-Graph (BFS):** Zooms in on each flagged account, its direct partners (1 step away), and its partners' partners (2 steps away). Keeps the biggest `25` transfers so the picture stays clean.
  - **Spring Layout SVG (`matplotlib`):** Draws the mini-map as a crisp `.svg` image—highlighting the suspect account, coloring risky neighbors, and making bigger transfers thicker arrows.
- **Plain-English Explanation (`09_motifs.py`):**
  - **Template Caption Generator:** Automatically writes a clear sentence for each alert using the real facts (e.g., *"Received 8 small transfers under \$10k from low-risk accounts and forwarded \$74k to a high-risk country; triggered Structuring and High-Risk Country rules."*). No guessing or made-up text.

### Phase 5 — Test How Good It Is & Make It Easy to Run
- **Evaluation (`10_evaluate.py`):** Compares **Rules only** vs. **AI (GCN) only** vs. **Hybrid (Rules + AI)** on the untouched test accounts using simple scorecards:
  - **Precision:** Out of the alerts we raised, how many were actually suspicious? (Lower = too many false alarms.)
  - **Recall:** Out of all real suspicious accounts, how many did we catch?
  - **F1-Score:** Single balanced score combining Precision and Recall.
  - **ROC-AUC:** How well the model ranks bad accounts above good ones overall.
  - **PR-AUC:** Best overall score when suspicious accounts are rare (our most important metric).
  - **Precision@K:** How many real suspects appear in the very top `10`, `25`, or `50` alerts?
- **One-Command Runner (`run_all.py`):** Runs every step from start to finish with `python -m src.run_all`, using a fixed random seed (`42`) so results are repeatable.

### Phase 6 — Optional Interactive App & Future Ideas
- **Streamlit Dashboard (`src/app.py`):** A simple web app where a user can slide a risk threshold, filter alerts, inspect the SVG mini-map + explanation, download `alerts.csv`, and test "what-if" changes.
- **Future Upgrades (optional):**
  - **TGAT / EvolveGCN:** Handles live transactions changing over time.
  - **RGCN / HAN:** Adds devices, IP addresses, and banks—not just accounts.
  - **Graph Autoencoder (GAE):** Spots brand-new laundering tricks even without labeled examples.

---

## Our 3 Golden Rules for Honest Results
1. **No peeking at the exam:** Accounts are split into *Train* (study), *Validation* (practice/tune), and *Test* (final exam). Test accounts are only touched once in Phase 5.
2. **Handle rare fraud properly:** Because most transactions are legal, we judge success using **PR-AUC** and **Precision@K**—not just plain accuracy.
3. **Repeatable runs:** One fixed seed (`42`) means running the pipeline again gives the same results.

---

## Phase Tracker

| Phase | What We Build | Detailed Guide | Status |
|-------|---------------|----------------|--------|
| **1. Setup & Data** | Folders, libraries, clean CSVs (`AMLGentex/us_100K_difficult`) | [phase-1-setup-and-data.md](phases/phase-1-setup-and-data.md) | **Done** |
| **2. Graph & Features** | Transaction network, account clues, train/val/test split | [phase-2-graph-and-features.md](phases/phase-2-graph-and-features.md) | Pending |
| **3. Models & Scoring** | GCN AI model + 5 AML rules + Logistic Regression combiner | [phase-3-models-and-scoring.md](phases/phase-3-models-and-scoring.md) | Pending |
| **4. Alerts & Explainability** | Ranked `alerts.csv`, SVG mini-maps, plain-English captions | [phase-4-alerts-and-explainability.md](phases/phase-4-alerts-and-explainability.md) | Pending |
| **5. Evaluation & Runner** | Compare Rules vs. AI vs. Hybrid, charts, `run_all.py` | [phase-5-evaluation-and-runner.md](phases/phase-5-evaluation-and-runner.md) | Pending |
| **6. Optional UI & Upgrades** | Streamlit dashboard + optional GAT/TGAT/GAE ideas | [phase-6-ui-and-extensions.md](phases/phase-6-ui-and-extensions.md) | Pending *(Optional)* |
