import re
import pandas as pd

df = pd.read_csv("data/clean/reviews_2025on.csv", encoding="utf-8-sig")
t = df["Review"].fillna("").astype(str).astype(object)

pats = {
    "[PHONE]": r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)",
    "[EMAIL]": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "[LINK]": r"https?://\S+|www\.\S+",
}
for tag, pat in pats.items():
    n = int(t.str.contains(pat, regex=True).sum())
    print(tag, "reviews affected:", n)
    t = t.str.replace(pat, tag, regex=True)

df["Review_clean"] = t
df.to_csv("data/clean/reviews_2025on_masked.csv", index=False, encoding="utf-8-sig")
print("Rows written:", len(df))