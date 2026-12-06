import sys, re
import pandas as pd

path = sys.argv[1]
df = pd.read_excel(path)
print("ROWS:", len(df))
print("COLUMNS:", list(df.columns))

# --- columns (set by name) ---
text_col = "Review"
rating_col = "Rating"
date_col = "Date"
print("TEXT COLUMN:", text_col, "| RATING COLUMN:", rating_col, "| DATE COLUMN:", date_col)

t = df[text_col].fillna("").astype(str).astype(object)

# --- basic counts ---
print("\nEMPTY TEXT:", int((t.str.strip() == "").sum()))
print("DUPLICATE TEXTS:", int(t[t.str.strip() != ""].duplicated().sum()))
print("MEDIAN LENGTH (chars):", int(t.str.len().median()))
print("SHORT (<20 chars) %:", round((t.str.len() < 20).mean() * 100, 1))
print("DEVANAGARI (Hindi script) %:", round(t.str.contains(r"[\u0900-\u097F]").mean() * 100, 1))

if rating_col:
    r = pd.to_numeric(df[rating_col], errors="coerce")
    print("\nRATING SHARE %:")
    print((r.value_counts(normalize=True).sort_index() * 100).round(1).to_string())

if date_col:
    d = pd.to_datetime(df[date_col], errors="coerce")
    print("\nDATE RANGE:", d.min(), "to", d.max())
    print("REVIEWS PER MONTH:")
    print(d.dt.to_period("M").value_counts().sort_index().to_string())

# --- keyword hits (counts only, not conclusions) ---
groups = {
    "again / next time": r"again|next time|repeat|rebook",
    "local / neighbour / other app": r"local|neighbou?r|other app|another app|offline|whatsapp",
    "didn't know / not aware": r"didn.?t know|did not know|not aware|unaware|no idea",
    "instahelp / maid": r"insta ?help|maid|quick",
    "price words": r"price|expensive|costly|charge|overcharg|rate",
}
print("\nKEYWORD HITS % of all reviews:")
for name, pat in groups.items():
    print(f"  {name}: {round(t.str.contains(pat, case=False, regex=True).mean() * 100, 1)}")

print("\n5 RANDOM REVIEWS (first 200 chars):")
for x in t[t.str.len() > 20].sample(5, random_state=1):
    print("-", x[:200].replace("\n", " "))