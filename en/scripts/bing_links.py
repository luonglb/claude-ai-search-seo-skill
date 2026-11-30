#!/usr/bin/env python3
"""Backlinks from Bing Webmaster Tools (free). Which of your pages get links from other sites, and how many.

Needs BING_WMT_API_KEY (Bing Webmaster > Settings > API access). The site must be verified there
(importing from Google Search Console takes one click).

  python -X utf8 bing_links.py https://example.com/
"""
import argparse, os, sys, urllib.parse
import _lib


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site", help="URL site đã xác minh trong Bing Webmaster, vd https://example.com/")
    ap.add_argument("--detail", type=int, default=5, help="số trang lấy danh sách nguồn link chi tiết")
    a = ap.parse_args()
    key = os.environ.get("BING_WMT_API_KEY")
    if not key:
        sys.exit("Chưa có BING_WMT_API_KEY. Xem data-sources.md mục Bing.")
    api = "https://ssl.bing.com/webmaster/api.svc/json/"
    links, page = [], 0
    while True:
        code, j = _lib.http_json(api + "GetLinkCounts?" + urllib.parse.urlencode({"siteUrl": a.site, "page": page, "apikey": key}))
        if code != 200:
            sys.exit(f"Bing trả HTTP {code}: {str(j)[:200]}")
        d = j.get("d", {})
        links += d.get("Links", [])
        page += 1
        if page >= d.get("TotalPages", 1):
            break
    links.sort(key=lambda x: -x.get("Count", 0))
    total = sum(x.get("Count", 0) for x in links)
    print(f"# Backlink theo Bing ({a.site})\n\n{len(links)} trang có link từ ngoài, tổng {total} link.\n\n| Trang | Số link |\n|---|---:|")
    for x in links[:30]:
        print(f"| {x.get('Url')} | {x.get('Count')} |")
    for x in links[:a.detail]:
        code, j = _lib.http_json(api + "GetUrlLinks?" + urllib.parse.urlencode({"siteUrl": a.site, "link": x["Url"], "page": 0, "apikey": key}))
        if code == 200:
            src = j.get("d", {}).get("Details", [])[:8]
            print(f"\n**{x['Url']}** nhận link từ: " + ", ".join(s.get("Url", "") for s in src))
    print("\nKhông dọn 'link độc', không disavow. Dùng danh sách này để biết loại trang nào được người khác dẫn tới, rồi làm thêm loại đó.")


if __name__ == "__main__":
    main()
