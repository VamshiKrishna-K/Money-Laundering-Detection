import pandas as pd

raw = pd.read_csv("data/tx_log.csv", nrows=5)
accts = pd.read_csv("data/clean_accounts.csv")
tx = pd.read_csv("data/clean_transactions.csv")

print("=== BEFORE: data/tx_log.csv (first 5 rows) ===")
print(raw[["step", "type", "amount", "nameOrig", "bankOrig", "nameDest", "bankDest", "isSAR"]].to_string(index=False))

print(f"\n=== AFTER: data/clean_accounts.csv ({len(accts):,} rows | SAR: {accts['risk_flag'].sum():,}) ===")
print(accts.head(5).to_string(index=False))

print(f"\n=== AFTER: data/clean_transactions.csv ({len(tx):,} rows | SAR: {tx['is_sar'].sum():,}) ===")
print(tx.head(5).to_string(index=False))
