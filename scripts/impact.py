#!/usr/bin/env python3
"""Did the fix work? Before/after with a control group, from Search Console daily data.

changes.csv: date,url,change   (one row per changed page; same date for a batch)
Compares N days before vs N days after the change date for changed pages, and for all other pages
(the control). Effect = change in treated minus change in control (difference-in-differences).
Wait at least 4 weeks after the change; Google takes time to recrawl.

  python -X utf8 impact.py --site sc-domain:example.com --changes changes.csv --days 28
"""
import argparse, collections, csv, datetime as dt, sys
import _lib


def agg(rows):
    c = sum(r["clicks"] for r in rows); i = sum(r["impressions"] for r in rows)
    p = sum(r["position"] * r["impressions"] for r in rows) / i if i else 0
    return {"clicks": c, "impressions": i, "ctr": c / i if i else 0, "position": p}


def pct(a, b):
    return (b - a) / a if a else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True)
    ap.add_argument("--changes", required=True)
    ap.add_argument("--days", type=int, default=28)
    a = ap.parse_args()
    groups = collections.defaultdict(set)
    rd = csv.DictReader(open(a.changes, encoding="utf-8-sig"))
    if not {"date", "url"} <= set(rd.fieldnames or []):
        sys.exit("changes.csv cần cột date,url,change (date dạng 2026-11-30)")
    for r in rd:
        groups[r["date"].strip()].add(r["url"].strip())
    last_data = dt.date.today() - dt.timedelta(days=3)
    for day, urls in sorted(groups.items()):
        d0 = dt.date.fromisoformat(day)
        n = min(a.days, (last_data - d0).days)
        if n < 7:
            print(f"## {day}: mới {max(n, 0)} ngày dữ liệu sau thay đổi, chờ ít nhất 7 (nên 28).\n"); continue
        b = _lib.gsc_query(a.site, str(d0 - dt.timedelta(days=n)), str(d0 - dt.timedelta(days=1)), ["page"])
        f = _lib.gsc_query(a.site, str(d0 + dt.timedelta(days=1)), str(d0 + dt.timedelta(days=n)), ["page"])
        T = (agg([r for r in b if r["page"] in urls]), agg([r for r in f if r["page"] in urls]))
        C = (agg([r for r in b if r["page"] not in urls]), agg([r for r in f if r["page"] not in urls]))
        print(f"## Thay đổi {day}: {len(urls)} trang, {n} ngày trước/sau\n")
        print("| Nhóm | Nhấp trước → sau | Hiển thị | CTR | Vị trí |\n|---|---|---|---|---|")
        for name, (x, y) in (("Đã sửa", T), ("Đối chứng", C)):
            print(f"| {name} | {x['clicks']:.0f} → {y['clicks']:.0f} ({pct(x['clicks'], y['clicks']):+.0%}) | "
                  f"{x['impressions']:.0f} → {y['impressions']:.0f} ({pct(x['impressions'], y['impressions']):+.0%}) | "
                  f"{x['ctr']:.2%} → {y['ctr']:.2%} | {x['position']:.1f} → {y['position']:.1f} |")
        eff = pct(T[0]["clicks"], T[1]["clicks"]) - pct(C[0]["clicks"], C[1]["clicks"])
        small = T[0]["clicks"] + T[1]["clicks"] < 100
        print(f"\nTác động ước tính lên lượt nhấp: {eff:+.0%} so với đối chứng"
              + (" — ⚠️ dưới 100 lượt nhấp, chưa đủ để kết luận." if small else "") + "\n")


if __name__ == "__main__":
    main()
