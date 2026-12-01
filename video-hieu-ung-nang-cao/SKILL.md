---
name: video-hieu-ung-nang-cao
description: Hiệu ứng dựng nâng cao bằng một script - tăng/giảm tốc, speed ramp, đóng băng khung hình (freeze), phát ngược, lặp đoạn, J-cut / L-cut (tiếng vào trước hoặc kéo sang cảnh sau), chia đôi màn hình (split screen), hình trong hình (PiP), tách nền xanh (chroma key) ghép nền mới, so sánh trước/sau (before/after wipe). Hình và tiếng luôn đồng bộ. Dùng khi người dùng nói "tăng tốc / chậm lại / slow-mo / speed ramp", "đóng băng khung hình", "phát ngược", "lặp lại đoạn này", "J-cut L-cut", "chia đôi màn hình", "PiP", "xoá phông xanh", "trước và sau".
---

# Hiệu ứng nâng cao

Script `scripts/adv.py` (ffmpeg). Mọi lệnh ghi file mới, không sửa file gốc; xuất h264 crf 18 + aac.

```bash
A="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-hieu-ung-nang-cao/scripts/adv.py"
python -I $A speed   in out --from 5 --to 9 --factor 2        # 0.25–4x; tiếng đổi tốc độ giữ cao độ
python -I $A ramp    in out --from 5 --to 9 --f0 1 --f1 3     # tốc độ đổi dần (10 bước mượt)
python -I $A freeze  in out --at 7.5 --dur 1.2                # giữ 1 khung, tiếng im, video dài thêm --dur
python -I $A reverse in out --from 5 --to 8                   # ngược cả hình và tiếng
python -I $A loop    in out --from 5 --to 6.5 --times 3
python -I $A jlcut   A.mp4 B.mp4 out --lead 0.6 --mode j|l
python -I $A split   in1 in2 out --layout v|h                 # v: trên/dưới (9:16), h: trái/phải (16:9)
python -I $A pip     main small out --pos br|tr|tl|bl --scale 0.3 --from 2 --to 8
python -I $A chroma  fg bg out --color 0x00ff00 --sim 0.18 --blend 0.08   # bg: ảnh hoặc video
python -I $A beforeafter before after out --dur 3             # quét trái→phải
```

## Quy tắc dùng
- **Thời gian (speed/ramp/freeze/reverse/loop)** đổi độ dài video → mọi mốc thời gian phía sau dịch. Làm bước này **trước** zoom/chữ/phụ đề và chạy lại phân cảnh (`video-thu-thap-phan-canh`) trên bản mới. Lệnh in `dur` mới.
- Slow-mo thật cần nguồn ≥60fps; nguồn 30fps làm chậm bằng `--factor 0.5` sẽ hơi giật (chấp nhận được ≤0.5x).
- **J-cut** (`--mode j`): tiếng B vào trước `--lead` giây khi hình vẫn là A. **L-cut** (`--mode l`): tiếng A kéo sang hình B. Dùng ở chuyển ý trong phỏng vấn/đối thoại; clip B bị bỏ `lead` giây đầu hình (J) hoặc đầu tiếng (L), nên clip B cần dư ≥ `lead` giây.
- **Chroma key:** nền xanh phải đều; tăng `--sim` (0.2–0.3) nếu còn viền xanh, giảm nếu ăn vào da. Chưa có tách nền không phông (dùng RVM của `edit-video-toan-dien/scripts/text3d` cho chữ chìm sau người).
- **Split/PiP/before-after:** giữ tiếng của clip đầu (main/in1); before/after không có tiếng (thêm bằng `video-am-thanh`).
- Mỗi hiệu ứng làm có chủ đích (nhấn ý, chuyển ý). Lạm dụng freeze/reverse/ramp làm video rối; tối đa 1–2 hiệu ứng thời gian mỗi 15 giây.
- Xem ≥3 khung (trước, giữa, sau) và kiểm `dur` rồi mới giao; **chưa nghe bằng tai** (đặc biệt chỗ J/L-cut và tiếng đổi tốc độ).

## Chưa có (nói rõ với người dùng)
Match cut, match on action, multi-camera đồng bộ, parallax, motion tracking: là phán đoán hình ảnh hoặc cần xử lý riêng; em đề xuất điểm cắt cho người dùng duyệt thay vì tự động hoàn toàn.
