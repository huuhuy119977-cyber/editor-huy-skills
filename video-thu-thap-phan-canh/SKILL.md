---
name: video-thu-thap-phan-canh
description: Thu thập video thô và phân cảnh tự động - đọc thông tin video (độ dài, khung, fps), phiên âm tiếng Việt từng từ, dò mốc đổi cảnh hình ảnh, chia thành các cảnh có lời + từ khoá + ảnh xem trước, xuất scenes.json cho các skill sau (footage, zoom, minh hoạ). Dùng khi người dùng gửi video thô, nói "phân cảnh", "chia cảnh", "thu thập video", "lập danh sách cảnh", hoặc ở bước đầu của mọi quy trình edit video nhiều lớp.
---

# Thu thập video thô + phân cảnh

Bước 0 của chuỗi edit nhiều lớp. Đầu ra `scenes.json` là đầu vào của `video-footage-tu-tim`, `video-zoom-chuyen-canh`, `video-minh-hoa-bo-cuc`.

## Chạy

```bash
python -I "$HOME/.claude/skills/video-thu-thap-phan-canh/scripts/ingest.py" "<video.mp4>" [--out DIR] [--model small] [--thr 0.30] [--min 2] [--max 12] [--no-asr]
```
Windows: trước khi chạy làm mới PATH (ffmpeg) và để nguyên `-I` (script tự ép UTF-8 cho console).

Mặc định `--out` = `<tên video>__scenes/` cạnh file gốc. Sinh ra:
- `scenes.json`: `info` (duration, width, height, fps, orientation, has_audio), `visual_cuts`, `scenes[]` = {id, start, end, duration, text, keywords, thumb, visual_cut_at_start}
- `words.json`: từng từ + mốc thời gian (dùng cho sub, đồng bộ minh hoạ)
- `scene_NN.jpg`: ảnh xem trước giữa mỗi cảnh

## Cách phân cảnh
Ranh giới = mốc đổi cảnh hình (ffmpeg `scene` > `--thr`) + chỗ ngắt câu của lời. Đoạn ngắn hơn `--min` giây bị gộp; dài hơn `--max` được chia đều. Video một người nói một góc máy sẽ chia chủ yếu theo ý/câu (đúng ý đồ: mỗi cảnh = một ý để gắn minh hoạ).

## Sau khi chạy
1. Đọc `scenes.json` và **xem vài `scene_NN.jpg`** để biết bối cảnh (người nói, ngoài trời, màn hình...).
2. Với từng cảnh, quyết định cần gì: footage minh hoạ, zoom, chữ/icon. Ghi vào kế hoạch rồi gọi các skill sau.
3. Whisper `small` đôi khi nghe sai tên riêng/thuật ngữ; đọc `text` và sửa trong `scenes.json` trước khi lấy làm chữ hiển thị.
4. Chưa nghe bằng tai: nói rõ điều này khi báo người dùng.

## Yêu cầu
Python 3.12 với `faster-whisper`, ffmpeg/ffprobe trong PATH. Thiếu GPU thì tự chạy CPU (chậm hơn). Video không có tiếng: dùng `--no-asr` (chỉ phân cảnh theo hình).
