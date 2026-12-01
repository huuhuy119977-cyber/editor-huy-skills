---
name: video-xuat-ban-qc
description: Xuất bản đa nền tảng và kiểm soát chất lượng - đổi khung 9:16, 1:1, 4:5, 16:9 (cắt hoặc nền mờ), tối ưu codec/bitrate, xuất phụ đề SRT, vùng an toàn chống bị giao diện che chữ, kiểm tra thành phẩm (giải mã, khung, âm lượng, khoảng lặng, khung đen, hình đứng yên), gom gói bàn giao + nguồn ảnh. Dùng khi người dùng nói "xuất bản", "xuất 1:1/4:5", "kiểm tra video", "QC", "bàn giao", "xuất phụ đề", hoặc ở bước cuối mọi bộ edit video.
---

# Xuất bản + QC + bàn giao

Hai script trong `scripts/`:

```bash
python -I export.py fmt in.mp4 out.mp4 --ratio 9:16|1:1|4:5|16:9 [--fit blur|crop] [--fps 30] [--crf 18]
python -I export.py srt words.json out.srt [--max-words 6]       # words.json từ video-thu-thap-phan-canh
python -I export.py safe 9:16                                    # vùng an toàn (đáy 22%, phải 14% cho 9:16)
python -I export.py handover <thư_mục_dự_án> final.mp4           # gói BAN_GIAO + NGUON_ANH.txt
python -I qc.py final.mp4 --ratio 9:16 [--lufs -14] [--snap DIR] [--json qc.json]
```
- `fmt --fit blur`: giữ nguyên hình, nền là bản mờ phóng to (đổi khung mà không cắt người). `--fit crop`: lấp đầy, cắt mép; dùng khi nguồn cùng tỉ lệ hoặc chủ thể ở giữa. Xuất h264 high + AAC 48kHz + faststart.
- `qc.py` trả `PASS/WARN/FAIL` (mã thoát 1 nếu FAIL): lệch tỉ lệ = FAIL, thấp hơn chuẩn 1080 = WARN; LUFS ngoài ±1.5 = WARN; khoảng lặng >1.5s, khung đen, hình đứng yên >2s = WARN (khung đen có thể là dip chủ ý).
- `--snap` trích 8 khung. **QC tự động không thay việc xem ảnh**: Read các khung, kiểm chữ đọc được, không đè mặt/vùng bị che, dấu tiếng Việt đúng.

## Quy tắc
- Đặt chữ trong vùng an toàn của khung đích (chạy `safe` để biết). Đổi khung xong mà chữ đã phủ rồi thì phủ lại theo khung mới, đừng cắt chữ.
- Nền tảng: TikTok/Reels/Shorts 9:16 · Feed Facebook 4:5 hoặc 1:1 · YouTube 16:9. Một nội dung nhiều nền tảng thì xuất từ bản master 1080p, không xuất từ bản đã nén.
- `handover` ghi giấy phép ảnh tải ngoài; dán vào mô tả video khi cần ghi nguồn.
- Không đăng lên mạng xã hội thay người dùng.

## Xuất tối ưu theo nền tảng (platform.py)
```bash
python -I "D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-xuat-ban-qc/scripts/platform.py" list
python -I platform.py preset in.mp4 out.mp4 --platform tiktok|reels|shorts|youtube|youtube4k|facebook|zalo [--max-mb N] [--fit blur|crop]
```
Đặt khung/fps/bitrate theo nền tảng, tự tính bitrate để vừa giới hạn dung lượng (báo ĐẠT/VƯỢT). Thông số là mức tham khảo phổ biến: đối chiếu hướng dẫn hiện hành của nền tảng.
