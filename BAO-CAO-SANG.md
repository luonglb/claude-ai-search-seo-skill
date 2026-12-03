# Báo cáo sáng: kiểm skill seo-geo-audit v3.3 trên macOS

Ngày 02/12/2026. Nhánh `mac/kiem-v3-3` (tách từ `main` 361686d). **Chưa push.** Không đụng `~/.claude`, `~/.codex`, `~/.seo-geo-audit` thật; cài thử trong HOME giả ở `/private/tmp/claude-501/sga/`. Không sửa gì trên hai web thật, chỉ gửi GET.

## Bước tiếp theo (anh/chị cần quyết)

1. **Xem và push nhánh** `mac/kiem-v3-3` (6 commit sửa + 1 commit báo cáo này, xem bảng lỗi bên dưới). Lệnh khi đã duyệt: `git push -u origin mac/kiem-v3-3`, rồi mở PR vào `main`.
2. **Phát hành v3.3.1** sau khi gộp: tăng `version` trong `.claude-plugin/plugin.json` và `en/.claude-plugin/plugin.json` lên `3.3.1` (tôi chưa đổi, để anh/chị quyết tên bản), thêm một dòng sổ feedback trong `SKILL.md` + `en/SKILL.md`. Lỗi chứng chỉ trên Mac là lỗi lớn nhất: người dùng Mac cài Python từ python.org sẽ thấy báo cáo rỗng.
3. **zero2better.com** (việc trên web, cần anh/chị duyệt): `http://` và `www` đang trả 200 thay vì 301 về `https://zero2better.com`; thiếu HSTS; `/en/song-dang-tien/` thân bài vẫn tiếng Việt nhưng khai hreflang `en`; mục lục ~2.600 từ đứng trước h1 trên 767 trang; `Article` thiếu `author`/`datePublished`/`dateModified` trên 777 trang (chỉ thêm khi có nguồn).
4. **clanteeco.com**: 1 nhóm description trùng (trang chủ và `/product-tags/christmas/`), vài cặp sản phẩm gần trùng (`christmas-crafting-shirt` và `-3`), 3 trang chính sách không có link trỏ tới trong HTML thô.
5. Quyết có xử lý giới hạn `robotparser` của Python (xem lỗi L3) không.

## 1. Cài trên macOS

Máy: macOS Darwin 24.3, Python 3.12.10 (python.org, `/Library/Frameworks/...`), không có lệnh `python`, git, Node 26, có Google Chrome. Không có lệnh `claude` nên không chạy được `claude plugin validate`.

| Thử | Kết quả |
|---|---|
| `install.sh` bản vi, HOME giả, `SEO_REPO` = clone cục bộ | Chạy xong, đủ 4 file .md + 10 script vào `~/.claude/skills/seo-geo-audit` |
| `install.sh` bản en (`SEO_LANG=en`) | Đủ file vào `~/.claude/skills/seo-geo-audit-en` |
| Có `~/.codex` | Cài cả hai nơi |
| Chạy lại (cập nhật) | OK, `pull --ff-only` |
| Repo gốc bị viết lại lịch sử (force-push), chạy lại | **Bản cũ dừng với mã 128** (git không fast-forward được, `set -e` thoát). Đã sửa: tự clone lại |
| Mọi script `-h` từ thư mục đã cài, cả vi và en | OK |
| Chạy audit thật bằng Python python.org | **Hỏng toàn bộ**: mọi request HTTPS lỗi `CERTIFICATE_VERIFY_FAILED` vì Python python.org trên Mac không có chứng chỉ gốc cho tới khi chạy "Install Certificates.command". Script vẫn in báo cáo, kèm lỗi giả "thiếu HSTS", "soft 404", "robots.txt không khai Sitemap", "sitemap không có lastmod (0/1)". Đã sửa (lỗi H1, H2) |
| Lệnh `python -X utf8` trong SKILL/README/data-sources | Mac không có `python` → đổi thành `python3`, ghi chú Windows dùng `python` |
| Manifest plugin | Theo tài liệu Claude Code hiện tại: plugin có `SKILL.md` ở gốc, không có `skills/`, được nạp như một skill; `"source": "./"` hợp lệ; `owner.name` có. Bản en `./en` có đủ `SKILL.md`, 3 file .md, `scripts/`. Không thấy lỗi |

Ghi chú: khi `SEO_REPO` là đường dẫn cục bộ, git báo "--depth bị bỏ qua", vô hại. Không thử máy không có python3 (không gỡ được trên máy này); đọc code thấy script chỉ in cảnh báo rồi vẫn cài, đúng ý.

## 2. Audit hai web (chỉ đọc)

File thô ở `thu-that/` (không đưa vào git, đã thêm vào `.git/info/exclude` cục bộ).

### zero2better.com (sách song ngữ, 833 URL, `--sample 0`, 4 phút 21 giây)

- 833/833 trả 200, JSON-LD 828/833, không title/description trùng, 404 đúng, không trang mồ côi, không trang sâu hơn 3 nhấp.
- **Lỗi cấp site (đã kiểm lại bằng curl):** `http://zero2better.com/` trả 200 (không sang https); `https://www.zero2better.com/` trả 200 (không về tên miền chính); không có HSTS; sitemap 0/833 `lastmod`; `/index.html` và `/index.txt` trả 200; JS có mã băm chỉ cache 4 giờ; HTML không cache ở CDN.
- **Theo trang:** title trên 60 ký tự 771 trang; `Article` thiếu `author`, `datePublished`, `dateModified` 777 trang (đã mở trang `/song-dang-tien/01-dung-chet-som/1/`: đúng, chỉ `Chapter` có `dateModified`); ~2.600 từ đứng trước h1 trên 767 trang (đã kiểm: mục lục cả cuốn nằm trước h1 trong HTML); 5 trang không có JSON-LD.
- **Đa ngôn ngữ:** chỉ 10 trang khai hreflang; `/en/song-dang-tien/` thân bài trùng bản tiếng Việt (bản dịch giả, đúng bẫy đã ghi trong `reference.md`).
- **Bot:** PerplexityBot được robots cho phép nhưng mạng trả 403 (dấu hiệu, cần xem Cloudflare); bot huấn luyện bị chặn đúng như robots/Content-Signal `ai-train=no`.
- **Nội dung lỗi thời:** bản gốc báo 755/833 trang, 3.162 dấu hiệu. Đếm lại: khoảng một nửa (1.562 theo script đã sửa) là năm trong danh mục tài liệu "(2011)." → báo sai, đã sửa (lỗi M2). Phần còn lại phần lớn là số liệu có ghi năm, trích dẫn hợp lệ.
- **Sau sửa (chạy lại không đặt `SSL_CERT_FILE`):** HTTPS chạy bình thường nhờ sửa H1; dấu hiệu lỗi thời tách thành `năm cũ` 1.529, `năm trích dẫn` 1.562, `mốc từ năm` 71; trang cần người đọc 539/833 (trước là 755); "cùng anchor trỏ nhiều trang" 5 → 2 (còn "zero2better" và "sống đáng tiền" trỏ bản vi và en, là nút đổi ngôn ngữ). Lần chạy vẫn thoát mã 1 chỉ vì dòng "chỉ kiểm 300/833 đích liên kết" (lỗi L10).

### clanteeco.com (shop POD Next.js, 613 URL, `--sample 0`, 10 phút)

- 613/613 trả 200, JSON-LD 613/613 (Product, ProductGroup, Offer, OfferShippingDetails, MerchantReturnPolicy, FAQPage...), http và www đều 301 về https, 404 đúng, mọi bot vào được.
- **Lỗi thật:** title trên 60 ký tự 451 trang; description trùng 1 nhóm (trang chủ và `/product-tags/christmas/`); thiếu `og:image` 11 trang (trang chính sách); 3 trang mồ côi trong HTML thô (`/size-guide/`, `/order-tracking/`, `/faqs/`); HTML không cache ở CDN.
- **Cần người xem:** "cùng anchor trỏ nhiều trang" 145, phần lớn là biến thể cùng tên (mug 11oz/15oz) và sản phẩm gần trùng có hậu tố `-2`, `-3` (đã mở `christmas-crafting-shirt` và `-3`: khác loại áo, canonical riêng, tên gần như y hệt); "gifts for her" trỏ cả `/collections/gifts-for-her/` và `/gifts/gifts-for-her/`.
- **Không phải lỗi:** 117 sản phẩm "không tới được từ trang chủ": chúng chỉ có ở `/shop/?page=2`... mà script không đi theo `?page=`; trang `?page=2` canonical về chính nó nên Google vẫn tới được. Link `/cdn-cgi/l/email-protection` "trỏ tới trang lỗi" là của Cloudflare → đã sửa (lỗi L1). TTFB trung vị 3,3 giây khi chạy 4 luồng; curl lẻ đo 0,3–1,7 giây, coi là số tương đối.
- **Script khác:** `merchant_check.py --sample 20`: 20/20 sản phẩm đủ mọi trường bắt buộc (giá một mức, tiền tệ, còn hàng, ảnh, tên) và cả `shippingDetails`, `hasMerchantReturnPolicy`, `sku`, `brand`; chỉ thiếu `aggregateRating|review` 20/20 và `color|size|material|audience` 4/20. `monitor.py`: lưu baseline 40 URL rồi chạy lại, "Không có gì xấu đi", thoát mã 0.

### Script cần key: đã bỏ qua

`gsc_insights.py` (chỉ thử với CSV giả: chạy đúng), `impact.py`, `bing_links.py`, `ai_visibility.py` chế độ Gemini (chế độ `--manual` và `--report` chạy đúng, không cần key). `field_speed.py` không key: HTTP 429 hết hạn mức, đúng như tài liệu ghi.

## 3. So bản tiếng Việt và tiếng Anh

Script trong `scripts/` và `en/scripts/` giống hệt nhau từng byte. `reference.md`, `checklist.md`, `data-sources.md` khớp từng dòng (cùng số dòng, cùng lệnh, cùng số). `en/SKILL.md` có thêm 1 dòng cố ý ("Script messages are printed in Vietnamese"); còn lại khớp, cùng v3.3, cùng sổ feedback.

| Khác biệt | Loại | Đã sửa |
|---|---|---|
| README.en thiếu "Option 4. git clone" | lệch | Có, thêm cách clone + symlink `en/` |
| README.en thiếu câu "Bước 1 đến 4 đã được agent mới chạy thử; 5 đến 8 chưa" ở mục Giới hạn | lệch | Có |
| Cả hai bản nói checklist "A–H" nhưng `checklist.md` có mục I (shop) | cũ | Có, thành A–I ở SKILL + README cả hai bản |
| `python -X utf8` (Mac không có `python`) ở SKILL, README, data-sources cả hai bản | lệnh hỏng trên Mac | Có, `python3` + ghi chú Windows |
| `curl.exe` ở SKILL bước 3 và checklist (chỉ đúng PowerShell) | lệnh hỏng trên Mac | Có, `curl` (PowerShell: `curl.exe`) |
| data-sources chỉ có lệnh đặt biến môi trường PowerShell | thiếu cho Mac | Có, thêm `export` cho zsh/bash |
| README vi mở đầu "Skill cho Claude Code", README.en "Claude Code and Codex" | nhỏ | Không sửa (để anh/chị chọn câu) |
| Docstring trong script vẫn ghi `python -X utf8` | nhỏ | Không sửa |
| Mẫu báo cáo trong `reference.md` đánh số lộn (1, 2, 0, 3, 3a, 3d, 3b...) | cả hai bản như nhau | Không sửa (có thể cố ý) |

Không thấy link tương đối nào hỏng (README → README.en.md, LICENSE, data-sources.md, en/data-sources.md, docs/*.png đều tồn tại).

## 4. Danh sách lỗi

| # | Mức | Chỗ | Lỗi | Đã sửa | Commit |
|---|---|---|---|---|---|
| H1 | HIGH | `scripts/audit_seo_geo.py:24`, `scripts/_lib.py:14` | Python python.org trên Mac không có chứng chỉ gốc → mọi HTTPS lỗi, audit rỗng. Sửa: nếu Python không có kho chứng chỉ thì dùng `/etc/ssl/cert.pem` của hệ điều hành (vẫn kiểm chứng chỉ, không tắt), in gợi ý nếu vẫn lỗi | Có | e6035dc |
| H2 | HIGH | `scripts/audit_seo_geo.py:457`, `:587` | Nguồn không đọc được bị biến thành lỗi site: "thiếu HSTS", "soft 404", "robots.txt không khai Sitemap", "sitemap không có lastmod (0/1)", "chưa có llms.txt"; tóm tắt ghi "Sitemap: 1 URL" khi không đọc được. Giờ ghi vào "LỖI ĐO" và thoát mã 1 | Có | e6035dc |
| M1 | MEDIUM | `install.sh:19` | Repo gốc bị force-push → `pull --ff-only` lỗi, `set -e` dừng giữa chừng (mã 128). Giờ clone lại | Có | 40dd0fe |
| M2 | MEDIUM | `scripts/audit_seo_geo.py:235` | Năm trong danh mục tài liệu "(2011)." bị tính là nội dung lỗi thời (1.562/3.162 dấu hiệu trên zero2better). Giờ là loại `năm trích dẫn`, thêm `pages_to_review` | Có | 88cfa1b |
| M3 | MEDIUM | SKILL/README/data-sources cả hai bản | Lệnh `python` và `curl.exe` không chạy trên Mac; thiếu cách đặt biến môi trường trên Mac | Có | 7f5e997 |
| M4 | MEDIUM | `scripts/merchant_check.py:62` | Trang sản phẩm không tải được bị tính là "không có Product JSON-LD" | Có | f91ff5e |
| L1 | LOW | `scripts/audit_seo_geo.py:506` | Link `/cdn-cgi/` của Cloudflare bị báo là link nội bộ tới trang lỗi | Có | 0be3192 |
| L2 | LOW | `scripts/audit_seo_geo.py:497` | "mục sau", "mục trước", "mục lục" bị báo "cùng anchor trỏ nhiều trang" | Có | 88cfa1b |
| L3 | LOW | `install.sh:31`, `install.ps1` | Bản en được chép script từ `scripts/` (bản vi) thay vì `en/scripts/` (hiện giống nhau nên chưa gây hại) | Có | 40dd0fe |
| L4 | LOW | `install.sh:36` | Python dưới 3.9 thì im lặng, không báo | Có | 40dd0fe |
| L5 | LOW | README.en, SKILL "A–H" | Lệch VI/EN, mục I bị bỏ quên | Có | 7f5e997 |
| L6 | LOW | `scripts/audit_seo_geo.py:567`, `scripts/monitor.py:22` | `urllib.robotparser` lấy luật khớp đầu tiên và không hiểu `*`; Google lấy luật dài nhất. Ví dụ robots của clanteeco (`Allow: /` trước `Disallow: /checkout/`): Python nói `/checkout/` được phép. Hiện chỉ dùng cho trang chủ và một trang nội dung nên chưa sai kết quả | Không | – |
| L7 | LOW | `scripts/ai_visibility.py:98` | Gemini trả 429 thì nghỉ 30 giây rồi bỏ luôn câu hỏi đó, không hỏi lại | Không | – |
| L8 | LOW | `scripts/audit_seo_geo.py` | Không in tiến độ; site 600–800 trang chạy 4–10 phút im lặng | Không | – |
| L9 | LOW | `scripts/gsc_insights.py` | Bước 4 (v3.3) nói trạng thái KHỚP/LỆCH/THIẾU/CHƯA ĐỦ DỮ LIỆU nhưng script chưa tính, agent phải tự làm | Không | – |
| L10 | LOW | `scripts/audit_seo_geo.py` (dòng "chỉ kiểm 300/...") | Giới hạn 300 đích liên kết bị tính là LỖI ĐO nên lần chạy đầy đủ vẫn thoát mã 1; nên là ghi chú | Không | – |

Cách thử lại nhanh lỗi H1/H2 (không cần sửa Python của máy):

```bash
# Giả lập Python không có chứng chỉ: phải ra "LỖI ĐO" + gợi ý, không có lỗi site giả
: > /tmp/empty.pem; SSL_CERT_FILE=/tmp/empty.pem python3 -X utf8 scripts/audit_seo_geo.py https://example.com --sample 0 --out /tmp/x.json
# Kiểm loại năm trích dẫn
python3 -c "import sys,datetime; sys.path.insert(0,'scripts'); import audit_seo_geo as A; print([s['kind'] for s in A.stale_signals('Tác giả (2011). Năm 2018 có 11.500 người.', datetime.date(2026,12,2))])"
```

## 5. Việc anh/chị phải quyết

- Push nhánh `mac/kiem-v3-3` và gộp vào `main` không.
- Có phát hành v3.3.1 (đổi `version` trong hai `plugin.json`) không. Người đã cài qua plugin chỉ nhận bản mới khi `version` đổi.
- L6–L10: sửa tiếp hay để vậy.
- Việc trên hai web thật (mục "Bước tiếp theo" 3–4): tôi không động vào.
