---
name: bo-youtube-dai
description: BỘ YOUTUBE DÀI (16:9, 3-60 phút) - đưa video thô người nói trước camera, ra bản dựng hoàn thiện cho YouTube - bỏ khoảng lặng, khử ồn và chuẩn -14 LUFS, chỉnh màu, chuẩn 1920x1080, zoom thưa, thẻ tên chương, lower third, phụ đề SRT, gợi ý chương (mục lục 00:00), thumbnail ứng viên 1280x720 có chữ, khung mô tả YouTube, QC. Dùng khi người dùng nói "edit video YouTube", "video dài", "podcast/bài giảng/review", "làm chương", "làm thumbnail", "mô tả YouTube", "phụ đề cho video dài". Video hướng dẫn quay MÀN HÌNH + Camtasia thì dùng edit-video-dai-youtube.
---

# Bộ YouTube dài

Script `scripts/yt.py`. Nền: các mô-đun âm thanh, màu, xuất bản/QC, zoom, minh hoạ.

## Phân loại trước
| Video | Dùng |
|---|---|
| Người nói trước camera (podcast, bài giảng, review, vlog nói) | **bộ này** |
| Quay màn hình hướng dẫn / có file Camtasia | `edit-video-dai-youtube` (có cổng duyệt) |
| Cần cắt vấp, lặp, nói lại theo ý nghĩa | `edit-video-toan-dien` **trước**, rồi bộ này (`--no-silence-cut` nếu đã cắt) |
| Chỉ cần short từ video dài | `bo-cat-short` |

## Quy trình
1. **Cắt nội dung** (nếu cần) bằng `edit-video-toan-dien` giai đoạn A: bỏ vấp/lặp/nội dung thừa.
2. **Chạy bộ:**
   ```bash
   python -I "D:/EDIT VIDEO CLAUDE/SKILLS-AI/bo-youtube-dai/scripts/yt.py" build "<video>" --dir "<DIR>" [--style doi-thuong|sang|nhanh] [--chapter-min 60] [--name "Tên|Chức danh"] [--no-silence-cut]
   ```
   Chuỗi: cắt khoảng lặng >0.7s (chừa 0.2s thở) → phân cảnh + phiên âm → âm thanh (−14 LUFS) → màu → 1920×1080 (nền mờ nếu nguồn dọc) → zoom thưa (1 mốc/4 cảnh) → thẻ tên chương + lower third → SRT → thumbnail → mô tả → QC 16:9.
   Video >20 phút: phiên âm trên CPU rất lâu: chạy nền và báo ước lượng; có thể chia đoạn.
3. **Duyệt và hoàn thiện (bắt buộc, em làm cùng người dùng):**
   - `chapters.json`: **đặt lại tên chương** (≤5 từ, rõ nghĩa); chương đầu "00:00", ≥3 chương, mỗi chương ≥10s (YouTube mới hiện mục lục). Sửa xong chạy lại `meta`.
   - `phude.srt`: đọc kỹ, sửa tên riêng/thuật ngữ nghe sai trước khi tải lên.
   - `thumbs/`: xem 6 ứng viên, chọn 1; thêm chữ bằng `yt.py thumbs <video> --out DIR --text "≤5 TỪ"`. Mặt rõ, chữ đọc được khi thu nhỏ, không che mặt, không clickbait sai sự thật.
   - `mota_youtube.md`: điền `<<…>>` (tóm tắt, liên kết, từ khoá). Đưa nguồn ảnh/nhạc vào mô tả nếu có.
4. **Xem ảnh kiểm** `DIR/qc/`; kiểm chữ, lower third không đè mặt, đúng khung. Soát giữ chân: `video-marketing-playbook/scripts/retention.py final_youtube.mp4`.
5. **Giao:** video, SRT, thumbnail chọn, mô tả + chương, cảnh báo QC, điều chưa kiểm (**chưa nghe bằng tai**; phiên âm có thể sai chữ). Không đăng YouTube thay người dùng.

## Quy tắc nhịp cho video dài
- Hook 30 giây đầu: nêu lợi ích của cả video + trailer 1 câu hay nhất; không giới thiệu kênh dài.
- Cứ 5–8 giây có một thay đổi nhỏ (zoom nhẹ, chữ nhấn, B-roll, ảnh thẻ), mỗi chương có một điểm nhấn lớn; zoom ≤1.12–1.2, không zoom liên tục.
- Cuối video: CTA 1 hành động + gợi ý video tiếp (màn hình cuối 5–20s nếu cần: `video-minh-hoa-bo-cuc` lower third/ảnh).
- Âm thanh quan trọng hơn hình: khử ồn + chuẩn −14 LUFS là mặc định; nhạc nền nhỏ (`video-am-thanh --music`, −24 dB), chỉ ở đoạn không nói.

## Lưu ý
- Cắt khoảng lặng tự động không hiểu ý: có thể cắt cả nhịp ngập ngừng chủ ý; nghe lại chỗ cắt. Muốn giữ nhịp hơn: `--min 1.0` hoặc `--no-silence-cut`.
- Tên chương tự động chỉ là gợi ý theo từ khoá.
- Nguồn dọc 9:16 đưa lên 16:9 sẽ có nền mờ hai bên; nên quay ngang cho YouTube dài.
- Xuất 4K/HDR, nhiều camera, đồng bộ micro rời: chưa hỗ trợ trong bộ này (multi-cam cần đồng bộ âm thanh riêng).
