# Nguồn dữ liệu thật (miễn phí) và script đi kèm

Mở ở bước 1 (nối dữ liệu) và bước 9 (theo dõi). Mọi nguồn dưới đây miễn phí. Key và token chỉ đặt trong biến môi trường hoặc file ngoài repo, không in ra, không commit. Người dùng tự tạo key và tự đăng nhập; agent không tạo tài khoản thay.

## Bảng tra

| Câu hỏi marketing | Script | Cần gì (miễn phí) |
|---|---|---|
| Trang nào hiện nhiều mà ít người bấm, mất bao nhiêu lượt nhấp, bao nhiêu tiền | `gsc_insights.py` | Search Console (OAuth) hoặc CSV; tiền: GA4 (OAuth) hoặc CSV doanh thu theo trang |
| Mỗi trang đang giữ từ khoá nào, trang nào giành từ khoá của nhau | `gsc_insights.py` (`keyword_map`, `cannibalisation`) | như trên |
| Title nào nên viết lại trước | `gsc_insights.py` (`title_candidates`) | như trên |
| Top 3 Google cho truy vấn bán hàng là loại trang gì, mình thiếu gì | `serp_compare.py` | URL top 3 do người hoặc công cụ tìm web của agent lấy. Không cào Google |
| AI có nhắc, có trích dẫn thương hiệu không, tuần này so với tuần trước | `ai_visibility.py` | `GEMINI_API_KEY` (gói miễn phí) và/hoặc `--manual` để người tự hỏi ChatGPT, Perplexity, AI Overview |
| Ai đang dẫn link tới site | `bing_links.py` | `BING_WMT_API_KEY` |
| Sản phẩm có đủ điều kiện lên tab Shopping miễn phí không | `merchant_check.py` | không cần gì |
| Deploy vừa rồi có làm hỏng SEO không | `monitor.py` | không cần gì; báo Telegram nếu có `SEO_TELEGRAM_BOT_TOKEN` + `SEO_TELEGRAM_CHAT_ID` |
| Sửa xong có hiệu quả không | `impact.py` | Search Console (OAuth) + file `changes.csv` |
| Bài trên YouTube, TikTok, Instagram, X hiện trên Google bằng truy vấn nào | không có script, xem Search Console | platform property (mục dưới), người dùng tự thêm |
| Tốc độ người dùng thật (số Google dùng) | `field_speed.py` | `GOOGLE_API_KEY` (không key thì hạn mức chung hay hết, HTTP 429) |

Chạy mọi script với `python3 -X utf8 "SKILL_DIR/scripts/<tên>.py" --help` để xem tham số (Windows: `python`).

## Google: Search Console + GA4 (một lần, khoảng 10 phút, người dùng tự làm)

1. Vào console.cloud.google.com, tạo project (miễn phí, không cần thẻ).
2. "APIs & Services" (API và dịch vụ) → "Enable APIs" (bật API): **Google Search Console API**, **Google Analytics Data API**, **PageSpeed Insights API**.
3. "OAuth consent screen" (màn hình xin quyền): loại External, thêm email của chính mình vào "Test users" (người thử).
4. "Credentials" (thông tin xác thực) → "Create credentials" → "OAuth client ID" → loại **Desktop app** → tải file JSON. Đặt ngoài mọi repo, vd `~/.seo-geo-audit/oauth-client.json`.
5. Cũng ở "Credentials" → "API key" → giới hạn key chỉ cho PageSpeed Insights API.
6. Đặt biến môi trường (PowerShell, chỉ máy mình):
   ```powershell
   [Environment]::SetEnvironmentVariable("GOOGLE_OAUTH_CLIENT", "$env:USERPROFILE\.seo-geo-audit\oauth-client.json", "User")
   [Environment]::SetEnvironmentVariable("GOOGLE_API_KEY", "<dán key>", "User")
   ```
   macOS, Linux (zsh/bash): thêm vào `~/.zshrc` (hoặc `~/.bashrc`):
   ```bash
   export GOOGLE_OAUTH_CLIENT="$HOME/.seo-geo-audit/oauth-client.json"
   export GOOGLE_API_KEY="<dán key>"
   ```
   Mở terminal mới. Lần đầu chạy `gsc_insights.py` trình duyệt bật lên xin quyền **chỉ đọc**; token lưu ở `~/.seo-geo-audit/google-token.json`.
7. Tài khoản Google đó phải có quyền xem property Search Console (loại Domain: `sc-domain:example.com`) và property GA4 (số ở Admin → Property details).

Không có OAuth: Search Console → Hiệu suất → Xuất → CSV. File xuất từ giao diện không có cặp truy vấn-trang, nên bản đồ từ khoá và ăn thịt từ khoá sẽ thiếu; ghi rõ trong báo cáo.

## Search Console cho kênh mạng xã hội (platform property)
Từ 07/2026 Search Console có loại property mới cho kênh mạng xã hội và video, gọi là platform property (thuộc tính nền tảng). Nó cho xem bài trên kênh được tìm thấy trên Google Search bằng truy vấn nào: lượt nhấp, lượt hiện, CTR, vị trí, theo từng bài. Có ích để xây thực thể đa kênh: biết kênh nào Google đang cho hiện.

- Nền tảng hỗ trợ (theo tài liệu Google): **Instagram, TikTok, X, YouTube**. Threads và Facebook **chưa** có trong tài liệu chính thức, đừng hứa với người dùng.
- Người dùng tự làm: search.google.com/search-console/welcome (hoặc ô chọn property → "Add property" (Thêm property)) → bấm "Add" (Thêm) cạnh nền tảng → làm theo bước xác minh và cấp quyền → "Go to property" (Đến property). Mỗi tài khoản kênh thêm một lần. Dữ liệu vài ngày sau mới có.
- Giới hạn: chỉ số trên Google Search (và Discover, Google News nếu có), không phải lượt xem trong app. Tính năng mở dần, có thể chưa có ở mọi tài khoản. Mất kết nối thì phải xác minh lại.
- Nguồn: developers.google.com/search/blog/2026/07/search-console-social-video-platforms · developers.google.com/search/blog/2026/07/platform-properties-social-video-guide · support.google.com/webmasters/answer/17148418 · hướng dẫn phân tích: developers.google.com/search/docs/monitor-debug/analyze-social-video-content (kiểm ngày 01/12/2026).

## Gemini (đo hiện diện trên AI)
aistudio.google.com → Get API key → `GEMINI_API_KEY`. Gói miễn phí có giới hạn mỗi phút và mỗi ngày, script tự nghỉ 4 giây giữa câu. Tên model và hạn mức đổi theo thời gian: lỗi 404 model thì truyền `--model` mới. Kết quả chỉ đại diện cho Gemini có Google Search, không đại diện cho ChatGPT hay Perplexity: dùng `--manual` cho các app đó, mỗi tuần cùng bộ câu hỏi.

Bộ câu hỏi: 20–50 câu khách thật sẽ hỏi, chia ba nhóm: tìm hiểu ("muối kali có tốt không"), so sánh ("áo gia đình noel loại nào tốt", "X alternative"), mua ("mua áo in tên gia đình ở đâu"). Không đổi câu giữa các tuần, nếu không số không so được.

## Bing Webmaster
bing.com/webmasters → thêm site (nhập từ Search Console một bấm) → Settings → API access → tạo key → `BING_WMT_API_KEY`. Bing cũng cấp dữ liệu cho Copilot và nhiều trợ lý AI, nên gửi sitemap ở đây có ích cho GEO.

## Telegram (cảnh báo từ `monitor.py`)
Dùng bot sẵn có. Đặt `SEO_TELEGRAM_BOT_TOKEN`, `SEO_TELEGRAM_CHAT_ID` trong biến môi trường người dùng. Chạy hằng tuần và sau mỗi deploy: thêm vào bước cuối script deploy, hoặc Task Scheduler (Windows) / cron. Đặt lịch là thay đổi hệ thống: hỏi người dùng trước.

## Google Merchant Center
merchants.google.com (miễn phí) → xác minh tên miền → bật "free listings". Nguồn sản phẩm: "từ trang web" (dựa vào Product JSON-LD, cần `Offer` một giá hoặc `ProductGroup` + `hasVariant`) hoặc feed từ plugin Woo. `merchant_check.py` kiểm phía trang; lỗi phía feed xem trong Merchant Center → Diagnostics. Kiểm lại yêu cầu ở tài liệu Google (merchant listing structured data) trước khi sửa code.
