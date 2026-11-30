#!/usr/bin/env python3
"""Real-user speed (Chrome UX Report field data) via the free PageSpeed Insights API.

Without a key the shared quota is often exhausted (HTTP 429, seen 30/11/2026): set GOOGLE_API_KEY (free, Google Cloud). Field data exists only
when the page or origin has enough Chrome traffic; otherwise it says so instead of reporting zero.

  python -X utf8 field_speed.py https://example.com/ https://example.com/product/x
"""
import argparse, os, urllib.parse
import _lib

M = [("LARGEST_CONTENTFUL_PAINT_MS", "LCP", 2500, "ms"), ("INTERACTION_TO_NEXT_PAINT", "INP", 200, "ms"),
     ("CUMULATIVE_LAYOUT_SHIFT_SCORE", "CLS", 10, "/100"), ("EXPERIMENTAL_TIME_TO_FIRST_BYTE", "TTFB", 800, "ms")]


def fmt(block):
    if not block or not block.get("metrics"):
        return "không đủ dữ liệu người dùng thật"
    out = []
    for k, name, good, unit in M:
        m = block["metrics"].get(k)
        if m:
            v = m["percentile"]
            shown = f"{v / 100:.2f}" if name == "CLS" else f"{v} ms"
            out.append(f"{name} {shown} {'✅' if v <= good else '⚠️'}")
    return f"{block.get('overall_category', '?')}: " + ", ".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--strategy", default="mobile", choices=["mobile", "desktop"])
    a = ap.parse_args()
    key = os.environ.get("GOOGLE_API_KEY")
    print(f"# Tốc độ người dùng thật (CrUX 28 ngày, {a.strategy})\n")
    for u in a.urls:
        q = {"url": u, "strategy": a.strategy, "category": "performance"}
        if key:
            q["key"] = key
        code, j = _lib.http_json("https://www.googleapis.com/pagespeedonline/v5/runPagespeed?" + urllib.parse.urlencode(q), timeout=120)
        if code != 200:
            print(f"- {u}: lỗi HTTP {code} {str(j)[:150]}" + (" (hết lượt không key: đặt GOOGLE_API_KEY)" if code == 429 else ""))
            continue
        lab = j.get("lighthouseResult", {}).get("categories", {}).get("performance", {}).get("score")
        print(f"- **{u}**\n  - Trang này: {fmt(j.get('loadingExperience'))}\n  - Cả tên miền: {fmt(j.get('originLoadingExperience'))}"
              f"\n  - Điểm phòng thí nghiệm (máy Google): {round(lab * 100) if lab is not None else '?'}")
    print("\nNgưỡng tốt (p75): LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1. Đây là số Google dùng xếp hạng, ưu tiên hơn Lighthouse trên máy mình.")


if __name__ == "__main__":
    main()
