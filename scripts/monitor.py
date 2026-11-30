#!/usr/bin/env python3
"""Regression guard: run after every deploy and weekly. Compares key pages with a saved baseline and
alerts (Telegram, optional) when something that loses traffic appears: non-200, noindex, canonical moved,
title or JSON-LD lost, robots.txt blocking Googlebot, sitemap shrinking.

  python -X utf8 monitor.py https://example.com --state OUT_DIR/monitor --urls key-urls.txt   # first run = baseline
  python -X utf8 monitor.py https://example.com --state OUT_DIR/monitor                        # later runs compare
  python -X utf8 monitor.py https://example.com --state OUT_DIR/monitor --accept               # accept current as new baseline

Exit code 2 when a regression is found (usable in CI). Telegram: set SEO_TELEGRAM_BOT_TOKEN and SEO_TELEGRAM_CHAT_ID.
"""
import argparse, concurrent.futures as cf, datetime as dt, json, pathlib, random, sys, urllib.robotparser
import audit_seo_geo as A
import _lib


def snapshot(base, urls):
    sm_err = []
    sm = A.sitemap_urls(base + "/sitemap.xml", errors=sm_err)
    rb = A.fetch(base + "/robots.txt")
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(rb["body"].decode("utf-8", "replace").splitlines() if rb["status"] == 200 else [])
    pages = {}
    with cf.ThreadPoolExecutor(6) as ex:
        for d, _ in ex.map(A.audit_page, urls):
            pages[d["url"]] = {"status": d["status"], "noindex": d.get("noindex"), "canonical": d.get("canonical"),
                               "title": d.get("title"), "jsonld": d.get("jsonld"), "words": d.get("words")}
    return {"time": dt.datetime.now().isoformat(timespec="minutes"), "sitemap_count": len(sm), "sitemap_errors": sm_err,
            "robots_status": rb["status"], "googlebot_home": rp.can_fetch("Googlebot", base + "/"),
            "bingbot_home": rp.can_fetch("Bingbot", base + "/"), "pages": pages}


def compare(old, new):
    bad, warn = [], []
    if new["robots_status"] not in (200, 404):
        bad.append(f"robots.txt trả {new['robots_status']}")
    for b in ("googlebot_home", "bingbot_home"):
        if old.get(b) and not new.get(b):
            bad.append(f"robots.txt giờ CHẶN {b.split('_')[0]}")
    if old["sitemap_count"] and new["sitemap_count"] < 0.9 * old["sitemap_count"]:
        bad.append(f"sitemap giảm {old['sitemap_count']} → {new['sitemap_count']} URL")
    if new["sitemap_errors"]:
        bad.append("sitemap lỗi: " + "; ".join(new["sitemap_errors"][:2]))
    for u, o in old["pages"].items():
        n = new["pages"].get(u)
        if not n:
            continue
        if o["status"] == 200 and n["status"] != 200:
            bad.append(f"{u} trả {n['status']}")
            continue
        if not o["noindex"] and n["noindex"]:
            bad.append(f"{u} bị thêm noindex")
        if o["canonical"] and n["canonical"] != o["canonical"]:
            bad.append(f"{u} canonical đổi {o['canonical']} → {n['canonical']}")
        if o["title"] and not n["title"]:
            bad.append(f"{u} mất title")
        lost = set(o["jsonld"] or []) - set(n["jsonld"] or [])
        if lost:
            warn.append(f"{u} mất JSON-LD {', '.join(sorted(lost))}")
        if o["words"] and n["words"] is not None and n["words"] < 0.5 * o["words"]:
            warn.append(f"{u} nội dung HTML giảm {o['words']} → {n['words']} từ (JS hỏng?)")
        if o["title"] and n["title"] and o["title"] != n["title"]:
            warn.append(f"{u} title đổi")
    return bad, warn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("--state", required=True, help="thư mục lưu baseline (ngoài repo)")
    ap.add_argument("--urls", help="file URL trang chiến lược, mỗi dòng 1 URL; không có thì lấy 40 URL từ sitemap")
    ap.add_argument("--accept", action="store_true")
    a = ap.parse_args()
    base = a.base.rstrip("/")
    st = pathlib.Path(a.state); st.mkdir(parents=True, exist_ok=True)
    bf = st / "baseline.json"
    old = json.loads(bf.read_text(encoding="utf-8")) if bf.is_file() else None
    if old:
        urls = list(old["pages"])
    elif a.urls:
        urls = [x.strip() for x in open(a.urls, encoding="utf-8") if x.strip().startswith("http")]
    else:
        sm = A.sitemap_urls(base + "/sitemap.xml", errors=[])
        random.seed(7)
        urls = [base + "/"] + random.sample(sm, min(39, len(sm)))
    new = snapshot(base, urls)
    (st / "last.json").write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
    if not old or a.accept:
        bf.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Đã lưu baseline {len(urls)} URL vào {bf}.")
        return
    bad, warn = compare(old, new)
    print(f"# Gác SEO {base} {new['time']}\n\nSo với baseline {old['time']}, {len(urls)} URL.\n")
    for x in bad:
        print(f"- 🔴 {x}")
    for x in warn:
        print(f"- 🟡 {x}")
    if not bad and not warn:
        print("- ✅ Không có gì xấu đi.")
    if bad:
        sent = _lib.telegram(f"🔴 SEO {base}: {len(bad)} lỗi mới\n" + "\n".join(bad[:15]))
        print(f"\nTelegram: {'đã gửi' if sent else 'chưa cấu hình (SEO_TELEGRAM_BOT_TOKEN, SEO_TELEGRAM_CHAT_ID)'}")
        sys.exit(2)
    print("\nThay đổi là cố ý thì chạy lại với --accept để cập nhật baseline.")


if __name__ == "__main__":
    main()
