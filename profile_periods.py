import sys
import pandas as pd

df = pd.read_excel(sys.argv[1])
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["year"] = df["Date"].dt.year
df["ym"] = df["Date"].dt.to_period("M")

def summarise(g):
    return pd.Series({
        "n": len(g),
        "pct_1star": round((g["Rating"] == 1).mean() * 100, 1),
        "pct_5star": round((g["Rating"] == 5).mean() * 100, 1),
        "pct_dev_reply": round(g["Developer Reply"].notna().mean() * 100, 1),
        "median_len": int(g["Review"].astype(str).str.len().median()),
    })

print("BY YEAR")
print(df.groupby("year").apply(summarise).to_string())
print("\nBY MONTH, 2026")
print(df[df["Date"] >= "2026-01-01"].groupby("ym").apply(summarise).to_string())