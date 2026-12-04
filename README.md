# ai-search-seo: skill SEO + GEO cho Claude Code, đưa web lên Google và ChatGPT

> Đổi tên từ `seo-geo-audit` (04/12/2026). Đã cài bản cũ: xoá thư mục `~/.claude/skills/seo-geo-audit` rồi cài lại.

Skill cho Claude Code: đo rồi sửa SEO và GEO của website bạn đang vận hành, có số trước và sau.

GEO (Generative Engine Optimization) là làm cho trợ lý AI như ChatGPT, Perplexity, Claude tìm thấy, hiểu đúng và trích dẫn trang của bạn.

![Tổng quan skill ai-search-seo v3](docs/overview.png)

**English:** see [README.en.md](README.en.md). An English edition of the skill (`ai-search-seo-en`) is included.

## Skill làm gì

1. Hiểu doanh nghiệp trước: bán gì, cho ai, trang nào cần xếp hạng và bán hàng (trang chiến lược).
2. Đo mốc bằng script chỉ đọc, rồi đo tốc độ bằng Lighthouse.
3. Soát theo checklist A–I (`checklist.md`): kỹ thuật, liên kết nội bộ, on-page, tốc độ, JSON-LD, E-E-A-T, AEO/GEO, SXO, shop/Merchant Center.
4. Xếp lỗi theo tác động kinh doanh thành một bảng duy nhất + 10 việc nên làm trước + mục "cần dữ liệu thêm"; tách riêng dấu hiệu chưa xác nhận và thứ công cụ báo sai.
5. Sửa trong code, đo lại, viết báo cáo.
6. Chỉ deploy khi bạn duyệt, rồi kiểm lại trên web thật.

Skill dừng và hỏi trước khi push, deploy, đổi DNS hay CDN, chặn hoặc mở bot. Nó không tự đăng nhập Search Console hay GA4.

## Cài

Cần Python 3 (script chỉ dùng thư viện chuẩn) và Claude Code hoặc Codex. Muốn đo tốc độ thì thêm Node.js và Chrome hoặc Edge.

**Cách 1. Trong Claude Code (plugin), dễ nhất.** Gõ lần lượt:

```text
/plugin marketplace add luonglb/claude-ai-search-seo-skill
/plugin install ai-search-seo@ai-search-seo
```

Bản tiếng Anh: `/plugin install ai-search-seo-en@ai-search-seo`. Cập nhật: `/plugin marketplace update ai-search-seo`.

**Cách 2. Một dòng lệnh, cài cho cả Claude Code và Codex.** Chạy lại để cập nhật.

Windows PowerShell:

```powershell
irm https://raw.githubusercontent.com/luonglb/claude-ai-search-seo-skill/main/install.ps1 | iex
```

macOS, Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/luonglb/claude-ai-search-seo-skill/main/install.sh | bash
```

Bản tiếng Anh: thêm `$env:SEO_LANG="en";` trước lệnh PowerShell, hoặc `SEO_LANG=en` trước `bash`.

**Cách 3. Nhờ AI tự cài.** Dán vào Claude Code hoặc Codex:

```text
Cài skill ai-search-seo từ https://github.com/luonglb/claude-ai-search-seo-skill theo README (cách 2), kiểm tra máy có Python 3, rồi chạy thử audit cho web của tôi: <tên miền>
```

**Cách 4. git clone (người muốn sửa skill):**

```bash
git clone https://github.com/luonglb/claude-ai-search-seo-skill.git ~/.claude/skills/ai-search-seo
```

## Dùng

Trong Claude Code, gõ `/ai-search-seo` hoặc nói "tối ưu SEO GEO cho web của tôi".

Chạy riêng script:

```bash
python -X utf8 scripts/audit_seo_geo.py https://your-site.example --sample 0 --out audit.json
```

`--sample 0` đo mọi URL trong sitemap. Site lớn thì dùng `--sample 300`.

## Script kiểm gì

- **Toàn site:** `robots.txt`, `llms.txt`, chuyển hướng `http` và `www`, HSTS, `lastmod`, cache.
- **Từng trang:** title, description, canonical, `noindex`, h1, meta keywords, ảnh thiếu alt, tiêu đề dạng câu hỏi, Open Graph, JSON-LD, độ dày nội dung khi chưa chạy JS, dung lượng HTML.
- **Liên kết nội bộ:** trang mồ côi, độ sâu từ trang chủ, số link trỏ đến, link tới chuyển hướng/lỗi/http/URL có tham số, `nofollow` nội bộ, anchor trống hoặc chung chung, trang 404 thật.
- **Đa ngôn ngữ:** hreflang hai chiều, các bản ngôn ngữ có trùng thân bài không.
- **Nội dung lỗi thời (dấu hiệu, không phải lỗi):** năm cũ trong thân bài kèm câu trích để người duyệt, mốc "từ năm/thành lập" tách riêng, `dateModified` quá 12 tháng.
- **Bot AI:** so luật trong `robots.txt` với phản hồi thật khi gửi User-Agent của từng bot.

## Dữ liệu thật (miễn phí, cần bạn tạo key)

Script phụ trong `scripts/`, hướng dẫn tạo key ở [data-sources.md](data-sources.md):

| Script | Trả lời câu hỏi |
|---|---|
| `gsc_insights.py` | Trang nào hiện nhiều mà ít người bấm, mất bao nhiêu nhấp và tiền; bản đồ từ khoá; ăn thịt từ khoá; title nên viết lại |
| `serp_compare.py` | Top 3 cho truy vấn bán hàng là loại trang gì, mình thiếu gì |
| `ai_visibility.py` | AI có nhắc, có trích dẫn thương hiệu không, theo tuần |
| `bing_links.py` | Ai đang dẫn link tới site |
| `merchant_check.py` | Sản phẩm có đủ điều kiện tab Shopping miễn phí không |
| `monitor.py` | Deploy vừa rồi có làm hỏng SEO không (báo Telegram) |
| `impact.py` | Sửa xong có hiệu quả không, so với nhóm đối chứng |
| `field_speed.py` | Tốc độ người dùng thật (CrUX) |

## Giới hạn

- ⚠️ **Chỉ dùng cho site bạn sở hữu hoặc vận hành.** Script gửi request GET bằng User-Agent của các bot AI.
- **User-Agent giả không có IP thật của bot,** nên kết quả bot chỉ là dấu hiệu. Cần xác nhận ở bảng điều khiển CDN.
- **Không hứa thứ hạng hay được AI trích dẫn.** `llms.txt` là chuẩn tự nguyện, chưa chắc bot nào đọc.
- **Phần mềm chen giữa kết nối,** như antivirus, làm sai số tốc độ. Nên đo lại bằng PageSpeed Insights từ máy khác.
- **Mới dùng thật trên 2 site** (sách song ngữ Next.js ~830 trang, shop POD WooCommerce + Next.js 542 trang). Bước 1 đến 4 đã được một agent mới chạy thử. Bước 5 đến 8 rút từ lần làm thật, chưa chạy thử độc lập theo file skill. Tên bot và menu CDN thay đổi theo thời gian, nên hãy kiểm lại với tài liệu gốc.

## Nguồn gốc

Dự án cá nhân, không chính thức, không do Anthropic phát hành hoặc bảo trợ. Ghi công bên thứ ba xem trong [LICENSE](LICENSE).

## Giấy phép

[MIT](LICENSE)
