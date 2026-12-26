"""Phase 1 — Data Ingestion & Cleaning for AMLGentex/us_100K_difficult.

Guide: docs/phases/phase-1-setup-and-data.md

Algorithm:
  - Streams `data/tx_log.csv` in chunks (auto-downloads from Hugging Face if missing).
  - Separates synthetic `source` (-2) / `sink` (-1) rows so they never become fake
    super-hub nodes in the transaction graph, while preserving their per-account
    totals (`initial_balance`, `ext_inflow`, `ext_outflow`, `ext_in_count`,
    `ext_out_count`, `ext_in_high_cnt`, `ext_out_high_cnt`) via vectorized numpy ops.
  - Cleans real account-to-account transfers: drops nulls, non-positive amounts,
    self-loops, and exact duplicate rows.
  - Derives `clean_accounts.csv` (100K accounts with bank, tenure, phone changes,
    external cash flows, and ground-truth `risk_flag` from `isSAR`).
  - Never exposes `is_sar`, `alert_id`, or `model_type` as model features; they are
    retained solely for labels and post-hoc evaluation/diagnostics.

Inputs:
  - data/tx_log.csv  (AMLGentex/us_100K_difficult)

Outputs:
  - data/clean_accounts.csv
  - data/clean_transactions.csv
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ID = "AMLGentex/us_100K_difficult"
RAW_FILENAME = "tx_log.csv"
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
RAW_PATH = DATA_DIR / RAW_FILENAME
OUT_ACCOUNTS = DATA_DIR / "clean_accounts.csv"
OUT_TRANSACTIONS = DATA_DIR / "clean_transactions.csv"

REQUIRED_COLS = [
    "step",
    "type",
    "amount",
    "nameOrig",
    "bankOrig",
    "daysInBankOrig",
    "phoneChangesOrig",
    "oldbalanceOrig",
    "newbalanceOrig",
    "nameDest",
    "bankDest",
    "daysInBankDest",
    "phoneChangesDest",
    "oldbalanceDest",
    "newbalanceDest",
    "isSAR",
    "alertID",
    "modelType",
]


def ensure_raw_dataset(raw_path: Path) -> Path:
    """Download tx_log.csv from Hugging Face if it does not exist locally."""
    if raw_path.exists():
        return raw_path
    from huggingface_hub import hf_hub_download

    raw_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"[01_ingest] Downloading {REPO_ID}/{RAW_FILENAME} -> {raw_path} ...")
    downloaded = hf_hub_download(
        repo_id=REPO_ID,
        filename=RAW_FILENAME,
        repo_type="dataset",
        local_dir=str(raw_path.parent),
    )
    return Path(downloaded)


def _grow(arr: np.ndarray, new_size: int, fill_value=0) -> np.ndarray:
    """Resize a 1D numpy accumulator if a larger account ID is encountered."""
    if new_size <= len(arr):
        return arr
    out = np.full(new_size, fill_value, dtype=arr.dtype)
    out[: len(arr)] = arr
    return out


def ingest(
    raw_path: Path = RAW_PATH,
    out_accounts: Path = OUT_ACCOUNTS,
    out_transactions: Path = OUT_TRANSACTIONS,
    chunksize: int = 500_000,
) -> None:
    t0 = time.perf_counter()
    raw_path = ensure_raw_dataset(raw_path)
    out_accounts.parent.mkdir(parents=True, exist_ok=True)
    out_transactions.parent.mkdir(parents=True, exist_ok=True)

    # Vectorized per-account accumulators (auto-grow if account_id >= cap)
    cap = 100_000
    seen = np.zeros(cap, dtype=np.bool_)
    bank_code = np.full(cap, -1, dtype=np.int16)
    days_in_bank = np.zeros(cap, dtype=np.int32)
    phone_changes = np.zeros(cap, dtype=np.int32)
    init_bal = np.zeros(cap, dtype=np.float64)
    ext_inflow = np.zeros(cap, dtype=np.float64)
    ext_outflow = np.zeros(cap, dtype=np.float64)
    ext_in_cnt = np.zeros(cap, dtype=np.int32)
    ext_out_cnt = np.zeros(cap, dtype=np.int32)
    ext_in_high = np.zeros(cap, dtype=np.int32)
    ext_out_high = np.zeros(cap, dtype=np.int32)
    risk_flag = np.zeros(cap, dtype=np.int8)
    alert_id_arr = np.full(cap, -1, dtype=np.int32)

    bank_to_code: dict[str, int] = {}
    code_to_bank: list[str] = []

    def encode_banks(values: pd.Series) -> np.ndarray:
        uniq = values.dropna().astype(str).unique()
        for name in uniq:
            if name not in bank_to_code:
                bank_to_code[name] = len(code_to_bank)
                code_to_bank.append(name)
        return values.map(bank_to_code).fillna(-1).astype(np.int16).to_numpy()

    def ensure_capacity(max_id: int) -> None:
        nonlocal cap, seen, bank_code, days_in_bank, phone_changes, init_bal
        nonlocal ext_inflow, ext_outflow, ext_in_cnt, ext_out_cnt
        nonlocal ext_in_high, ext_out_high, risk_flag, alert_id_arr
        if max_id < cap:
            return
        new_cap = max(max_id + 1, cap * 2)
        seen = _grow(seen, new_cap, False)
        bank_code = _grow(bank_code, new_cap, -1)
        days_in_bank = _grow(days_in_bank, new_cap, 0)
        phone_changes = _grow(phone_changes, new_cap, 0)
        init_bal = _grow(init_bal, new_cap, 0.0)
        ext_inflow = _grow(ext_inflow, new_cap, 0.0)
        ext_outflow = _grow(ext_outflow, new_cap, 0.0)
        ext_in_cnt = _grow(ext_in_cnt, new_cap, 0)
        ext_out_cnt = _grow(ext_out_cnt, new_cap, 0)
        ext_in_high = _grow(ext_in_high, new_cap, 0)
        ext_out_high = _grow(ext_out_high, new_cap, 0)
        risk_flag = _grow(risk_flag, new_cap, 0)
        alert_id_arr = _grow(alert_id_arr, new_cap, -1)
        cap = new_cap

    total_rows = 0
    dropped_null = 0
    dropped_nonpos = 0
    dropped_self = 0
    init_rows = 0
    ext_in_rows = 0
    ext_out_rows = 0
    min_step, max_step = 10**9, -1
    a2a_chunks: list[pd.DataFrame] = []

    use_dtypes = {
        "step": "int32",
        "type": "category",
        "amount": "float64",
        "nameOrig": "int32",
        "bankOrig": "object",
        "daysInBankOrig": "int32",
        "phoneChangesOrig": "int32",
        "nameDest": "int32",
        "bankDest": "object",
        "daysInBankDest": "int32",
        "phoneChangesDest": "int32",
        "isSAR": "int8",
        "alertID": "int32",
        "modelType": "int8",
    }

    print(f"[01_ingest] Streaming {raw_path} in chunks of {chunksize:,} ...", flush=True)
    for chunk_idx, ch in enumerate(
        pd.read_csv(raw_path, chunksize=chunksize, usecols=REQUIRED_COLS, dtype=use_dtypes),
        start=1,
    ):
        total_rows += len(ch)

        before = len(ch)
        ch = ch.dropna(subset=["step", "amount", "nameOrig", "nameDest", "isSAR"])
        dropped_null += before - len(ch)

        if not len(ch):
            continue

        min_step = min(min_step, int(ch["step"].min()))
        max_step = max(max_step, int(ch["step"].max()))

        before = len(ch)
        ch = ch[ch["amount"] > 0]
        dropped_nonpos += before - len(ch)

        if not len(ch):
            continue

        orig = ch["nameOrig"].to_numpy()
        dest = ch["nameDest"].to_numpy()
        amt = ch["amount"].to_numpy()
        is_sar = ch["isSAR"].to_numpy()
        aid = ch["alertID"].to_numpy()
        tx_type = ch["type"].astype(str).to_numpy()

        max_seen_id = max(int(orig.max()), int(dest.max()))
        if max_seen_id >= 0:
            ensure_capacity(max_seen_id)

        # Record SAR ground-truth account flags across ALL valid rows (incl. cash-outs)
        sar_idx = is_sar == 1
        if sar_idx.any():
            for arr in (orig[sar_idx], dest[sar_idx]):
                pos = arr >= 0
                if pos.any():
                    uids = arr[pos]
                    aids = aid[sar_idx][pos]
                    risk_flag[uids] = 1
                    valid_aid = aids >= 0
                    if valid_aid.any():
                        u_aid = uids[valid_aid]
                        unset = alert_id_arr[u_aid] < 0
                        alert_id_arr[u_aid[unset]] = aids[valid_aid][unset]

        is_init = tx_type == "INITALBALANCE"
        is_high = (amt > 10_000.0).astype(np.int32)

        # 1) Initial balance rows (source -> account)
        m_init = is_init & (dest >= 0)
        if m_init.any():
            init_rows += int(m_init.sum())
            d_ids = dest[m_init]
            seen[d_ids] = True
            init_bal[d_ids] = amt[m_init]
            b_codes = encode_banks(ch["bankDest"].iloc[m_init])
            bank_code[d_ids] = b_codes
            np.maximum.at(days_in_bank, d_ids, ch["daysInBankDest"].to_numpy()[m_init])
            np.maximum.at(phone_changes, d_ids, ch["phoneChangesDest"].to_numpy()[m_init])

        # 2) External funding inflows (source -> account, excluding INITALBALANCE)
        m_ext_in = (orig < 0) & (dest >= 0) & (~is_init)
        if m_ext_in.any():
            ext_in_rows += int(m_ext_in.sum())
            d_ids = dest[m_ext_in]
            seen[d_ids] = True
            np.add.at(ext_inflow, d_ids, amt[m_ext_in])
            np.add.at(ext_in_cnt, d_ids, 1)
            np.add.at(ext_in_high, d_ids, is_high[m_ext_in])
            np.maximum.at(days_in_bank, d_ids, ch["daysInBankDest"].to_numpy()[m_ext_in])
            np.maximum.at(phone_changes, d_ids, ch["phoneChangesDest"].to_numpy()[m_ext_in])

        # 3) External cash-outs (account -> sink)
        m_ext_out = (orig >= 0) & (dest < 0)
        if m_ext_out.any():
            ext_out_rows += int(m_ext_out.sum())
            o_ids = orig[m_ext_out]
            seen[o_ids] = True
            np.add.at(ext_outflow, o_ids, amt[m_ext_out])
            np.add.at(ext_out_cnt, o_ids, 1)
            np.add.at(ext_out_high, o_ids, is_high[m_ext_out])
            np.maximum.at(days_in_bank, o_ids, ch["daysInBankOrig"].to_numpy()[m_ext_out])
            np.maximum.at(phone_changes, o_ids, ch["phoneChangesOrig"].to_numpy()[m_ext_out])

        # 4) Account-to-account real transfers (graph edges)
        m_a2a = (orig >= 0) & (dest >= 0)
        if m_a2a.any():
            m_self = m_a2a & (orig == dest)
            dropped_self += int(m_self.sum())
            m_keep = m_a2a & (orig != dest)
            if m_keep.any():
                o_ids = orig[m_keep]
                d_ids = dest[m_keep]
                seen[o_ids] = True
                seen[d_ids] = True
                np.maximum.at(days_in_bank, o_ids, ch["daysInBankOrig"].to_numpy()[m_keep])
                np.maximum.at(phone_changes, o_ids, ch["phoneChangesOrig"].to_numpy()[m_keep])
                np.maximum.at(days_in_bank, d_ids, ch["daysInBankDest"].to_numpy()[m_keep])
                np.maximum.at(phone_changes, d_ids, ch["phoneChangesDest"].to_numpy()[m_keep])
                ob_codes = encode_banks(ch["bankOrig"].iloc[m_keep])
                db_codes = encode_banks(ch["bankDest"].iloc[m_keep])
                unset_o = bank_code[o_ids] < 0
                bank_code[o_ids[unset_o]] = ob_codes[unset_o]
                unset_d = bank_code[d_ids] < 0
                bank_code[d_ids[unset_d]] = db_codes[unset_d]

                a2a_chunks.append(
                    pd.DataFrame(
                        {
                            "step": ch["step"].to_numpy()[m_keep],
                            "type": tx_type[m_keep],
                            "src": o_ids,
                            "dst": d_ids,
                            "amount": np.round(amt[m_keep], 2),
                            "bank_orig": ch["bankOrig"].to_numpy()[m_keep].astype(str),
                            "bank_dest": ch["bankDest"].to_numpy()[m_keep].astype(str),
                            "is_sar": is_sar[m_keep],
                            "alert_id": aid[m_keep],
                            "model_type": ch["modelType"].to_numpy()[m_keep],
                        }
                    )
                )

        if chunk_idx % 4 == 0 or len(ch) < chunksize:
            print(f"  chunk {chunk_idx:>2d} | {total_rows:,} raw rows scanned ({time.perf_counter()-t0:.1f}s)", flush=True)

    # Concatenate & deduplicate A2A transfers
    tx_df = pd.concat(a2a_chunks, ignore_index=True)
    before_dedup = len(tx_df)
    tx_df = tx_df.drop_duplicates(
        subset=["step", "type", "src", "dst", "amount", "is_sar", "alert_id"]
    ).reset_index(drop=True)
    dropped_dups = before_dedup - len(tx_df)
    tx_df.insert(0, "tx_id", np.arange(len(tx_df), dtype=np.int32))

    # Build canonical accounts dataframe from vectorized arrays
    active_ids = np.flatnonzero(seen)
    bank_names = np.array(code_to_bank + ["unknown"], dtype=object)
    b_idx = bank_code[active_ids]
    b_idx = np.where(b_idx >= 0, b_idx, len(code_to_bank))

    accts_df = pd.DataFrame(
        {
            "account_id": active_ids.astype(np.int32),
            "country": "US",
            "bank": bank_names[b_idx],
            "days_in_bank": days_in_bank[active_ids],
            "phone_changes": phone_changes[active_ids],
            "initial_balance": np.round(init_bal[active_ids], 2),
            "ext_inflow": np.round(ext_inflow[active_ids], 2),
            "ext_outflow": np.round(ext_outflow[active_ids], 2),
            "ext_in_count": ext_in_cnt[active_ids],
            "ext_out_count": ext_out_cnt[active_ids],
            "ext_in_high_cnt": ext_in_high[active_ids],
            "ext_out_high_cnt": ext_out_high[active_ids],
            "risk_flag": risk_flag[active_ids],
            "alert_id": alert_id_arr[active_ids],
        }
    )

    # Save cleaned CSVs
    accts_df.to_csv(out_accounts, index=False)
    tx_df.to_csv(out_transactions, index=False)

    n_pos = int(accts_df["risk_flag"].sum())
    n_tot = len(accts_df)
    elapsed = time.perf_counter() - t0
    print(f"\n=== Phase 1 Ingestion Summary ({elapsed:.1f}s) ===")
    print(f"Raw rows scanned:          {total_rows:,}")
    print(f"  Dropped nulls:           {dropped_null:,}")
    print(f"  Dropped amount <= 0:     {dropped_nonpos:,}")
    print(f"  Dropped self-loops:      {dropped_self:,}")
    print(f"  Dropped duplicate A2A:   {dropped_dups:,}")
    print(f"  INITALBALANCE rows:      {init_rows:,} -> account initial_balance")
    print(f"  External source->acct:   {ext_in_rows:,} -> account ext_inflow/count")
    print(f"  External acct->sink:     {ext_out_rows:,} -> account ext_outflow/count")
    print(f"Step range:                {min_step} -> {max_step}")
    print(f"Clean accounts saved:      {n_tot:,} -> {out_accounts}")
    print(f"  risk_flag == 1 (SAR):    {n_pos:,} ({100.0 * n_pos / n_tot:.2f}%)")
    print(f"  Unique banks:            {accts_df['bank'].nunique()} ({sorted(accts_df['bank'].unique())})")
    print(f"Clean A2A tx saved:        {len(tx_df):,} -> {out_transactions}")
    print(f"  A2A is_sar == 1 tx:      {int(tx_df['is_sar'].sum()):,}")
    print(
        f"  Amount min/med/p95/max:  "
        f"{tx_df['amount'].min():,.2f} / "
        f"{tx_df['amount'].median():,.2f} / "
        f"{tx_df['amount'].quantile(0.95):,.2f} / "
        f"{tx_df['amount'].max():,.2f}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest and clean AMLGentex tx_log.csv")
    parser.add_argument("--raw", type=Path, default=RAW_PATH, help="Path to raw tx_log.csv")
    parser.add_argument("--out-accounts", type=Path, default=OUT_ACCOUNTS)
    parser.add_argument("--out-transactions", type=Path, default=OUT_TRANSACTIONS)
    parser.add_argument("--chunksize", type=int, default=500_000)
    args = parser.parse_args()
    ingest(
        raw_path=args.raw,
        out_accounts=args.out_accounts,
        out_transactions=args.out_transactions,
        chunksize=args.chunksize,
    )


if __name__ == "__main__":
    main()
