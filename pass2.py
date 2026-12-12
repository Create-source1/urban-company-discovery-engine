import os, sys, re, json, time
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
BATCH = 10
SENTIMENTS = {"negative", "positive", "suggestion"}
CATEGORIES = {"cleaning", "ac_appliance_repair", "salon_spa",
              "plumber_electric_carpentry", "instahelp", "native_product", "unclear"}
INSTA = re.compile(r"insta\s*-?\s*help", re.I)


def norm(s):
    return " ".join(str(s).split()).lower()


def load_themes(prompt):
    names = {}
    for line in prompt.splitlines():
        m = re.match(r"^(\d+)\.\s+(.*?):", line)
        if m:
            names[int(m.group(1))] = m.group(2).strip()
    return names


def clean_topic(t, full_text, names):
    """Check one topic from the model. Returns a dict for the output row."""
    try:
        theme = int(t.get("theme"))
    except (TypeError, ValueError):
        theme = -1
    sentiment = str(t.get("sentiment", "")).strip().lower()
    category = str(t.get("category", "")).strip().lower()
    quote = t.get("quote", "") or ""
    if category not in CATEGORIES:
        category = "unclear"
    # InstaHelp is set only if the item names it in words
    if category == "instahelp" and not INSTA.search(full_text):
        category = "unclear"
    found = "" if (theme == 0 and not quote) else (norm(quote) in norm(full_text))
    valid = theme in names and sentiment in SENTIMENTS
    return {"theme_no": theme, "theme": names.get(theme, "INVALID"),
            "sentiment": sentiment, "category": category,
            "quote": quote, "quote_found": found, "valid": valid}


def main():
    if len(sys.argv) < 2:
        print("Usage: pass2.py <csv file> [name for output] [text column]")
        sys.exit(1)
    path = sys.argv[1]
    tag = sys.argv[2] if len(sys.argv) > 2 else "run"
    text_col = sys.argv[3] if len(sys.argv) > 3 else None
    df = pd.read_csv(path, encoding="utf-8-sig")
    id_col = next((c for c in ("id", "ID", "Id") if c in df.columns), None)
    if text_col is None:
        text_col = next((c for c in ("Review_clean", "text", "Text", "Review",
                                     "review", "body", "Body", "content")
                         if c in df.columns), None)
    if id_col is None or text_col is None:
        print("Could not find the id or text column. Columns are:", list(df.columns))
        print("Run again with the text column name as the third argument.")
        sys.exit(1)


    # fill gaps from other text-like columns, and warn about any row with no text
    alt = [c for c in df.columns if c != text_col and any(k in c.lower() for k in ("text", "review", "body", "content"))]
    for c in alt:
        df[text_col] = df[text_col].where(df[text_col].notna() & (df[text_col].astype(str).str.strip() != ""), df[c])
    empty = df[df[text_col].isna() | (df[text_col].astype(str).str.strip() == "")]
    if len(empty):
        print("WARNING: dropped", len(empty), "rows with no text:", list(empty[id_col]))
    df = df.drop(empty.index).reset_index(drop=True)


    # resume: skip items already saved in an earlier run with the same name
    os.makedirs("data/out", exist_ok=True)
    old = pd.DataFrame()
    old_name = f"data/out/pass2_{tag}.csv"
    if os.path.exists(old_name):
        old = pd.read_csv(old_name, encoding="utf-8-sig")
        df = df[~df[id_col].isin(set(old["id"]))].reset_index(drop=True)
        print("Resuming:", old["id"].nunique(), "items already done,", len(df), "left")


    prompt = open("prompts/pass2.txt", encoding="utf-8").read()
    names = load_themes(prompt)
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    text_by_id = dict(zip(df[id_col], df[text_col]))
    month_by_id = dict(zip(df[id_col], df["month"])) if "month" in df.columns else {}

    rows, failed = [], []
    for start in range(0, len(df), BATCH):
        chunk = df.iloc[start:start + BATCH]
        payload = [{"id": r[id_col], "text": r[text_col]} for _, r in chunk.iterrows()]
        data = None
        for attempt in range(6):
            try:
                resp = client.models.generate_content(
                    model=MODEL,
                    contents=prompt + "\n\nITEMS:\n" + json.dumps(payload, ensure_ascii=False),
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json", temperature=0),
                )
                data = json.loads(resp.text)
                if not isinstance(data, list):
                    raise ValueError("not a list")
                break
            except Exception as e:
                print("batch", start, "attempt", attempt + 1, "failed:", str(e)[:120])
                data = None
                time.sleep(30 * (attempt + 1))
        if data is None:
            failed.extend(list(chunk[id_col]))
            continue
        for item in data:
            rid = item.get("id")
            if rid not in text_by_id:
                continue
            for t in (item.get("topics") or []):
                row = clean_topic(t, str(text_by_id[rid]), names)
                row.update({"id": rid, "source": str(rid).split("-")[0],
                            "month": month_by_id.get(rid, "")})
                rows.append(row)
        time.sleep(2)

    out = pd.DataFrame(rows)
    os.makedirs("data/out", exist_ok=True)
    name = f"data/out/pass2_{tag}.csv"
    cols = ["id", "source", "month", "theme_no", "theme", "sentiment",
            "category", "quote", "quote_found", "valid"]
    if len(out):
        out = out[cols]
        out = pd.concat([old, out], ignore_index=True)
    try:
        out.to_csv(name, index=False, encoding="utf-8-sig")
    except PermissionError:
        name = f"data/out/pass2_{tag}_{int(time.time())}.csv"
        out.to_csv(name, index=False, encoding="utf-8-sig")
        print("The usual file was open in another program, so I saved to", name)

    done = set(out["id"]) if len(out) else set()
    missing = [i for i in df[id_col] if i not in done]
    print("Items sent:", len(df), "| Items with output:", len(done),
          "| Topics:", len(out), "| Items in failed batches:", len(failed))
    print("Items with no output (rerun these):", len(missing))
    if len(out):
        print("Quotes not found in the item:", int((out["quote_found"] == False).sum()))
        print("Invalid theme or sentiment:", int((~out["valid"]).sum()))
        print("\nTopics per theme (raw counts, NOT weighted by month):")
        print(out.groupby(["theme_no", "theme"]).size().to_string())
    print("Saved to", name)


if __name__ == "__main__":
    main()