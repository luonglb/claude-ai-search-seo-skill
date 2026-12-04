#!/usr/bin/env python3
"""Check product pages for Google free listings (Merchant Center / Shopping tab) readiness via Product JSON-LD.

Google can build free listings from on-page structured data or a feed. This checks the on-page side.

  python -X utf8 merchant_check.py https://shop.example --sample 40 --out OUT_DIR/merchant.json
  python -X utf8 merchant_check.py https://shop.example --sample 0 --out OUT_DIR/merchant.json   # 0 = every product URL
"""
import argparse, collections, json, random, re, sys
import audit_seo_geo as A

REQUIRED = ["name", "image", "offers.price", "offers.priceCurrency", "offers.availability"]
STRONG = ["brand", "gtin|mpn|sku", "description", "offers.shippingDetails", "offers.hasMerchantReturnPolicy|hasMerchantReturnPolicy",
          "color|size|material|audience"]
SALE_FIELD = "offers.priceValidUntil"  # required only when the page shows a sale (strike-through / was-price / list price)
REVIEWS = "aggregateRating|review"     # only if real reviews exist; never counted as missing, never invent

products = A.ld_products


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
    ap.add_argument("--sample", type=int, default=40, help="số trang sản phẩm lấy mẫu, 0 là tất cả")
    ap.add_argument("--pattern", default=r"/(product|products|p|san-pham)/", help="regex nhận URL sản phẩm trong sitemap")
    ap.add_argument("--out", default="merchant.json")
    a = ap.parse_args()
    base = a.base.rstrip("/")
    urls = [u for u in A.sitemap_urls(base + "/sitemap.xml", errors=[]) if re.search(a.pattern, u)]
    if not urls:
        raise SystemExit("Không thấy URL sản phẩm trong sitemap. Đổi --pattern.")
    random.seed(1)
    pick = urls if a.sample <= 0 or a.sample >= len(urls) else random.sample(urls, a.sample)
    miss, pages, no_ld, noindex, failed, sale_pages, has_reviews = collections.Counter(), [], [], [], [], 0, 0
    for u in pick:
        r = A.fetch(u)
        if r["status"] != 200:
            failed.append(f"{u}: {r['status'] or r['error']}"); continue
        p = A.Page(); p.feed(r["body"].decode("utf-8", "replace"))
        if "noindex" in p.robots or "noindex" in r["headers"].get("x-robots-tag", "").lower():
            noindex.append(u)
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
        offs = A.offers_of(found[0]) or A.offers_of(prod)
        off = prod.get("offers")
        off = off[0] if isinstance(off, list) and off else off
        if isinstance(off, dict) and off.get("@type") == "AggregateOffer":
            m.append("AggregateOffer")  # fine for product snippets, not for merchant listings
        sale = A.sale_markup(p) + (["listPrice cao hơn giá bán"] if any(A.list_price_higher(o) for o in offs) else [])
        if sale:
            sale_pages += 1
            if not any(o.get("priceValidUntil") for o in offs):
                m.append(SALE_FIELD)
        has_reviews += has(prod, REVIEWS)
        miss.update(m)
        pages.append({"url": u, "missing": m, "sale_signals": sale, "noindex": u in noindex})
    checked = len(pick) - len(failed)
    n = len(pages)
    json.dump({"checked": checked, "of": len(urls), "failed": failed, "no_product_ld": no_ld, "noindex": noindex,
               "pages": pages, "missing": dict(miss), "sale_pages": sale_pages, "with_reviews": has_reviews},
              open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if checked == 0:
        print(f"LỖI: không kiểm được trang sản phẩm nào (chọn {len(pick)}/{len(urls)}, lỗi tải {len(failed)}). "
              "Kết quả trống KHÔNG có nghĩa là shop đủ trường. Xem --sample và kết nối.", file=sys.stderr)
        for e in failed[:10]:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(2)
    print(f"# Sẵn sàng cho Google Shopping (miễn phí)\n\nĐã kiểm {checked}/{len(urls)} trang sản phẩm. Không có Product JSON-LD: {len(no_ld)}."
          f" Không tải được: {len(failed)}.\n")
    for e in failed[:10]:
        print(f"⚠️ LỖI ĐO: {e}")
    if noindex:
        print(f"⚠️ {len(noindex)} trang sản phẩm đang noindex: Google không lấy các trang này cho Shopping miễn phí từ dữ liệu trên trang. "
              f"Bỏ noindex nếu muốn bán, hoặc bỏ khỏi sitemap/feed: {', '.join(noindex[:5])}\n")
    print("| Trường | Bắt buộc | Thiếu ở |\n|---|---|---:|")
    for f in REQUIRED + STRONG:
        print(f"| `{f}` | {'có' if f in REQUIRED else 'nên có'} | {miss.get(f, 0)}/{n} |")
    print(f"| `{SALE_FIELD}` | có khi đang sale (giá gạch, giá cũ, listPrice) | {miss.get(SALE_FIELD, 0)}/{sale_pages} trang đang sale |")
    print(f"| `{REVIEWS}` | chỉ khi có đánh giá thật, không chế | không tính là thiếu ({has_reviews}/{n} trang có) |")
    if miss.get("AggregateOffer"):
        print(f"| `offers` là AggregateOffer | cần Offer | {miss['AggregateOffer']}/{n} |")
        print("\n⚠️ AggregateOffer (khoảng giá) hợp kết quả có giá thường, nhưng Google Shopping miễn phí lấy từ trang cần `Offer` một giá,"
              " hoặc `ProductGroup` + `hasVariant` mỗi biến thể một `Offer`. Hoặc dùng feed sản phẩm (plugin Woo) thay cho dữ liệu trên trang.")
    print("\nThiếu trường bắt buộc = không lên tab Shopping. Thiếu `shippingDetails`/`hasMerchantReturnPolicy` = mất dòng phí ship và đổi trả trong kết quả.")
    print("Script chỉ đọc trang công khai, KHÔNG biết shop đã có Merchant Center/feed chưa. Trước khi khuyên đăng ký: tìm 'merchant', 'feed', 'g:id' trong file tiến độ dự án, rồi hỏi người dùng.")
    print("Đã có feed: dữ liệu trên trang vẫn cần khớp giá/còn hàng với feed (Google đối chiếu, lệch là sản phẩm bị từ chối).")
    if miss.get(SALE_FIELD):
        print("Giá gạch mà không có `priceValidUntil` (ngày hết sale) là dấu hiệu Trình bày sai: thêm ngày kết thúc thật, hoặc bỏ giá gạch.")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
