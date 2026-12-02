#!/usr/bin/env python3
"""Check product pages for Google free listings (Merchant Center / Shopping tab) readiness via Product JSON-LD.

Google can build free listings from on-page structured data or a feed. This checks the on-page side.

  python -X utf8 merchant_check.py https://shop.example --sample 40 --out OUT_DIR/merchant.json
"""
import argparse, collections, json, random, re
import audit_seo_geo as A

REQUIRED = ["name", "image", "offers.price", "offers.priceCurrency", "offers.availability"]
STRONG = ["brand", "gtin|mpn|sku", "description", "offers.shippingDetails", "offers.hasMerchantReturnPolicy|hasMerchantReturnPolicy",
          "aggregateRating|review", "offers.priceValidUntil", "color|size|material|audience"]


def products(node, out):
    if isinstance(node, list):
        for n in node:
            products(n, out)
    elif isinstance(node, dict):
        t = node.get("@type")
        if t == "Product" or (isinstance(t, list) and "Product" in t) or t == "ProductGroup":
            out.append(node)
        for v in node.values():
            if isinstance(v, (dict, list)):
                products(v, out)


def has(p, path):
    for alt in path.split("|"):
        cur = [p]
        for part in alt.split("."):
            nxt = []
            for c in cur:
                if isinstance(c, list):
                    c = c[0] if c else {}
                if isinstance(c, dict) and c.get(part) not in (None, "", []):
                    nxt.append(c[part])
            cur = nxt
        if cur:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("--sample", type=int, default=40)
    ap.add_argument("--pattern", default=r"/(product|products|p|san-pham)/", help="regex nhận URL sản phẩm trong sitemap")
    ap.add_argument("--out", default="merchant.json")
    a = ap.parse_args()
    base = a.base.rstrip("/")
    urls = [u for u in A.sitemap_urls(base + "/sitemap.xml", errors=[]) if re.search(a.pattern, u)]
    if not urls:
        raise SystemExit("Không thấy URL sản phẩm trong sitemap. Đổi --pattern.")
    random.seed(1)
    pick = random.sample(urls, min(a.sample, len(urls)))
    miss, pages, no_ld, failed = collections.Counter(), [], [], []
    for u in pick:
        r = A.fetch(u)
        if r["status"] != 200:  # an unreadable page is a measurement error, not "no Product JSON-LD"
            failed.append({"url": u, "status": r["status"] or r["error"]}); continue
        p = A.Page(); p.feed(r["body"].decode("utf-8", "replace"))
        found = []
        for b in p.ld:
            try:
                products(json.loads(b), found)
            except ValueError:
                pass
        if not found:
            no_ld.append(u); continue
        prod = found[0]
        if prod.get("@type") == "ProductGroup" and prod.get("hasVariant"):
            prod = {**prod, **(prod["hasVariant"][0] if isinstance(prod["hasVariant"], list) else prod["hasVariant"])}
        m = [f for f in REQUIRED + STRONG if not has(prod, f)]
        off = prod.get("offers")
        off = off[0] if isinstance(off, list) and off else off
        if isinstance(off, dict) and off.get("@type") == "AggregateOffer":
            m.append("AggregateOffer")  # fine for product snippets, not for merchant listings
        miss.update(m)
        pages.append({"url": u, "missing": m})
    n = len(pages)
    json.dump({"checked": len(pick), "of": len(urls), "fetch_failed": failed, "no_product_ld": no_ld, "pages": pages, "missing": dict(miss)},
              open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"# Sẵn sàng cho Google Shopping (miễn phí)\n\nĐã kiểm {len(pick)}/{len(urls)} trang sản phẩm. Không có Product JSON-LD: {len(no_ld)}.\n")
    if failed:
        print(f"⚠️ LỖI ĐO: {len(failed)} trang không tải được (vd {failed[0]['url']}: {failed[0]['status']}), không tính vào bảng.\n")
    print("| Trường | Bắt buộc | Thiếu ở |\n|---|---|---:|")
    for f in REQUIRED + STRONG:
        print(f"| `{f}` | {'có' if f in REQUIRED else 'nên có'} | {miss.get(f, 0)}/{n} |")
    if miss.get("AggregateOffer"):
        print(f"| `offers` là AggregateOffer | cần Offer | {miss['AggregateOffer']}/{n} |")
        print("\n⚠️ AggregateOffer (khoảng giá) hợp kết quả có giá thường, nhưng Google Shopping miễn phí lấy từ trang cần `Offer` một giá,"
              " hoặc `ProductGroup` + `hasVariant` mỗi biến thể một `Offer`. Hoặc dùng feed sản phẩm (plugin Woo) thay cho dữ liệu trên trang.")
    print("\nThiếu trường bắt buộc = không lên tab Shopping. Thiếu `shippingDetails`/`hasMerchantReturnPolicy` = mất dòng phí ship và đổi trả trong kết quả.")
    print("Script chỉ đọc trang công khai, KHÔNG biết shop đã có Merchant Center/feed chưa. Trước khi khuyên đăng ký: tìm 'merchant', 'feed', 'g:id' trong file tiến độ dự án, rồi hỏi người dùng.")
    print("Đã có feed: dữ liệu trên trang vẫn cần khớp giá/còn hàng với feed (Google đối chiếu, lệch là sản phẩm bị từ chối).")


if __name__ == "__main__":
    main()
