---
name: video-bo-nhan-dien
description: Bộ nhận diện thương hiệu cho video - lưu tên, màu, font, logo, lời kêu gọi của EDITOR HUY (hoặc thương hiệu khác) rồi dùng đúng ở mọi video - logo chìm (watermark), thẻ mở và thẻ kết có logo + tên + CTA, lower third đúng màu thương hiệu, tạo logo chữ nếu chưa có. Dùng khi người dùng nói "gắn logo", "thẻ kết", "thẻ mở/intro/outro", "logo chìm", "đúng màu/font thương hiệu", "bộ nhận diện", "brand kit".
---

# Bộ nhận diện thương hiệu

Cấu hình: `brand/mac-dinh.json` (tên, màu, font, logo, lời kêu gọi). Script `scripts/brand.py`. Muốn thêm thương hiệu khác: sao chép file JSON, đổi nội dung, gọi `--brand <tên-file>`.

```bash
B="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-bo-nhan-dien/scripts/brand.py"
python -I $B show
python -I $B logo [--force]                                   # tạo logo chữ "TH" nếu chưa có file logo
python -I $B watermark in out [--pos br] [--opacity 0.7]      # logo chìm (9:16: góc né vùng phụ đề)
python -I $B outro in out [--dur 3.5] [--text "…"]            # thẻ kết: logo + EDITOR HUY + CTA
python -I $B intro in out [--dur 1.6]                         # thẻ mở ngắn
python -I $B items --name "Tên|Chức danh"                     # items.json lower third đúng màu → video-minh-hoa-bo-cuc
```

## Mặc định thương hiệu (mac-dinh.json)
- Tên: **EDITOR HUY** · viết tắt TH · khẩu hiệu "Khẩu hiệu của bạn" · CTA "Theo dõi để xem thêm video mới".
- Màu: cam `#FF7A00` (chính), vàng `#FFD400` (nhấn), nền tối `#141414`, trắng.
- Font: Inter Black / SemiBold (hỗ trợ tiếng Việt), Playfair Display Italic cho kiểu sang.

## Quy tắc
- Chỉ dùng tên/logo **do người dùng cung cấp**. Logo "TH" tự tạo chỉ là logo tạm bằng chữ; có logo thật thì chép vào `brand/logo.png` (nền trong suốt) rồi dùng. Không tự gắn logo/tên thương hiệu khác.
- Thẻ mở/kết thêm thời lượng cho video (đã nối audio im lặng cho khớp); làm **sau cùng**, sau khi đã chuẩn âm lượng và QC nội dung; kiểm tra lại độ dài, rồi chạy `video-xuat-ban-qc qc.py`.
- Watermark thường không cần cho short (có logo trong avatar nền tảng); dùng cho video đăng nhiều nơi. Không che mặt/phụ đề.
- Phối với `bo-short-doc` / `bo-quang-cao` / `bo-youtube-dai`: gọi `outro` (và `watermark` nếu cần) ở bước cuối.
