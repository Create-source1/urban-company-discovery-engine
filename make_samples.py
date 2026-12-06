import pandas as pd

df = pd.read_csv("data/clean/reviews_2025on_masked.csv", encoding="utf-8-sig")

A, B = [], []
for m, g in df.groupby("month"):
    g = g.sample(frac=1, random_state=42)
    A.append(g.iloc[:13])
    B.append(g.iloc[13:78])
A = pd.concat(A)
B = pd.concat(B)

cols = ["id", "month", "Date", "Rating", "Review_clean"]
A[cols].to_csv("data/clean/sample_A_themes.csv", index=False, encoding="utf-8-sig")
B[cols].to_csv("data/clean/sample_B_prevalence.csv", index=False, encoding="utf-8-sig")
df.groupby("month").size().rename("population").to_csv("data/clean/month_counts.csv")

print("Sample A rows:", len(A))
print("Sample B rows:", len(B))
print("Reviews in both A and B:", len(set(A["id"]) & set(B["id"])))
print("\nRating share % (1 to 5):")
for name, d in (("All 9,014", df), ("Sample A", A), ("Sample B", B)):
    print(name, (d["Rating"].value_counts(normalize=True).sort_index() * 100).round(1).tolist())