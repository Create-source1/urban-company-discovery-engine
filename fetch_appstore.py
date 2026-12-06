import json, time, urllib.request
import pandas as pd

APP = "1032480595"
rows = []

def g(e, k):
    v = e.get(k, {})
    return v.get("label") if isinstance(v, dict) else None

for p in range(1, 11):
    url = f"https://itunes.apple.com/in/rss/customerreviews/page={p}/sortby=mostrecent/id={APP}/json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
    except Exception as ex:
        print("page", p, "error:", ex)
        continue
    entries = data.get("feed", {}).get("entry", [])
    if isinstance(entries, dict):
        entries = [entries]
    n = 0
    for e in entries:
        if "im:rating" not in e:
            continue
        rows.append({
            "apple_id": g(e, "id"),
            "Rating": int(g(e, "im:rating")),
            "Date": g(e, "updated"),
            "Title": g(e, "title"),
            "Review": g(e, "content"),
            "Version": g(e, "im:version"),
        })
        n += 1
    print("page", p, "reviews:", n)
    time.sleep(1)

df = pd.DataFrame(rows).drop_duplicates(subset="apple_id")
df["Date"] = pd.to_datetime(df["Date"], utc=True).dt.tz_localize(None)
df = df.sort_values("Date").reset_index(drop=True)
df["Review"] = df["Review"].fillna("").astype(str).astype(object)

for tag, pat in {
    "[PHONE]": r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)",
    "[EMAIL]": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "[LINK]": r"https?://\S+|www\.\S+",
}.items():
    print(tag, "reviews affected:", int(df["Review"].str.contains(pat, regex=True).sum()))
    df["Review"] = df["Review"].str.replace(pat, tag, regex=True)

df.insert(0, "id", ["AS-%04d" % (i + 1) for i in df.index])
df["month"] = df["Date"].dt.strftime("%Y-%m")
df = df.rename(columns={"Review": "Review_clean"}).drop(columns=["apple_id"])
df.to_csv("data/clean/appstore_in.csv", index=False, encoding="utf-8-sig")

print("\nTOTAL:", len(df))
print("DATE RANGE:", df["Date"].min(), "to", df["Date"].max())
print("From 2025-01-01:", int((df["Date"] >= "2025-01-01").sum()))
print("RATING SHARE % (1 to 5):", (df["Rating"].value_counts(normalize=True).sort_index() * 100).round(1).tolist())
print("REVIEWS PER MONTH:")
print(df["month"].value_counts().sort_index().to_string())