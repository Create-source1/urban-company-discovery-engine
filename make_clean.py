import sys, os
import pandas as pd

df = pd.read_excel(sys.argv[1])
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
n_all = len(df)

df = df[df["Date"] >= "2025-01-01"].copy()
df["Review"] = df["Review"].fillna("").astype(str).str.strip()
df = df.sort_values("Date").reset_index(drop=True)
df.insert(0, "id", ["PS-%05d" % (i + 1) for i in df.index])
df["month"] = df["Date"].dt.strftime("%Y-%m")
df["dup_text"] = df["Review"].duplicated(keep=False) & (df["Review"].str.len() >= 40)

os.makedirs("data/clean", exist_ok=True)
df.to_csv("data/clean/reviews_2025on.csv", index=False, encoding="utf-8-sig")

print("ALL ROWS:", n_all)
print("KEPT (2025-01-01 onwards):", len(df))
print("DUPLICATE LONG TEXTS FLAGGED:", int(df["dup_text"].sum()))
print("RATING SHARE %:")
print((df["Rating"].value_counts(normalize=True).sort_index() * 100).round(1).to_string())