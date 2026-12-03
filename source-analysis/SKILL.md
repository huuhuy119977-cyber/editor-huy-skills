---
name: source-analysis
description: Phân tích và chọn lọc source của một dự án video (Agent Edit Video Editor Huy) - kiểm file đọc được, phân loại, chia cảnh có mã S001…, phiên âm có mốc thời gian, dò khoảng lặng / nói vấp / hình mờ, tối / cảnh trùng hình giữa các file, trích ảnh đại diện, gắn Tag theo nội dung, sản phẩm, bối cảnh, mục đích, rồi lưu danh mục để Storyboard và editor-huy dùng lại không phải phân tích lại. Dùng khi anh đưa thư mục source / video thô / cảnh trám và nói "phân tích source", "lọc source", "xem có những cảnh gì", "lập danh mục cảnh", "gắn tag source", hoặc ở bước đầu trước khi lập Storyboard / dựng.
---

# Skill phân tích và chọn lọc source

Người dùng nói tiếng Việt, xưng "anh"; em xưng "em". Skill 01 của hậu kỳ (trang 05 trong `D:\Editor Huy\planning.md`).
**Không xoá, không sửa, không di chuyển source.** Đề xuất chỉ là gợi ý: Giữ / Xem lại / Minh hoạ / Bỏ khi dựng.

## Đầu vào
- Thư mục source của dự án (thường `VIDEO-GOC\<thương hiệu>\` hoặc `VIEC-DANG-LAM\<dự án>\source\`), có thể gồm video chính, cảnh trám, ảnh.
- Thương hiệu (để lấy tên riêng cần sửa phiên âm từ hồ sơ `D:\Editor Huy\references\brand\<ma>\`).
- Kịch bản `brief\script.md` nếu có (để đối chiếu lời nói với kịch bản).

## Bước 1. Chạy phân tích máy (chạy nền, lâu)
```powershell
& "D:\EDIT VIDEO CLAUDE\TOOLS\Python312\python.exe" -I "D:\EDIT VIDEO CLAUDE\SKILLS-AI\source-analysis\scripts\phan_tich_source.py" "<thư mục source>" --out "<dự án>\brief\analysis" --sua "<chuỗi sửa phiên âm của thương hiệu>"
```
- `--sua`: tên riêng whisper hay nghe sai. Lấy chuỗi đầy đủ ở mục "Sửa phiên âm" trong `uu-dai-va-cau-chu.md` của thương hiệu (HTOP: `Hattop=HTOP;tếp=tệp;giang Việt Nam=ZANG0;vô đỉnh vị=Vua Định Vị;vô định vị=Vua Định Vị`). Gặp tên mới nghe sai, anh xác nhận xong thì thêm vào mục đó.
- `--model small` nếu cần nhanh (mặc định `turbo` = large-v3-turbo, chính xác hơn, CPU ~1–2 phút cho 1 phút lời).
- Chạy lại: file không đổi thì **dùng kết quả cũ** và giữ các trường đã gắn tay; thêm `--force` để phân tích lại từ đầu.

Máy tự làm: kiểm đọc được (ffprobe; `.psd`, file hỏng → báo "KHÔNG đọc được"), phân loại video / ảnh / âm thanh, chia cảnh (đổi cảnh hình + ngắt câu, 2–8 giây), phiên âm từng từ, bỏ câu "nghe ảo" khi chỉ có nhạc (vd. "Hãy subscribe cho kênh…"), dò khoảng lặng, nói vấp (cùng cụm 3 từ lặp trong 6 giây), tiếng ừ/à, lời nghe không rõ, hình mờ, hình tối, cảnh trùng hình giữa các file.

## Bước 2. Em tự xem và gắn Tag (bắt buộc, máy không làm thay được)
1. Xem `contact_Fxx.jpg` của **mọi file** (mã cảnh màu vàng = có cờ) và đọc `transcript\Fxx.txt`.
2. Đối chiếu lời với hình. Ghi rõ chỗ **lời nói một đằng, hình một nẻo** (vd. nói về thời trang mà hình là bàn sản phẩm → gợi ý trám).
3. Viết `tags-em-gan.json` rồi chạy:
   ```powershell
   & "D:\EDIT VIDEO CLAUDE\TOOLS\Python312\python.exe" -I "D:\EDIT VIDEO CLAUDE\SKILLS-AI\source-analysis\scripts\gan_tag.py" "<dự án>\brief\analysis" "<dự án>\brief\analysis\tags-em-gan.json"
   ```
   Khoá được dùng: `noi_dung` (mô tả hình, có thể kèm lời), `tags_ai` (loại hình, sản phẩm, nhân vật, bối cảnh, mục đích), `ghi_chu`, `de_xuat_tay`. Gắn theo khoảng được: `"S001-S027": {...}`.
4. Bộ Tag nên dùng:
   - **Loại hình:** người nói (ngồi/đứng), cận sản phẩm, thao tác, người mẫu, KOL, bao bì, ghi màn hình, ảnh.
   - **Sản phẩm / nhóm:** theo hồ sơ thương hiệu (vd. granola Nhật, cơm cháy, thời trang ZANG0, nhóm Ăn/Mặc/Làm đẹp).
   - **Bối cảnh:** tường logo, phòng họp, bếp, ngoài trời…
   - **Mục đích trong mạch:** Hook, gọi đúng người, quyền lợi, bằng chứng, CTA…
5. Không nghe được bằng tai: nói rõ là em chỉ đọc phiên âm và xem ảnh đại diện.

## Đầu ra (trong `<dự án>\brief\analysis\`)
| File | Dùng cho |
|---|---|
| `danh-muc-source.md` | Anh đọc: bảng file + bảng cảnh (Đề xuất · Cảnh · File và thời gian gốc · Nội dung · Tag · Cờ) |
| `catalog.json` | Skill Storyboard, `editor-huy` tra cảnh theo mã / Tag |
| `transcript\Fxx.txt`, `words\Fxx.json` | Lời theo câu và từng từ (cùng định dạng `words.json` của `video-thu-thap-phan-canh`, dùng thẳng cho phụ đề `hien_thi.py`) |
| `thumbs\Sxxx.jpg`, `contact_Fxx.jpg` | Ảnh đại diện, bảng ảnh |

## Báo anh
Gửi tóm tắt: số file (file nào không đọc được), số cảnh, cảnh cần xem lại và lý do, chỗ lời và hình lệch nhau, cảnh có người nổi tiếng (quyền dùng?), tên riêng nghe chưa rõ **[?]**. Hỏi anh những mục **[?]**; không tự đoán.

## Giới hạn đã biết
- Phiên âm máy vẫn có thể sai tên riêng: luôn đọc lại, sửa bằng `--sua` hoặc ghi **[?]**.
- Dò nói vấp chỉ bắt được lặp cụm từ gần nhau; câu nói sai nghĩa, nói ngọng phải nghe mới biết.
- Hình mờ / tối / trùng đo trên ảnh đại diện giữa cảnh, không phải toàn bộ cảnh.
- File không có luồng âm thanh (vd. cảnh trám tải về) được ghi "không tiếng": dùng làm cảnh trám, không lấy lời.
