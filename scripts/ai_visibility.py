#!/usr/bin/env python3
"""Track whether AI answers mention or cite your brand, week after week (GEO share of voice).

Free path:
- Gemini API free tier with Google Search grounding (GEMINI_API_KEY from aistudio.google.com) answers each
  question and returns the web sources it used. The script counts brand mentions and your domain in sources.
- ChatGPT / Perplexity / Google AI Overview: no free API. `--manual` writes a CSV for a person to fill
  by asking each question in their own logged-in app. Do not automate those apps (their terms forbid it).

  python -X utf8 ai_visibility.py --questions q.txt --brand "Acme,Acme Shop" --domain example.com --out OUT_DIR
  python -X utf8 ai_visibility.py --questions q.txt --brand ... --domain ... --manual --out OUT_DIR
  python -X utf8 ai_visibility.py --report --out OUT_DIR          # trend from history.jsonl (+ filled manual CSVs)
"""
import argparse, csv, datetime as dt, glob, json, os, pathlib, re, sys, time
import _lib


def ask_gemini(q, model, key):
    code, j = _lib.http_json(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                             {"contents": [{"parts": [{"text": q}]}], "tools": [{"google_search": {}}]},
                             {"x-goog-api-key": key}, timeout=120)
    if code != 200:
        return None, [], f"HTTP {code}: {str(j)[:200]}"
    c = (j.get("candidates") or [{}])[0]
    text = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []))
    gm = c.get("groundingMetadata", {})
    src = [{"title": ch.get("web", {}).get("title", ""), "uri": ch.get("web", {}).get("uri", "")} for ch in gm.get("groundingChunks", [])]
    return text, src, None


def score(text, sources, brands, domain):
    t = (text or "").lower()
    mentioned = any(b.lower() in t for b in brands)
    # Grounding URIs are redirect links; the title usually carries the domain.
    cited = any(domain.lower() in (s["title"] + s["uri"]).lower() for s in sources)
    others = sorted({s["title"] for s in sources if s["title"] and domain.lower() not in s["title"].lower()})[:8]
    return mentioned, cited, others


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", help="file .txt, mỗi dòng 1 câu hỏi khách thật sẽ hỏi AI")
    ap.add_argument("--brand", help="tên thương hiệu, cách nhau bằng dấu phẩy")
    ap.add_argument("--domain")
    ap.add_argument("--model", default="gemini-2.5-flash")
    ap.add_argument("--manual", action="store_true", help="tạo CSV để người tự hỏi ChatGPT/Perplexity/AI Overview")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--out", required=True, help="thư mục lưu lịch sử (ngoài repo)")
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    hist = out / "history.jsonl"
    today = str(dt.date.today())

    if a.report:
        runs = {}
        if hist.is_file():
            for line in hist.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                k = (r["date"], r["engine"])
                runs.setdefault(k, []).append(r)
        for f in glob.glob(str(out / "manual-*.csv")):
            for r in csv.DictReader(open(f, encoding="utf-8-sig")):
                for eng in ("chatgpt", "perplexity", "ai_overview"):
                    v = (r.get(eng) or "").strip().lower()
                    if v in ("0", "1", "2"):
                        runs.setdefault((r["date"], eng), []).append({"mentioned": v in ("1", "2"), "cited": v == "2"})
        print("| Ngày | Công cụ | Câu hỏi | Được nhắc | Được trích nguồn |\n|---|---|---:|---:|---:|")
        for (d, e), rs in sorted(runs.items()):
            n = len(rs)
            print(f"| {d} | {e} | {n} | {sum(r['mentioned'] for r in rs)}/{n} | {sum(r['cited'] for r in rs)}/{n} |")
        return

    if not (a.questions and a.brand and a.domain):
        sys.exit("Cần --questions, --brand, --domain")
    qs = [q.strip() for q in open(a.questions, encoding="utf-8") if q.strip() and not q.startswith("#")]
    brands = [b.strip() for b in a.brand.split(",") if b.strip()]

    if a.manual:
        f = out / f"manual-{today}.csv"
        with open(f, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["date", "question", "chatgpt", "perplexity", "ai_overview", "ghi_chu"])
            for q in qs:
                w.writerow([today, q, "", "", "", ""])
        print(f"Đã tạo {f}. Mỗi ô điền 0 = không nhắc, 1 = có nhắc tên, 2 = có link/nguồn tới {a.domain}. Hỏi trong cửa sổ ẩn danh, không đăng nhập nếu được.")
        return

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("Chưa có GEMINI_API_KEY (miễn phí ở aistudio.google.com). Hoặc dùng --manual.")
    rows = []
    with open(hist, "a", encoding="utf-8") as h:
        for i, q in enumerate(qs):
            text, src, err = ask_gemini(q, a.model, key)
            if err:
                print(f"- lỗi \"{q}\": {err}")
                if "429" in err:
                    time.sleep(30)
                continue
            m, c, others = score(text, src, brands, a.domain)
            r = {"date": today, "engine": f"gemini:{a.model}", "question": q, "mentioned": m, "cited": c, "other_sources": others}
            h.write(json.dumps(r, ensure_ascii=False) + "\n")
            rows.append(r)
            time.sleep(4)  # free tier: stay under the per-minute limit
    n = len(rows) or 1
    print(f"# Hiện diện trên AI ({today}, gemini {a.model} + Google Search)\n")
    print(f"- Được nhắc tên: {sum(r['mentioned'] for r in rows)}/{len(rows)}\n- Được trích nguồn {a.domain}: {sum(r['cited'] for r in rows)}/{len(rows)}\n")
    print("| Câu hỏi | Nhắc | Trích | Nguồn AI dùng thay vì bạn |\n|---|---|---|---|")
    for r in rows:
        print(f"| {r['question']} | {'✅' if r['mentioned'] else '—'} | {'✅' if r['cited'] else '—'} | {', '.join(r['other_sources'][:4])} |")
    print(f"\nLịch sử: {hist}. Cột cuối là trang AI đang tin: học cấu trúc của họ, và tìm cách được nhắc trên chính các trang đó.")


if __name__ == "__main__":
    main()
