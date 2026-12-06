import os, sys, json, time
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else None
BATCH = 10

df = pd.read_csv("data/clean/sample_A_themes.csv")
for c in ("id", "Review_clean"):
    if c not in df.columns:
        print("Missing column", c, "- columns are:", list(df.columns))
        sys.exit(1)
if LIMIT:
    df = df.head(LIMIT)

prompt = open("prompts/pass1.txt", encoding="utf-8").read()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

def norm(s):
    return " ".join(str(s).split()).lower()

text_by_id = dict(zip(df["id"], df["Review_clean"]))
rows, failed = [], []

for start in range(0, len(df), BATCH):
    chunk = df.iloc[start:start + BATCH]
    payload = [{"id": r["id"], "text": r["Review_clean"]} for _, r in chunk.iterrows()]
    data = None
    for attempt in range(3):
        try:
            resp = client.models.generate_content(
                model=MODEL,
                contents=prompt + "\n\nREVIEWS:\n" + json.dumps(payload, ensure_ascii=False),
                config=types.GenerateContentConfig(
                    response_mime_type="application/json", temperature=0),
            )
            data = json.loads(resp.text)
            break
        except Exception as e:
            print("batch", start, "attempt", attempt + 1, "failed:", str(e)[:120])
            time.sleep(20)
    if data is None:
        failed.extend(list(chunk["id"]))
        continue
    for item in data:
        rid = item.get("id")
        if rid not in text_by_id:
            continue
        topics = item.get("topics") or []
        if not topics:
            rows.append({"id": rid, "label": "(nothing specific)", "quote": "", "quote_found": ""})
        for t in topics:
            q = t.get("quote", "")
            rows.append({"id": rid, "label": t.get("label", ""), "quote": q,
                         "quote_found": norm(q) in norm(text_by_id[rid])})
    time.sleep(2)

os.makedirs("data/out", exist_ok=True)
out = pd.DataFrame(rows)
name = "data/out/pass1_test.csv" if LIMIT else "data/out/pass1_full.csv"
out.to_csv(name, index=False, encoding="utf-8-sig")

print("Reviews sent:", len(df), "| Rows returned:", len(out), "| Batches failed:", len(failed))
if len(out):
    print("Quotes not found in the review:", int((out["quote_found"] == False).sum()))
    for _, r in out.head(30).iterrows():
        print(r["id"], "|", r["label"], "|", r["quote_found"], "|", str(r["quote"])[:60])
print("Saved to", name)