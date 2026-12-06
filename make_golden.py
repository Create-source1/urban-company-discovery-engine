import pandas as pd

b = pd.read_csv("data/clean/sample_B_prevalence.csv", encoding="utf-8-sig")
a = pd.read_csv("data/clean/appstore_in.csv", encoding="utf-8-sig")

rows = []
for _, r in b.sample(14, random_state=42).iterrows():
    rows.append(["Play Store", r["id"], r["Rating"], r["Review_clean"]])
for _, r in a.sample(3, random_state=42).iterrows():
    rows.append(["App Store", r["id"], r["Rating"], r["Review_clean"]])

out = pd.DataFrame(rows, columns=["source", "id", "rating", "text"])
out = out.sample(frac=1, random_state=7).reset_index(drop=True)
out["my_theme_in_my_words"] = ""
out["tone_neg_neu_pos"] = ""
out["about_what_happened_after_booking_y_n_unclear"] = ""
out.to_csv("data/clean/golden_to_label.csv", index=False, encoding="utf-8-sig")
print(out["source"].value_counts())
print(out["rating"].value_counts().sort_index())