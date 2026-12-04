---
name: ai-search-seo
description: Đưa website lên Google và được ChatGPT, Perplexity, Gemini trích dẫn. Đo, sửa rồi kiểm lại trên web thật SEO kỹ thuật, on-page, liên kết nội bộ, JSON-LD, tốc độ, Search Console, Merchant Center (Shopping, lỗi Trình bày sai) và GEO/AEO, có số trước và sau. Dùng khi nói "tối ưu SEO", "tối ưu GEO", "SEO GEO", "audit SEO", "kiểm tra SEO", "web chưa lên Google", "Google chưa index", "AI không trích dẫn trang", "ChatGPT Perplexity không thấy web", "thêm JSON-LD", "schema markup", "structured data", "llms.txt", "hreflang", "canonical", "sitemap", "chặn bot AI", "AI crawler", "Search Console", "Bing Webmaster", "generative engine optimization", "AI search visibility", "SEO audit", "audit toàn diện web", "liên kết nội bộ", "internal link", "E-E-A-T", "AEO", "SXO", "AI Overview", "featured snippet", "vì sao web không có đơn từ Google", "Merchant Center bị khoá", "Trình bày sai", "Misrepresentation", "sản phẩm bị từ chối", "AI search SEO". Không dùng khi chỉ hỏi trang chậm, Core Web Vitals hay điểm Lighthouse mà không có mục tiêu tìm kiếm, gắn hoặc kiểm tracking, viết bài hay nghiên cứu từ khoá, chạy quảng cáo, hoặc audit site của người khác không có quyền vận hành (kể cả audit web đối thủ).
---

# /ai-search-seo

Đầu vào: domain đang chạy và repo của nó. Đầu ra: báo cáo số trước/sau, một bảng vấn đề duy nhất + 10 việc đáng làm nhất, commit sửa lỗi (khi được yêu cầu sửa), và danh sách việc người dùng phải tự bấm.

Làm theo trình tự nhà tư vấn: hiểu doanh nghiệp → Google đọc được trang quan trọng không → độ tin cậy → rồi mới xếp ưu tiên. Phủ 5 cụm: SEO (kỹ thuật, on-page, liên kết), AEO (được trả lời), GEO/AIO (được AI trích dẫn), SXO (tìm thấy rồi có mua không). Tiêu chí chi tiết ở `checklist.md`.

## Dùng khi nào
- Web đã chạy nhưng chưa rõ Google hoặc trợ lý AI thấy gì.
- Trước hoặc sau một đợt đổi cấu trúc trang, thêm ngôn ngữ, đổi tên miền.
- Muốn quyết định chặn hay mở bot AI dựa trên bằng chứng.

## Không dùng khi
- Chỉ cần tốc độ, không có mục tiêu tìm kiếm: dùng skill đo tốc độ trang nếu máy có, hoặc Lighthouse trực tiếp.
- Việc là viết nội dung, tìm từ khoá, hay mua link.

## Đọc trước
1. `AGENTS.md` hoặc `CLAUDE.md` của repo, cách deploy, file tiến độ.
2. `reference.md` cạnh file này: bẫy đã gặp, danh sách bot, mẫu báo cáo. Đọc trước bước 1.
3. `checklist.md`: tiêu chí A–I (kỹ thuật, liên kết nội bộ, on-page, tốc độ, JSON-LD, E-E-A-T, AEO/GEO, SXO, shop/Merchant Center). Đọc ở bước 3.
4. `data-sources.md`: nguồn dữ liệu thật miễn phí (Search Console, GA4, Gemini, Bing, CrUX, Merchant Center) và 8 script đi kèm. Đọc ở bước 1 và bước 9.

## Luật chơi
- Không nêu vấn đề nào mà trang hay file đã đọc không chứng minh được. Mỗi vấn đề: số trang bị ảnh hưởng, một URL thật, cách sửa cho đúng CMS/framework.
- Bỏ qua: mật độ từ khoá, điểm ngữ nghĩa, "liên kết độc hại", disavow, `llms.txt` (không tính là lỗi). Ăn thịt từ khoá chỉ khi hai trang cùng ý định và cùng góc tiếp cận.
- Nói bằng xác suất, không hứa thứ hạng.

## Các bước

### 0. Hiểu doanh nghiệp, chọn trang chiến lược
- Làm: từ `AGENTS.md`, file tiến độ, trang chủ, ghi 4 dòng: bán gì cho ai, CMS/framework, quốc gia và ngôn ngữ, cách kiếm tiền. Chỉ hỏi người dùng phần không tìm được.
- Liệt kê mẫu trang (trang chủ, danh mục/bộ sưu tập, sản phẩm/dịch vụ, bài viết, trang tĩnh) và 5–20 **trang chiến lược** (trang cần xếp hạng và bán hàng). Cả cuộc audit đánh giá trên chúng trước.
- Xong khi: có 4 dòng doanh nghiệp + danh sách mẫu trang và trang chiến lược.

### 1. Chốt phạm vi và đo mốc
- Làm: xác nhận người dùng vận hành site. Ghi `git status`, không đụng file đang sửa dở. Chạy, không sửa gì trước khi có số:
  `python -X utf8 "SKILL_DIR/scripts/audit_seo_geo.py" https://domain --sample 0 --out "OUT_DIR/audit.json"`
  `SKILL_DIR` là thư mục chứa file này. `OUT_DIR` là thư mục tạm ngoài repo, luôn đặt đường dẫn trong ngoặc kép. `--sample 0` đo mọi URL, dùng khi sitemap dưới khoảng 2.000 URL. Lớn hơn thì `--sample 300`, script tự giữ 50 URL nông nhất. Mẫu ngẫu nhiên từng bỏ sót một trang gốc ngôn ngữ.
- Đọc dòng cảnh báo đầu tiên. Có antivirus hoặc proxy chen giữa thì coi TTFB và dung lượng là số tương đối. Không có cảnh báo chưa chứng minh được là sạch: script chỉ thấy kết nối của Python, Chrome có thể bị chen khác đi, nên soát thêm request lạ trong Lighthouse ở bước 2.
- Script đo cả liên kết nội bộ (trỏ đến chuyển hướng/lỗi, tham số, nofollow, anchor trống/chung chung, mồ côi, độ sâu, số link trỏ đến), mã trang 404 và dấu hiệu nội dung lỗi thời (`stale_summary`). Site vài trăm trang mất 10–20 phút: chạy nền.
- Search Console "Pages" (đã index, chưa index, lý do): dùng nếu có quyền hoặc người dùng xuất file; không có thì ghi "cần dữ liệu".
- Có nguồn trong `data-sources.md` thì chạy luôn: `gsc_insights.py` (CTR hụt, gần top, bản đồ từ khoá, ăn thịt từ khoá, title nên viết lại; thêm `--ga4`/`--revenue-csv` để xếp theo tiền), `field_speed.py` (tốc độ người dùng thật), `merchant_check.py` (shop: đủ điều kiện tab Shopping miễn phí, giá gạch thiếu `priceValidUntil`, sản phẩm `noindex`). Lệnh mẫu: `python -X utf8 "SKILL_DIR/scripts/merchant_check.py" https://domain --sample 0 --out "OUT_DIR/merchant.json"` (`--sample 0` là mọi trang sản phẩm; đổi `--pattern` nếu URL sản phẩm không có `/product/`). Thiếu key thì không dừng: ghi nguồn nào thiếu, ai phải tạo.
- Xong khi: có JSON mốc và nhớ rõ URL nào đã đo, URL nào chưa.

### 2. Đo tốc độ, dữ liệu thật
- Làm: đọc mục đọc số trong `reference.md`, rồi chạy lệnh Lighthouse ở đó. Máy có skill đo tốc độ riêng như `bto-page-quality` thì đọc thêm. Mobile, ít nhất 3 lần mỗi URL, lấy trung vị, ghi độ dao động. Đo trang chủ, trang có HTML nặng nhất theo JSON của bước 1, một trang nội dung, một trang mỗi ngôn ngữ. Không build song song khi đang đo.
- Có script lạ do phần mềm chèn: chạy thêm một bộ chặn script đó, báo cả hai bộ số và nêu bộ nào dùng để so.
- CrUX, GA4, Search Console: dùng nếu có sẵn key hoặc quyền trong môi trường. Được thử gọi API công khai một lần không key. Không có thì ghi "chưa đo được, vì...". Không tự đăng nhập, không tạo tài khoản.
- Xong khi: mỗi nguồn có số hoặc lý do thiếu.

### 3. Soát theo checklist và phần script không thấy
- Làm: đi lần lượt mục A–I (I chỉ khi là shop) trong `checklist.md` trên từng mẫu trang, trang chiến lược trước. E-E-A-T (mục F) phải tự mở và đọc trang, không suy từ script. Đọc code sinh metadata, sitemap, i18n. Lấy mẫu không bắt hết trùng lặp. Mở thử trang mỗi ngôn ngữ, gồm cả trang danh sách: phần lớn thân bài trong `<main>` phải đúng ngôn ngữ khai ở `lang` và `hreflang`.
- GEO: nội dung có trong HTML khi chưa chạy JS; câu trả lời đứng gần đầu trang, tính theo thứ tự trong HTML vì bot không thấy bố cục (cột `before_h1` trên 150 từ thì tìm nguyên nhân trong code); nguồn, tác giả, ngày, giấy phép hiện rõ; bot tìm kiếm AI vào được.
- Cột `words` có thể tính cả mục lục trong thân bài, nên trang không bị báo mỏng chưa chắc đủ nội dung.
- Thử lại bằng `curl.exe` các điểm Lighthouse báo xấu trước khi coi là lỗi, xem bảng báo sai trong `reference.md`.
- Xong khi: mỗi lỗi có URL hoặc `file:dòng` làm bằng chứng.

### 4. Xếp việc theo tác động
- Trước hết là lỗi khiến trang không vào được hay bị hiểu sai (`noindex`, canonical, trùng lặp, chặn bot), rồi dữ liệu có cấu trúc, tiếp đến tốc độ, cuối cùng là title và description.
- Mỗi lỗi ghi: mức độ (đã xác nhận hay mới là dấu hiệu), bằng chứng, có gì đang giảm nhẹ không. Ví dụ `www` trả 200 nhưng canonical đúng thì xếp thấp hơn. User-Agent giả chỉ là dấu hiệu, phải xác nhận ở bảng điều khiển CDN.
- Ghi riêng mục "Không phải lỗi": thứ công cụ báo nhưng kiểm lại không đúng.
- Không sửa thứ số đo cho thấy đã ổn. Tăng điểm nhỏ hơn độ dao động thì không gọi là cải thiện.
- Có số Search Console/GA4 thì xếp theo lượt nhấp và tiền bị mất (`gsc_insights.py`), không theo số trang lỗi. 3–5 truy vấn bán hàng chính: lấy URL top 3 (tìm web, không cào Google) rồi `serp_compare.py` để kiểm ý định tìm kiếm (SXO).
- **Từ khoá trang có khớp truy vấn thật không** (có Search Console): với mỗi trang chiến lược so từ khoá trong title với truy vấn nhiều hiển thị nhất của chính trang đó. Ghi một trong bốn: KHỚP · LỆCH (Google xếp trang cho truy vấn khác, sửa title/H1 theo truy vấn thật nếu đúng ý định) · THIẾU (title không có từ khoá) · CHƯA ĐỦ DỮ LIỆU (dưới 30 lượt hiển thị, không kết luận). Trang LỆCH ở vị trí 4–20 xếp lên đầu.
- Bàn giao **một bảng duy nhất**: ưu tiên (1 = khẩn) · vấn đề · vì sao quan trọng · khuyến nghị chính xác · ví dụ (một URL thật) · số trang. Sắp theo tác động kinh doanh: trang bán hàng trước bài blog. Rồi chọn **10 hành động đáng làm nhất**.
- SXO/CRO cần số chuyển đổi: skill này không gắn tracking. Gắn hoặc kiểm đo chuyển đổi thì dùng skill `bto-posthog` nếu máy có.
- **Dọn nợ cũ**: dùng `stale_summary` và `pages[].stale` của script (năm ≤ năm nay − 2 trong ngữ cảnh "năm 2016", "in 2019", "©"…, và `dateModified` quá 12 tháng). Tự đọc từng câu trích, bỏ câu kể lịch sử hợp lệ; mốc "từ năm/since/thành lập" (loại `mốc từ năm`) thường không phải lỗi. Số liệu có ghi năm rõ ("Năm 2018 có 11.500 người…") là trích dẫn hợp lệ; chỉ đề xuất cập nhật khi đã có số mới hơn từ nguồn tin cậy. Câu còn lại: AI viết đoạn cập nhật đề xuất (câu cũ → câu mới, nguồn số liệu mới), người dùng duyệt. **Không tự sửa nội dung.** Liên kết nội bộ lộn xộn xem mục B của checklist.
- Mục **"Cần dữ liệu thêm"**: thứ kỹ thuật không trả lời được (truy vấn nhiều hiển thị ít nhấp, từ khoá kinh doanh và độ khó, đối thủ thật trên truy vấn kinh doanh, backlink, câu hỏi "best/reviews/price/alternative to" mà AI nên trích dẫn), kèm nguồn lấy được (Search Console, GA4, công cụ từ khoá) và ai phải cấp quyền.
- Xong khi: có bảng lỗi xếp hạng, top 10, bảng "Không phải lỗi", mục "Cần dữ liệu thêm". Chỉ được yêu cầu audit thì dừng ở đây, viết báo cáo theo mẫu trong `reference.md`.

### 5. Sửa trong code
- JSON-LD chỉ khai điều có nguồn trong repo. `llms.txt` chỉ làm khi người dùng muốn, không tính là việc SEO.
- Mỗi loại lỗi một commit, và **mỗi commit tự build được**: chạy build sau từng commit hoặc không tách bằng công cụ tự động.
- File xác minh tên miền đặt trong thư mục tĩnh của repo, không chỉ chép tay lên server.
- Thêm test cho JSON-LD và metadata theo mẫu test sẵn có.
- Xong khi: typecheck, test, build đều xanh, và máy kiểm JSON-LD 0 lỗi.

### 6. Đo lại và báo cáo
- Làm: đo lại cùng URL, cùng điều kiện. Ghi rõ số cục bộ hay số web thật. Viết báo cáo theo mẫu trong `reference.md`.
- Việc cần người dùng quyết: đưa lên bàn duyệt của dự án nếu có, kèm gợi ý nên chọn gì.
- Xong khi: báo cáo mở được, và người dùng biết rõ web thật chưa đổi.

### 7. Đưa lên, chỉ khi người dùng duyệt
- **Dừng, hỏi trước:** push, deploy, sửa DNS, Cloudflare, chặn hay mở bot, sửa lịch sử git.
- Dựng gói **sau thay đổi cuối cùng**. Kiểm trong gói có đúng file mới rồi mới đưa lệnh. Cập nhật mọi mã kiểm tra (md5) trong tài liệu deploy.
- Lệnh deploy và lệnh quay lại để hai khối tách hẳn. Khối quay lại ghi rõ "chỉ chạy khi lỗi", và chỉ đưa lệnh có tên bản sao lưu thật.
- Trước push: kiểm remote đúng, độ công khai của repo đúng, quét secret và file nặng phần sắp đẩy. Không `git add -A`.

### 8. Kiểm trên web thật rồi mở nguồn dữ liệu
- Làm: chạy lại script trên web thật. So từng lỗi đã sửa. Báo phần không kiểm được, ví dụ thao tác giao diện.
- Hướng dẫn người dùng: Search Console (loại Domain, bản ghi TXT, gửi sitemap), Bing Webmaster, PageSpeed Insights từ máy không có antivirus chen giữa, Rich Results Test.
- **IndexNow** (Bing, Yandex, Naver; Copilot và ChatGPT tìm kiếm dựa nhiều vào chỉ mục Bing): web chưa có thì đề xuất. Cần một file khoá đặt ở gốc web và gửi URL đã đổi sau mỗi deploy. WordPress dùng sẵn tính năng của plugin SEO đang cài nếu có. Gửi thật là thao tác ra ngoài: hỏi người dùng trước.
- Xong khi: số web thật khớp bản dựng, hoặc từng chỗ lệch được ghi rõ.

### 9. Theo dõi và chứng minh hiệu quả
- **Gác deploy**: `monitor.py` lần đầu lưu baseline trang chiến lược; sau mỗi deploy và hằng tuần so lại, lỗi đỏ (non-200, noindex, canonical đổi, robots chặn Googlebot, sitemap giảm) thì thoát mã 2 và báo Telegram. Gắn vào script deploy hoặc lịch: hỏi người dùng trước.
- **Hiện diện trên AI**: cùng bộ 20–50 câu hỏi mỗi tuần, `ai_visibility.py` (Gemini miễn phí) + `--manual` cho ChatGPT/Perplexity/AI Overview, `--report` ra xu hướng. Cột "nguồn AI dùng thay vì bạn" là danh sách trang cần học và cần được nhắc tới (off-page).
- **Link ngoài**: `bing_links.py`. Không dọn link, chỉ học loại trang được dẫn tới.
- **Hiệu quả**: ghi `changes.csv` (ngày, URL, sửa gì) mỗi lần sửa; sau 4 tuần chạy `impact.py` so nhóm đã sửa với nhóm đối chứng. Dưới 100 lượt nhấp thì nói "chưa đủ để kết luận".
- Xong khi: baseline đã lưu, bộ câu hỏi AI đã có, `changes.csv` có dòng của đợt sửa này, người dùng biết lịch chạy lại.

## Không làm
- Không gọi số cục bộ là số web thật. Ca thật: antivirus chen giữa làm điểm trang chủ tụt từ 81 xuống 67.
- Không suy "chưa đủ traffic" từ lỗi API. Ca thật: CrUX trả 403 vì thiếu key, không phải vì ít dữ liệu.
- Không chế `FAQPage`, đánh giá, số sao, tác giả, ngày để lấy rich result.
- Không sửa nội dung, câu chữ y tế, pháp lý để "dễ trích". Đưa vào đề xuất.
- Không hứa thứ hạng hay được AI trích dẫn. `llms.txt` là chuẩn tự nguyện, ghi rõ chưa chắc bot nào đọc.
- Không in hay ghi API key, token, mật khẩu. Người dùng gõ mật khẩu máy chủ ở terminal của họ, không gửi vào chat.
- Không quét site người khác bằng User-Agent giả.

## Xong khi
- Báo cáo có bảng trước/sau ghi nguồn và ngày, lỗi đã sửa kèm commit, phần chưa đo được, việc của người dùng xếp theo tác động.
- Nếu đã deploy: script chạy lại trên web thật không còn các lỗi đã báo là đã sửa.

## Eval

| Chỉ số | Cách đo | Đích |
|---|---|---|
| Gọi đúng lúc | 5 câu nên gọi + 5 câu nghe giống nhưng không nên gọi | ≥ 9/10 |
| Lỗi thật được bắt | Chạy trên site có lỗi đã biết, đếm lỗi tìm ra | 100% lỗi đã biết |
| Báo sai | Đếm lỗi báo nhưng kiểm lại không đúng | 0 lỗi nghiêm trọng |
| Lỗi đã sửa còn trên web thật | Chạy lại script sau deploy | 0 |
| Chỗ người dùng phải sửa tay hoặc hỏi lại | Đếm mỗi lần chạy | Giảm dần, về 0 |

## Sổ feedback

| Ngày | Chuyện gì xảy ra | Đã sửa gì |
|---|---|---|
| 04/12/2026 | Kiểm thử skill trên web thử có 16 lỗi cài sẵn + 5 trang đúng: script bắt đủ 13/16 (canonical trỏ 404 chỉ bắt một phần, giá gạch thiếu `priceValidUntil` và 2 câu ship lệch không bắt), 3 báo sai nhẹ; `merchant_check --sample 0` kiểm 0 trang mà vẫn báo xong | v3.5: `merchant_check` `--sample 0` = tất cả, kiểm 0 trang thì báo lỗi và thoát mã khác 0, cảnh báo sản phẩm `noindex`, `priceValidUntil` chỉ đòi khi đang sale, `aggregateRating`/`review` chỉ khi có đánh giá thật (không tính thiếu); `audit_seo_geo` mở trang đích canonical (lỗi/chuyển hướng/noindex), 2 kiểm Trình bày sai cấp site (giá gạch thiếu `priceValidUntil`, câu miễn phí ship nhiều điều kiện), link hỏng ghi trang nguồn + anchor, `llms.txt` chuyển sang ghi chú. Chạy lại: bắt đủ 16/16, 0 báo sai trên 5 trang đúng; mô tả thêm loại trừ "audit web đối thủ" |
| 04/12/2026 | Shop POD (WooCommerce + Next.js) bị Merchant Center khoá vì "Trình bày sai", cả ~21.800 sp bị từ chối. Gốc: 2 câu phí ship ngược nhau, giá gạch không có ngày hết, thiếu thông tin người bán, phí ship và chính sách trả hàng trên Merchant lệch web, feed không cập nhật 11 giờ vì dựng trong tiến trình web làm hết RAM | Checklist I: 6 nhóm soát chống Misrepresentation; kiểm `Last-Modified` feed thay vì tin code; gửi xem xét đúng 1 lần. Chưa thêm vào script (kiểm câu ship lệch, giá gạch thiếu `priceValidUntil`, tuổi feed) |
| 01/12/2026 | Người dùng đưa bài "SEO & GEO 2027 thời đại Agentic AI" (nội dung gồm ảnh/video, SEO gắn CRO, dọn nợ cũ, SEO đa kênh xây thực thể). Skill đã có link nội bộ, tốc độ, alt, `sameAs`, ảnh gốc, SXO; còn thiếu phần lỗi thời và video | v3.2: script ghi dấu hiệu lỗi thời (năm cũ kèm câu trích, mốc "từ năm/thành lập" tách loại riêng, `dateModified` quá 12 tháng) → mục "Dọn nợ cũ" bước 4, AI đề xuất, người dùng duyệt. Thử thật zero2better (51 trang): 21 trang có dấu hiệu, phần lớn là số liệu ghi rõ năm (trích dẫn hợp lệ, vẫn phải người duyệt), ngày 2026 không bị báo; checklist: `VideoObject` + lời thoại, ảnh/video khớp từng bước, đối chiếu `sameAs` với kênh thật; trỏ sang `bto-posthog` cho đo chuyển đổi; `data-sources.md`: platform property Search Console (Instagram, TikTok, X, YouTube; Threads/Facebook chưa có nguồn chính thức) |
| 01/12/2026 | Người dùng đưa plugin WordPress wriai SEO Turbo 0.1.0 (GPLv2, 37 công cụ) hỏi có gì đưa vào skill | v3.3, chỉ lấy ý, không chép code (GPLv2 không gộp vào MIT): bước 4 trạng thái từ khoá KHỚP/LỆCH/THIẾU/CHƯA ĐỦ DỮ LIỆU (ngưỡng 30 hiển thị); bước 8 IndexNow; checklist B luật chèn link an toàn + WordPress dùng plugin SEO sẵn có, 404 → 301 người duyệt. Bỏ qua: viết bài AI theo credit, nén/WebP/defer JS (việc của tối ưu tốc độ), watermark. Skill đã có sẵn: trang mồ côi + gợi ý link trỏ đến, vị trí 4–20, gác deploy, kiểm schema/canonical/sitemap/robots |
| 30/11/2026 | Agent khuyên "đăng ký Merchant Center" trong khi shop đã có (16.079 sp, file tiến độ dự án ghi từ 27/11). Script chỉ thấy trang công khai, agent không đọc file tiến độ, không hỏi | `merchant_check.py` thôi in lời khuyên đăng ký vô điều kiện; checklist I: tìm `merchant`/`feed` trong file dự án + hỏi trước, đã có feed thì kiểm khớp giá |
| 30/11/2026 | Người dùng hỏi 10 điểm marketing còn thiếu, bảo làm hết phần miễn phí | v3.1: `data-sources.md` + 8 script (`gsc_insights`, `serp_compare`, `ai_visibility`, `bing_links`, `merchant_check`, `monitor`, `impact`, `field_speed`), bước 9. Thử thật: merchant_check bắt AggregateOffer 14/15 sp shop POD; monitor bắt canonical đổi; PSI không key hết hạn mức (429). Chưa thử với key thật: GSC, GA4, Gemini, Bing |
| 30/11/2026 | Người dùng đưa prompt "audit như nhà tư vấn SEO" + sơ đồ cụm SEO/AEO/GEO/AIO/SXO, muốn agent dùng được | v3: bước 0 doanh nghiệp + trang chiến lược, luật chơi, `checklist.md` A–H, script đo liên kết nội bộ + 404 + meta keywords + alt + câu hỏi h2/h3, bảng duy nhất + top 10 + "Cần dữ liệu thêm"; `llms.txt` không còn tính là lỗi. Ca thử: một shop POD WooCommerce + Next.js, 542 trang |
| 06/11/2026 | Agent mới chạy thử bước 1 đến 4: tự tìm ra các lỗi đã biết và thêm vài lỗi mới. Lộ ra: mẫu 200 bỏ sót một trang gốc ngôn ngữ, thiếu lệnh Lighthouse, lỗi cấp site dễ bị bỏ qua, mẫu báo cáo không hợp ca chỉ audit | v2: `--sample 0`, thêm lệnh, mục lỗi cấp site, báo sai, mẫu báo cáo |
| 06/11/2026 | Tạo từ một ca thật. Mới có 1 lần chạy thật, người dùng yêu cầu làm skill ngay | v1 |

## Skill này phải tự tốt lên
1. **Eval sau mỗi lần chạy.** Thiếu bước nào thì sửa thẳng file này và thêm một dòng sổ.
2. **Thi thoảng lookup để update.** Tên bot, tên menu Cloudflare, loại rich result Google hỗ trợ đổi theo thời gian. Danh sách đã vài tháng tuổi thì kiểm lại ở tài liệu gốc.
3. **Có model mạnh hơn thì chạy lại ca thử.** Dòng nào không còn cần thì bỏ.
4. **Không biết thì hỏi người**, đừng đoán.
