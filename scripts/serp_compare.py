#!/usr/bin/env python3
"""Compare your page with the pages that rank top 3 for one business query (SXO / intent check).

Get the top URLs yourself (search in a private window, or the agent's web search tool). Do not scrape Google.

  python -X utf8 serp_compare.py --query "custom family christmas shirts" --mine https://shop.example/p/x \
      --rivals https://a.example/... https://b.example/... https://c.example/...
"""
import argparse, json, re, sys
import audit_seo_geo as A

PRICE = re.compile(r"[$€£₫]\s?\d|\d[\d.,]*\s?(usd|vnd|₫)(?!\w)", re.I)


def look(url):
    r = A.fetch(url, ua="Mozilla/5.0 (compatible; seo-geo-audit/1.0)")
    if r["status"] != 200:
        return {"url": url, "error": r["status"] or r["error"]}
    html = r["body"].decode("utf-8", "replace")
    p = A.Page(); p.feed(html)
    types = set()
    for b in p.ld:
        try:
            A.ld_types(json.loads(b), types)
        except ValueError:
            pass
    text = " ".join(p.words)
    kind = ("sản phẩm" if "Product" in types else "danh mục" if types & {"CollectionPage", "ItemList", "OfferCatalog"}
            else "bài viết" if types & {"Article", "BlogPosting", "NewsArticle", "HowTo"}
            else "sản phẩm" if re.search(r"/(product|products|p|san-pham)/[^/]+", url)
            else "danh mục" if re.search(r"/(shop|collections?|category|product-category|danh-muc)(/|$)", url) else "khác")
    return {"url": url, "kind": kind, "title": " ".join(p.title.split())[:90], "title_len": len(p.title.strip()),
            "words": len(p.words), "h1": p.h1, "q_heads": p.q_heads, "imgs": len(p.imgs), "links": len(p.links),
            "jsonld": sorted(types), "price_visible": bool(PRICE.search(text) or '"price"' in html),
            "faq": "FAQPage" in types, "reviews": bool(types & {"AggregateRating", "Review"})}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", required=True)
    ap.add_argument("--mine", required=True)
    ap.add_argument("--rivals", nargs="+", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    rows = [dict(look(a.mine), who="BẠN")] + [dict(look(u), who=f"top{i + 1}") for i, u in enumerate(a.rivals)]
    if a.out:
        json.dump({"query": a.query, "rows": rows}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"# SERP \"{a.query}\"\n\n| | Loại trang | Từ | Ảnh | H2/H3 câu hỏi | JSON-LD | Đánh giá | Giá | Title |\n|---|---|---:|---:|---:|---|---|---|---|")
    for r in rows:
        if "error" in r:
            print(f"| {r['who']} | lỗi {r['error']} | | | | | | | {r['url']} |"); continue
        print(f"| {r['who']} | {r['kind']} | {r['words']} | {r['imgs']} | {r['q_heads']} | {', '.join(r['jsonld'][:5])} | "
              f"{'có' if r['reviews'] else '—'} | {'có' if r['price_visible'] else '—'} | {r['title']} |")
    ok = [r for r in rows[1:] if "error" not in r]
    if ok and "error" not in rows[0]:
        kinds = {r["kind"] for r in ok}
        mine = rows[0]
        print("\n## Đọc nhanh\n")
        if mine["kind"] not in kinds:
            print(f"- ⚠️ Top 3 là {', '.join(sorted(kinds))}, trang bạn là {mine['kind']}: lệch ý định tìm kiếm, nên dùng loại trang khác cho truy vấn này.")
        med = sorted(r["words"] for r in ok)[len(ok) // 2]
        if mine["words"] < 0.5 * med:
            print(f"- Trang bạn {mine['words']} từ, đối thủ trung vị {med}: thiếu nội dung trả lời (không phải thiếu từ khoá).")
        if any(r["reviews"] for r in ok) and not mine["reviews"]:
            print("- Đối thủ có đánh giá/sao, bạn chưa có.")
        if any(r["faq"] or r["q_heads"] for r in ok) and not mine["q_heads"]:
            print("- Đối thủ trả lời câu hỏi ngay trên trang, bạn chưa có.")


if __name__ == "__main__":
    main()
