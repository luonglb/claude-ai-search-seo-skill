# Checklist audit toàn diện

Mở ở bước 3 của `SKILL.md`. Mỗi dòng chỉ thành "vấn đề" khi có bằng chứng: số trang bị ảnh hưởng, một URL thật, cách sửa cho đúng CMS hoặc framework của site. Không chứng minh được thì ghi vào "Cần dữ liệu thêm", không ghi là lỗi.

Xét trang chiến lược trước (trang bán hàng, danh mục, bộ sưu tập, trang dịch vụ). Trang pháp lý hay trang CMS tự sinh không được index thì không tính là lỗi.

## A. SEO kỹ thuật: Google đọc được không

| Kiểm | Đạt khi | Nguồn |
|---|---|---|
| Tỷ lệ trang index được | Mọi trang chiến lược 200, không `noindex`, canonical tự trỏ | script: `pages[].flags` |
| Nguyên nhân không index | Mỗi trang chiến lược hỏng có lý do: noindex, canonical khác, chuyển hướng, 4xx, 5xx, robots chặn | script + Search Console "Pages" |
| robots.txt | Không chặn Googlebot, Bingbot, bot tìm kiếm AI; có dòng `Sitemap:` | script: bảng Bot |
| Sitemap | Đủ trang chiến lược; không có trang noindex, chuyển hướng, lỗi; `lastmod` đúng | script |
| Chuyển hướng | http→https và www↔apex đúng một lần 301, không 302 kéo dài | script: `redirects` |
| Trang 404 | Trả mã 404 thật, có liên kết về trang chiến lược | script: `not_found_status` + mở tay |
| Subdomain, bản staging | Không mở cho Google | `site:` và Search Console |
| Nội dung chỉ có sau JS | So HTML thô với trang đã render trên từng mẫu trang. Bot AI phần lớn không chạy JS | `curl.exe` so với trình duyệt; cột `words` |
| Search Console | Chỉ xét trang chiến lược trong "Crawled/Discovered - currently not indexed" | cần người dùng cấp quyền hoặc xuất file |
| Đa ngôn ngữ | hreflang hai chiều, `html lang` đúng, thân bài đúng ngôn ngữ | script: `locale_issues` |

## B. Liên kết nội bộ

| Kiểm | Đạt khi | Nguồn |
|---|---|---|
| Trỏ tới chuyển hướng hoặc lỗi | 0. Ghi trang nguồn, anchor, URL hiện tại, URL cuối | script: `link_issues` |
| Trỏ tới http, URL có tham số, URL không canonical | 0 | script |
| `nofollow` trên liên kết nội bộ tới trang quan trọng | 0 | script |
| Trang mồ côi | 0 trang chiến lược (chỉ tin số khi `--sample 0`) | script: `orphans` |
| Độ sâu | Trang chiến lược ≤ 3 lần nhấp từ trang chủ | script: `depth` |
| Số liên kết trỏ đến | Trang chiến lược ≥ 3. Thiếu thì gợi ý 3–5 trang cùng chủ đề + câu cụ thể để đặt link, anchor là từ khoá của trang đích | script: `inlinks` |
| Anchor | Không trống, không chung chung ("xem thêm", "click here"); một anchor không trỏ hai trang khác nhau | script |

Lưu ý: script đọc HTML thô. Menu, footer dựng bằng JS sẽ không được đếm. Thấy nhiều trang mồ côi thì kiểm HTML thô trước khi kết luận.

**Chèn link nội bộ an toàn:** không đặt anchor trong tiêu đề H1–H6, trong một link có sẵn hay trong chú thích ảnh; anchor là cụm đã có trong câu, không viết câu mới chỉ để chèn link. Mỗi link chèn ghi vào `changes.csv` để gỡ được.

**WordPress:** đã cài Yoast, Rank Math, AIOSEO hay SEOPress thì sửa title/meta/canonical trong ô của chính plugin đó, không cài thêm plugin SEO thứ hai (hai plugin cùng in thẻ là lỗi trùng). Plugin có nhật ký 404 thì lấy danh sách 404 có lượt truy cập, đề xuất 301 tới trang khớp nhất, người dùng duyệt từng dòng.

## C. On-page, theo từng mẫu trang

- **Title**: có, không trùng, ≤ ~600 px (khoảng 55–60 ký tự Latin), từ khoá chính ở đầu. Yếu tố on-page quan trọng nhất.
- **Meta description**: có, không trùng. Thứ yếu, ảnh hưởng tỷ lệ nhấp.
- **H1**: đúng một, không trùng giữa các trang. Mỗi mẫu trang ghi cấu trúc nên có (chữ + thẻ). Tiêu đề thừa ở header, footer đổi sang `p` hoặc `span`.
- **Trùng, gần trùng, mỏng**: trang sản phẩm khác nhau chỉ màu hoặc size mà mô tả y hệt là gần trùng.
- **Ăn thịt từ khoá**: chỉ tính khi hai trang cùng ý định tìm kiếm **và** cùng góc tiếp cận.
- **Meta keywords** còn thì xoá.
- **Ảnh**: nặng hơn kích thước hiển thị, jpg/png thay vì WebP/AVIF, thiếu alt. Ưu tiên thấp.
- **Ảnh và video là một phần nội dung**:
  - Trang có video nhúng: cần `VideoObject` (xem bảng mục E) và lời thoại hoặc tóm tắt video bằng chữ trong HTML. Bot AI không xem video, chỉ đọc chữ. Lời thoại là khuyến nghị cho AI đọc, không phải yêu cầu của Google.
  - Ảnh, video khớp từng bước của bài: bước nào khó làm theo bằng chữ thì có ảnh hoặc đoạn video của đúng bước đó, không phải ảnh minh hoạ chung.
  - Trang chiến lược chưa có ảnh hay video thật (ảnh gốc, video tự quay): ghi vào **đề xuất**, không tính là lỗi. Không dùng ảnh AI hay ảnh kho để lấp chỗ.

## D. Tốc độ và di động

- Mỗi mẫu trang chạy PageSpeed Insights (hoặc Lighthouse theo `reference.md`) **một lần**. Mỗi cơ hội một dòng kèm tài nguyên cụ thể: JS không dùng, tài nguyên chặn render, ảnh quá nặng, lazy load, nén, TTFB, LCP, CLS. Không bao giờ viết "trang chậm".
- Xem hiển thị di động từng mẫu: nút mua, ô chọn size, chữ đọc được không cần phóng to.

## E. Dữ liệu có cấu trúc (JSON-LD sẵn sàng dán)

| Mẫu trang | Loại | Bắt buộc có |
|---|---|---|
| Trang chủ | `Organization` hoặc loại hẹp nhất (`OnlineStore`…) + `WebSite` | `name`, `url`, `logo`, `sameAs` mạng xã hội thật |
| Sản phẩm | `Product` + `Offer` (+ `MerchantReturnPolicy`, `shippingDetails` nếu có thật) | `name`, `image`, `offers.price`, `priceCurrency`, `availability` |
| Bài viết | `BlogPosting` | tác giả thật, `datePublished`, `dateModified` |
| Mọi trang con | `BreadcrumbList` | khớp breadcrumb hiển thị |
| Trang có video nhúng | `VideoObject` | Google bắt buộc `name`, `thumbnailUrl`, `uploadDate`; nên có `description`, `contentUrl` (hoặc `embedUrl` nếu không có file gốc), `duration` |

Nguồn yêu cầu video: developers.google.com/search/docs/appearance/structured-data/video (kiểm lại trước khi sửa code, danh sách có thể đổi).

Sửa lỗi cú pháp. Không bao giờ xoá đánh giá, xếp hạng hợp lệ đang có. Không chế đánh giá, sao, FAQ.

## F. E-E-A-T, độ tin cậy (tự đọc trang, không đoán)

Đọc trang chủ, Giới thiệu, Liên hệ, Chính sách (đổi trả, vận chuyển, quyền riêng tư, điều khoản) và 5–8 bài viết hoặc trang sản phẩm.

- Giới thiệu có người hoặc công ty thật, năm, thành phố. Thông tin chủ thể khớp với cổng thanh toán.
- Liên hệ, pháp lý, quyền riêng tư liên kết từ menu hoặc footer.
- Bài viết có tác giả tên thật, ảnh, tiểu sử nói vì sao đáng tin. Không "nhóm biên tập", không tác giả bịa, không ảnh AI cho tác giả.
- Ngày đăng, ngày cập nhật hiển thị.
- Thông tin lỗi thời: đọc khối `stale_summary` và `pages[].stale` của script (năm cũ, `dateModified` quá 12 tháng). Đây là dấu hiệu, tự đọc câu trích rồi mới kết luận. Xử lý ở mục "Dọn nợ cũ" bước 4 `SKILL.md`.
- Con số nhất quán giữa các trang (số năm, số khách, thời gian giao hàng).
- Liên kết mạng xã hội hoạt động.
- So sánh có ô "cách chúng tôi so sánh": tiêu chí, nguồn, ngày, tiết lộ affiliate.
- Đánh giá thật của khách hiển thị; chưa có thì nêu nguồn có thể lấy (Google, Trustpilot, Etsy).
- Kinh nghiệm thật: ảnh gốc (ảnh khách mặc, ảnh chụp sản phẩm thật), con số riêng.
- Chủ đề sức khoẻ, tiền, pháp luật (YMYL): cần người duyệt có trình độ, có tên.
- Thứ chỉ chủ site cung cấp được (tiểu sử, ảnh, bằng cấp, giấy phép): **yêu cầu người dùng đưa**, không bịa.

## G. AEO và GEO: được trả lời và được trích dẫn

- Câu hỏi khách hay hỏi (size, giao bao lâu, đổi trả, chất liệu, in tên thế nào) có câu trả lời ngắn 40–60 từ ngay dưới tiêu đề dạng câu hỏi, trong HTML thô. Script: cột `q_heads`.
- FAQ hiển thị thật trên trang thì được thêm `FAQPage`; không bịa FAQ chỉ để lấy rich result (Google gần như không còn hiện FAQ rich result cho site thương mại, vẫn có ích cho AI đọc).
- Thực thể rõ: tên thương hiệu, sản phẩm, chất liệu, nơi in, viết nhất quán; `sameAs` nối các hồ sơ thật.
- Đối chiếu `sameAs` với kênh thật:
  - Lấy danh sách kênh (YouTube, TikTok, Facebook, Instagram, Pinterest, Threads…) từ file tiến độ hoặc `AGENTS.md` của dự án. Không tìm thấy thì hỏi người dùng, không đoán từ tên thương hiệu.
  - Kênh có thật mà `sameAs` thiếu: **đề xuất thêm**. `sameAs` trỏ kênh chết hoặc không phải của mình: lỗi.
  - Tên thương hiệu viết giống nhau trên site và mọi kênh (chữ hoa, dấu cách, dấu tiếng Việt). Lệch thì ghi đề xuất, việc sửa tên kênh do người dùng làm.
- Bot tìm kiếm AI và bot mở trang vào được (bảng Bot). Bot huấn luyện để người dùng quyết.
- Nhắc tên thương hiệu ngoài site (Reddit, Pinterest, báo, review) là tín hiệu GEO quan trọng nhưng là việc off-page: đưa vào đề xuất, không tính là lỗi kỹ thuật.
- `llms.txt`: không tính là lỗi, không xếp vào top 10.
- Đo được thì đo: `ai_visibility.py` hằng tuần, cùng bộ câu hỏi. Không có số thì không nói "AI đã trích dẫn".

## H. SXO: tìm thấy rồi có mua không

- Ý định tìm kiếm (`serp_compare.py`): trang đích khớp loại trang trong top 3 (top 3 là bài viết = truy vấn thông tin; là trang sản phẩm, danh mục = người mua).
- Trên màn hình đầu ở di động thấy: giá, ảnh, nút mua, thông tin giao hàng hoặc hạn đặt.
- Bộ lọc, chọn size, cá nhân hoá dùng được bằng một tay.
- Không popup che nội dung ngay khi vào từ Google.
- Số chuyển đổi (GA4, Pixel) chỉ dùng khi đọc được; không có thì ghi "cần dữ liệu".

## I. Shop: kênh miễn phí của Google

- Product JSON-LD đủ điều kiện tab Shopping miễn phí (`merchant_check.py`): `Offer` một giá hoặc `ProductGroup` + `hasVariant`; có `shippingDetails`, `hasMerchantReturnPolicy`, `brand`, `gtin`/`mpn`/`sku`.
- Merchant Center đã có chưa: tìm `merchant`, `feed`, `g:id` trong file tiến độ/AGENTS của dự án, rồi hỏi người dùng. Script không thấy tài khoản riêng tư, không được tự kết luận "chưa có". Không tự đăng ký.
- Đã có feed: giá, còn hàng trên trang phải khớp feed; xem mục Cần chú ý (sản phẩm bị từ chối) do người dùng chụp hoặc cấp quyền.
- **Phòng lỗi "Trình bày sai" (Misrepresentation)**, Google khoá cả tài khoản, mọi sản phẩm bị từ chối. Soát đủ 6 nhóm trước khi người dùng gửi xem xét:
  1. **Một câu phí ship duy nhất**: thanh trên, hero, trang sp, giỏ, footer, trang Shipping nói cùng một điều kiện. Hai câu song song ("free ship mọi đơn" và "free từ 3 món") là đủ bị khoá.
  2. **Giá gạch phải thật**: chỉ hiện "Was / Save / −x%" khi đợt sale có ngày hết; JSON-LD `priceValidUntil` và feed `sale_price_effective_date` ghi đúng ngày đó; hết hạn web tự bỏ giá gạch. Sản phẩm mới mở bán không gắn giá gạch (chưa từng bán ở giá gốc = giá ảo, FTC cũng cấm).
  3. **Minh bạch chủ thể**: About, Contact, footer, Privacy, Terms nói rõ ai bán, ở nước nào, in/giao từ đâu; email trên tên miền shop (không dùng gmail), có thể thêm số điện thoại (ghi "chỉ nhắn tin" nếu đúng vậy); `Organization.contactPoint` khớp.
  4. **Merchant Center khớp web**: thông tin doanh nghiệp, phí ship, chính sách trả hàng (điều kiện, thời hạn, ai trả phí) giống hệt câu chữ trên web. Xoá dịch vụ ship thử nghiệm bị bỏ quên (vd phí lạ 2.999 USD).
  5. **Feed thật sự mới**: kiểm `Last-Modified` của URL feed và ngày trong item, đừng tin "đã sửa code". Feed dựng trong tiến trình web có thể làm web hết RAM, bị khởi động lại, file không bao giờ được ghi; dựng feed bằng tiến trình riêng.
  6. **Gửi xem xét đúng một lần**, sau khi web, feed và Merchant Center đã khớp và Google đã tải lại feed (bấm Tìm nạp ngay). Gửi khi chưa xong mà bị từ chối thì phải chờ lâu hơn. AI không bấm nút này.

## Không làm (theo yêu cầu người dùng)

- Không chấm mật độ từ khoá, điểm ngữ nghĩa, không dọn "liên kết độc hại", không file disavow.
- Không hứa thứ hạng. Nói bằng xác suất ("có khả năng", "thường").
- Một trang tối ưu một lần, làm kỹ, chờ khoảng 3 tháng mới đánh giá lại.
