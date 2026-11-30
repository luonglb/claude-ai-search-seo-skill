#!/usr/bin/env python3
"""Search Console (+ optional GA4 / revenue) insights: CTR gaps, striking-distance queries,
keyword-to-page map, cannibalisation, title rewrite candidates, money-weighted priority.

Data from the API (needs GOOGLE_OAUTH_CLIENT, see data-sources.md) or from a CSV with columns
query,page,clicks,impressions,ctr,position (ctr as 0.05 or 5%).

  python -X utf8 gsc_insights.py --site sc-domain:example.com --days 90 --out OUT_DIR/gsc.json
  python -X utf8 gsc_insights.py --csv pairs.csv --revenue-csv ga4.csv --out OUT_DIR/gsc.json
"""
import argparse, collections, csv, datetime as dt, json, re, sys
import _lib

# Rough organic CTR by position (web results, 2024-2025 public studies). Only used to rank gaps, not as truth.
BENCH = {1: .28, 2: .15, 3: .10, 4: .07, 5: .05, 6: .04, 7: .03, 8: .025, 9: .02, 10: .018}


def expected_ctr(pos):
    return BENCH.get(max(1, round(pos)), .01)


def read_csv(path):
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            r = {k.strip().lower(): (v or "").strip() for k, v in r.items()}
            ctr = r.get("ctr", "0").replace("%", "")
            rows.append({"query": r.get("query") or r.get("top queries", ""), "page": r.get("page") or r.get("top pages", ""),
                         "clicks": float(r.get("clicks") or 0), "impressions": float(r.get("impressions") or 0),
                         "ctr": float(ctr or 0) / (100 if "%" in r.get("ctr", "") or float(ctr or 0) > 1 else 1),
                         "position": float(r.get("position") or 0)})
    return rows


def read_revenue(path):
    out = {}
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            r = {k.strip().lower(): (v or "0").replace(",", "").strip() for k, v in r.items()}
            page = r.get("page") or r.get("landing page") or r.get("landingpage") or ""
            out[page] = {"sessions": float(r.get("sessions") or 0), "revenue": float(r.get("revenue") or r.get("total revenue") or 0)}
    return out


def path_of(u):
    m = re.match(r"https?://[^/]+(/[^?#]*)?", u)
    return (m.group(1) or "/") if m else u


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", help="sc-domain:example.com hoặc https://example.com/")
    ap.add_argument("--csv", help="CSV query,page,clicks,impressions,ctr,position thay cho API")
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--ga4", help="GA4 property id (số) để lấy sessions + doanh thu theo landing page")
    ap.add_argument("--revenue-csv", help="CSV page,sessions,revenue (GA4 hoặc Woo xuất ra)")
    ap.add_argument("--min-impr", type=int, default=100)
    ap.add_argument("--fetch-titles", type=int, default=15, help="số trang lấy title hiện tại để so với truy vấn")
    ap.add_argument("--out", default="gsc-insights.json")
    a = ap.parse_args()

    end = dt.date.today() - dt.timedelta(days=3)
    start = end - dt.timedelta(days=a.days)
    if a.csv:
        rows, src = read_csv(a.csv), f"CSV {a.csv}"
    elif a.site:
        rows, src = _lib.gsc_query(a.site, str(start), str(end), ["query", "page"]), f"Search Console API {a.site} {start}..{end}"
    else:
        sys.exit("Cần --site hoặc --csv")
    rows = [r for r in rows if r["query"] and r["page"]]
    if not rows:
        sys.exit("Không có dòng dữ liệu nào (site mới, hoặc sai tên property).")

    money = {}
    if a.ga4:
        money = {path_of(k): v for k, v in _lib.ga4_landing(a.ga4, str(start), str(end)).items()}
    elif a.revenue_csv:
        money = {path_of(k): v for k, v in read_revenue(a.revenue_csv).items()}
    tot_s = sum(v["sessions"] for v in money.values()) or 0
    tot_r = sum(v["revenue"] for v in money.values()) or 0
    site_rps = tot_r / tot_s if tot_s else 0

    pages = collections.defaultdict(lambda: {"clicks": 0, "impressions": 0, "pos_w": 0, "queries": []})
    by_query = collections.defaultdict(list)
    for r in rows:
        p = pages[r["page"]]
        p["clicks"] += r["clicks"]; p["impressions"] += r["impressions"]; p["pos_w"] += r["position"] * r["impressions"]
        p["queries"].append(r)
        by_query[r["query"]].append(r)

    # 1. CTR gap per page (clicks we would get at benchmark CTR for our position).
    gaps = []
    for url, p in pages.items():
        if p["impressions"] < a.min_impr:
            continue
        pos = p["pos_w"] / p["impressions"]
        ctr = p["clicks"] / p["impressions"]
        exp = expected_ctr(pos)
        if ctr < 0.6 * exp:
            lost = p["impressions"] * (exp - ctr)
            m = money.get(path_of(url), {})
            rps = (m["revenue"] / m["sessions"]) if m.get("sessions") else site_rps
            top = sorted(p["queries"], key=lambda r: -r["impressions"])[:5]
            gaps.append({"page": url, "impressions": int(p["impressions"]), "clicks": int(p["clicks"]), "ctr": round(ctr, 4),
                         "position": round(pos, 1), "expected_ctr": exp, "lost_clicks": round(lost), "money_per_click": round(rps, 3),
                         "lost_money": round(lost * rps, 2), "top_queries": [q["query"] for q in top]})
    gaps.sort(key=lambda g: (-g["lost_money"], -g["lost_clicks"]))

    # 2. Striking distance: position 4-20 with real demand.
    striking = sorted([r for r in rows if 4 <= r["position"] <= 20 and r["impressions"] >= a.min_impr / 2],
                      key=lambda r: -r["impressions"])[:50]

    # 3. Keyword map + cannibalisation (same query, 2+ pages each holding >=20% of impressions).
    kmap = {url: [q["query"] for q in sorted(p["queries"], key=lambda r: -r["impressions"])[:5]] for url, p in pages.items()}
    cannibal = []
    for q, rs in by_query.items():
        tot = sum(r["impressions"] for r in rs)
        big = [r for r in rs if tot and r["impressions"] / tot >= .2]
        if tot >= a.min_impr / 2 and len(big) >= 2:
            cannibal.append({"query": q, "impressions": int(tot),
                             "pages": [{"page": r["page"], "share": round(r["impressions"] / tot, 2), "position": round(r["position"], 1)} for r in big]})
    cannibal.sort(key=lambda c: -c["impressions"])

    # 4. Title rewrite candidates: top CTR-gap pages whose title misses the main query words.
    titles = []
    try:
        import audit_seo_geo as A
        for g in gaps[:a.fetch_titles]:
            r = A.fetch(g["page"])
            p = A.Page(); p.feed(r["body"].decode("utf-8", "replace"))
            t = " ".join(p.title.split())
            q = g["top_queries"][0] if g["top_queries"] else ""
            words = [w for w in re.findall(r"\w+", q.lower()) if len(w) > 2]
            miss = [w for w in words if w not in t.lower()]
            titles.append({"page": g["page"], "title": t, "title_len": len(t), "main_query": q, "missing_words": miss})
    except Exception as e:
        titles.append({"error": f"không lấy được title: {e}"})

    out = {"source": src, "money_source": "GA4" if a.ga4 else (a.revenue_csv or None), "rows": len(rows), "pages": len(pages),
           "ctr_gaps": gaps[:50], "striking_distance": striking, "cannibalisation": cannibal[:30], "keyword_map": kmap,
           "title_candidates": titles}
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"# Search Console insights\n\nNguồn: {src}. {len(rows)} cặp truy vấn-trang, {len(pages)} trang."
          + (f" Tiền: {out['money_source']}." if money else " Chưa nối doanh thu: xếp theo lượt nhấp."))
    print("\n## Trang hiện nhiều mà ít người bấm (sửa title/description trước)\n\n| Trang | Hiển thị | CTR | Vị trí | CTR chuẩn | Nhấp mất | Tiền mất | Truy vấn chính |\n|---|---:|---:|---:|---:|---:|---:|---|")
    for g in gaps[:15]:
        print(f"| {g['page']} | {g['impressions']} | {g['ctr']:.1%} | {g['position']} | {g['expected_ctr']:.0%} | {g['lost_clicks']} | {g['lost_money'] or '-'} | {', '.join(g['top_queries'][:2])} |")
    print("\n## Gần top (vị trí 4-20): đẩy bằng nội dung + liên kết nội bộ\n")
    for r in striking[:15]:
        print(f"- \"{r['query']}\" vị trí {r['position']:.1f}, {int(r['impressions'])} hiển thị: {r['page']}")
    print(f"\n## Ăn thịt từ khoá (2+ trang chia hiển thị): {len(cannibal)}\n")
    for c in cannibal[:10]:
        print(f"- \"{c['query']}\" ({c['impressions']}): " + "; ".join(f"{p['page']} {p['share']:.0%} vị trí {p['position']}" for p in c["pages"]))
    print("\n## Title nên viết lại\n")
    for t in titles:
        if "error" in t:
            print("- " + t["error"]); continue
        print(f"- {t['page']} ({t['title_len']} ký tự) truy vấn chính \"{t['main_query']}\" thiếu: {', '.join(t['missing_words']) or 'không'}")
    print(f"\nChi tiết + bản đồ từ khoá từng trang: {a.out}")


if __name__ == "__main__":
    main()
