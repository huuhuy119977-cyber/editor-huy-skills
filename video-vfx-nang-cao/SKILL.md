---
name: video-vfx-nang-cao
description: VFX và chuyển động nâng cao cho video - motion blur, glitch (tách kênh màu + nhiễu), rung máy (shake), vignette, hiệu ứng tia sáng/light leak, hạt phim (grain), logo animation (nảy pop, trượt, mờ dần), parallax tách người khỏi nền cho chiều sâu. Hình đổi, tiếng giữ nguyên. Dùng khi người dùng nói "motion blur", "hiệu ứng glitch", "rung màn hình", "vignette", "tia sáng", "hạt phim/film grain", "logo chuyển động", "logo xuất hiện", "parallax", "tạo chiều sâu", "VFX".
---

# VFX & chuyển động nâng cao

Script `scripts/vfx.py` (ffmpeg; parallax dùng thêm RVM của `edit-video-toan-dien/scripts/text3d/matte.py`). Ghi file mới, không sửa file gốc. Làm việc trên ổ D (`TMP`/`TEMP` → `D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp`).

```bash
V="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-vfx-nang-cao/scripts/vfx.py"
python -I $V motionblur in out [--frames 3]
python -I $V glitch   in out --t0 2 --t1 2.7 [--amp 10]
python -I $V shake    in out --t0 3 --t1 4.2 [--amp 14]
python -I $V vignette in out [--strength 0.6]
python -I $V leak     in out --t0 1 --t1 4 [--color ffb060]
python -I $V grain    in out [--amount 12]
python -I $V logo     in out --logo logo.png --t0 0.5 --t1 6 [--pos tr|tl|br|bl|center] [--size 0.2] [--anim pop|slide|fade]
python -I $V parallax in out [--mask mask.mp4] [--amp 22] [--bg-zoom 1.1]
```

## Cách dùng đúng
- **Chọn có chủ đích:** glitch/shake đúng nhịp nhấn (đổi ý, từ khoá mạnh, beat), ≤1 lần mỗi 8–10 giây; leak ở chuyển cảnh/cảm xúc; vignette + grain làm màu điện ảnh nhẹ; không chồng nhiều hiệu ứng cùng lúc.
- **Motion blur:** trộn khung liên tiếp (`--frames` 2–5); chỉ hợp video chuyển động nhanh, làm mờ chữ nếu áp sau khi đã phủ chữ → áp **trước** chữ.
- **Logo animation:** logo PNG nền trong suốt; `pop` nảy 0,45 s, `slide` trượt từ trên xuống, `fade` hiện/ẩn mờ. Logo thương hiệu mặc định nằm ở `video-bo-nhan-dien` (`brand.py logo`).
- **Parallax:** tách người bằng RVM rồi cho nền trôi chậm còn người ngược chiều nhẹ → cảm giác 3D. Tách người chạy CPU nên **chậm (video 8 giây mất vài phút)**: nên chạy nền, hoặc dùng lại `mask.mp4` đã có (`--mask`) từ chữ chìm sau người. Nền được phủ nhoè ở chỗ người đứng để khỏi lộ người thứ hai khi nền dịch, nên **quanh người có quầng nhoè mờ nhìn thấy được** (đã thử: quầng mỏng, rõ hơn khi --amp lớn; giữ --amp ≤ 22 và chỉ dùng cho đoạn ngắn). Viền tóc/tay nhanh có thể lem; luôn xem ≥4 khung. Không có độ sâu thật của cảnh: là hiệu ứng hai lớp, không phải 3D đầy đủ.
- Thứ tự gợi ý: ổn định/màu → parallax/motion blur → zoom/chuyển cảnh → VFX điểm nhấn → chữ/icon/logo → âm thanh.

## Giới hạn
Không có VFX nặng (khói, lửa, hạt mô phỏng, theo dõi 3D, xoá vật thể); glitch/leak là hiệu ứng lớp phủ ffmpeg. Báo rõ với người dùng và xem ≥3 khung trước khi giao.

## Đồ hoạ chuyển động phủ lên video (anim.py, một lượt từng khung)
```bash
N="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-vfx-nang-cao/scripts/anim.py"
python -I $N textanim in out --text "…" --t0 1 --t1 4 [--anim pop|slide|typewriter|wave|bounce] [--slot upper] [--style bold|pill|serif]
python -I $N kinetic  in out --words words.json [--group 3] [--style bold] [--slot lower]      # chữ nảy theo từng cụm lời nói
python -I $N counter  in out --from 0 --to 1500 --t0 1 --t1 4 [--suffix "+"] [--label "khách hàng"] [--slot upper]
python -I $N bars     in out --data "Trước:30,Sau:85" --t0 1 --t1 6 [--title "Doanh thu"] [--slot center]
python -I $N progress in out [--pos bottom|top] [--color "#FFD400"]        # thanh tiến trình cả video
python -I $N keyframe in out --layer layer.json --keys keys.json            # keyframe vị trí/tỉ lệ/xoay/độ mờ, easing out|in|inout|back
python -I $N mask     base reveal out --shape circle|diamond|wipe --t0 2 --t1 4   # cảnh reveal lộ ra qua hình mở rộng
python -I $N isolate  in out.webm [--shadow] [--mask mask.mp4]              # tách người nền trong suốt (RVM, chậm), có bóng đổ
```
- Số đếm/biểu đồ đặt ở `--slot upper/top`, **không dùng `center`** nếu che mặt người nói (đã gặp).
- `isolate`: `.webm` VP9 alpha nhẹ (≈2,5 MB/8s), `.mov` qtrle rất nặng (≈30 MB/giây): ưu tiên `.webm`. Dùng chồng lên nền mới bằng `overlay`/CapCut/Premiere. Biên tóc/tay nhanh có thể lem.
- Kinetic dùng một lượt từng khung nên video dài vẫn chạy được (khác `video-ky-thuat-chuyen-sau kinetic` sinh items cho overlay).
- Tất cả giữ tiếng gốc; làm trước phủ chữ tĩnh; kiểm ≥4 khung.

## Phụ đề karaoke (anim.py caption)
`python -I anim.py caption in out --words words.json [--style bold|impact|gilroy|poppins|…] [--group 4] [--hl "#FFD400"] [--slot lower]` — nhóm 4 từ, từ đang nói tô màu nhấn, viền đen dễ đọc, đặt vùng dưới (né mặt, trong vùng an toàn 9:16). `words.json` từ `ingest.py` (có độ tin cậy) hoặc `dub.py`; sửa chính tả trước bằng `music.py srtfix`. Whisper hay nghe sai tên riêng/thuật ngữ: **luôn đọc lại phụ đề** (ví dụ đã gặp "khịa").
