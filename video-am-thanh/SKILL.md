---
name: video-am-thanh
description: Xử lý âm thanh video trọn gói - khử ồn nền (cả khử ồn AI), EQ giọng nói, nén dải động, de-ess, cân âm lượng, nhạc nền tự hạ khi có giọng (ducking), chuẩn -14 LUFS hai lượt; GIỌNG ĐỌC TIẾNG VIỆT OFFLINE (~30 giọng, nhân bản giọng từ 3-8s mẫu), tách giọng khỏi nhạc, phụ đề khớp từng chữ, cắt khoảng lặng tự động, kho 611 hiệu ứng âm thanh + 114 bài nhạc nền CC0, tạo nhạc mới bằng AI. Hình giữ nguyên. Dùng khi người dùng nói "xử lý âm thanh", "khử ồn", "giọng rõ hơn", "chuẩn âm lượng", "thêm nhạc nền", "ducking", "giọng đọc", "lồng tiếng", "đọc kịch bản", "nhân bản giọng", "tách giọng", "tách nhạc", "phụ đề chuẩn từng chữ", "cắt khoảng lặng", "tìm hiệu ứng âm thanh", "SFX", "nhạc không bản quyền", "tạo nhạc", hoặc là bước âm thanh trong mọi bộ edit video.
---

# Âm thanh

Script `scripts/audio.py` (ffmpeg). Đường dẫn gốc: `D:\EDIT VIDEO CLAUDE\SKILLS-AI\video-am-thanh\scripts\audio.py` (hoặc qua `~/.claude/skills/video-am-thanh`).

```bash
python -I audio.py master in.mp4 out.mp4 [--preset voice|soft|none] [--lufs -14] [--music nhac.mp3 --music-db -24]
python -I audio.py measure file.mp4
```
- `voice` (mặc định): lọc ù <80Hz → khử ồn nền → bớt đục 250Hz, tăng rõ 3.2kHz → nén 3:1 → de-ess. `soft`: nhẹ hơn cho giọng đã sạch. `none`: chỉ chuẩn âm lượng.
- Chuẩn âm lượng hai lượt (đo rồi áp), mục tiêu −14 LUFS, true peak −1.5 dB. In ra "Trước → Sau" để kiểm.
- `--music`: nhạc lặp lại, hạ tự động khi có giọng (sidechain), `--music-db` −24 là nền nhẹ; −20 nếu muốn rõ nhạc hơn.

## Quy tắc
- Chỉ dùng nhạc người dùng có quyền (file của họ, hoặc nhạc không bản quyền). Không tự tải nhạc có bản quyền.
- Khử ồn mạnh làm giọng "nước". Nghe bản `soft` nếu giọng bị méo. Em chưa nghe được bằng tai: nhắc người dùng nghe lại.
- SFX và beat sync: dùng engine SFX của `edit-video-sub-va-hieu-ung` (đã gắn mốc chữ); `edit-video-toan-dien/scripts/add_music.py` cho nhạc nền theo nhịp.
- Làm bước này TRƯỚC phủ chữ nếu cắt ghép đã xong; sau cắt ghép, vì mốc âm đổi.

## Foley / hiệu ứng âm thanh (foley.py)
Âm thanh mô phỏng tạo bằng code (không bản quyền, không cần thư viện âm), đặt đúng mốc thời gian, hình giữ nguyên:
```bash
F="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-am-thanh/scripts/foley.py"
python -I $F list                                   # whoosh hit click pop riser knock footstep ding swipe typing drop
python -I $F make whoosh out.wav [--dur 0.7]
python -I $F place in.mp4 events.json out.mp4
# events.json: [{"t":1.2,"type":"whoosh","gain":-9},{"t":3.4,"type":"footstep","gain":-12},{"t":5,"type":"riser","dur":1.5}]
```
- Gắn SFX với hành động thật (chữ xuất hiện = pop/click, chuyển cảnh = whoosh, đóng/gõ = knock/typing, bước chân = footstep); **không phát SFX liên tục** làm át giọng. `gain` −8…−14 dB là vừa; bước `place` đã có bộ giới hạn đỉnh.
- Foley tổng hợp nghe "điện tử", không thay âm thanh thật quay hiện trường. Cần âm thật (cửa, đồ vật cụ thể): dùng file của người dùng. Em chưa nghe lại được bằng tai: nhắc người dùng nghe.
- Chạy `audio.py master` sau `place` để chuẩn âm lượng cuối.

## Nhạc nền tự tạo, SFX tự đặt, sửa phụ đề, làm sạch voice-over (music.py)
```bash
M="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-am-thanh/scripts/music.py"
python -I $M gen out.wav --dur 30 [--bpm 100] [--mood calm|upbeat|epic|dark] [--key C]    # nhạc nền vòng lặp, không bản quyền
python -I $M sfx-auto items.json [plan_fx.json] --out events.json                          # tự đặt SFX theo chữ/ảnh hiện, chuyển cảnh (cách nhau ≥0.35s)
python -I $M srtfix words.json out_words.json --dict fixes.json [--srt out.srt]            # sửa chính tả theo từ điển + gắn cờ từ độ tin cậy thấp (<0.5)
python -I $M vo-clean voice.m4a out.m4a [--min-gap 0.5]                                    # cắt khoảng lặng dài + khử ồn + -14 LUFS
```
- Nhạc tạo bằng code (hợp âm, bass, trống nhẹ): nghe đơn giản/điện tử, hợp làm nền thấp (−22…−26 dB với `audio.py master --music`); không thay nhạc sáng tác. Em chưa nghe bằng tai: người dùng nghe lại.
- `srtfix`: `words.json` từ `ingest.py` nay có trường `prob` (độ tin cậy từng từ). Từ điển khớp không phân biệt hoa thường/dấu, ví dụ `{"claud code":"Claude Code"}`. Các từ bị cờ phải nghe lại, không tự đoán.
- `vo-clean` chỉ nhận file âm thanh; voice-over trong video: tách tiếng trước (`ffmpeg -vn`), làm sạch rồi ghép lại; mốc hình phải cắt tương ứng nếu độ dài đổi.

## Âm thanh AI + kho CC0 (am_thanh_ai.py)
Một lệnh cho mọi công cụ mới. Chạy bằng Python hệ thống; phần nặng tự chạy trong `TOOLS\am-thanh-ai\.venv` (bản GPU) hoặc `.venv-cpu` (bản laptop, tự chọn) và `TOOLS\ACE-Step-1.5\.venv`.
**Bản laptop/chia sẻ không có ACE-Step** (`nhac-ai` báo thiếu): dùng kho nhạc CC0 hoặc `music.py gen`. Trên CPU: giọng VieNeu ~2× thời gian thực; `tach`, `phu-de` chậm hơn GPU nhiều lần (video 10 phút có thể mất 10-20 phút) — báo trước cho người dùng.
```bash
A="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-am-thanh/scripts/am_thanh_ai.py"
python -I $A giong-list                                         # ~30 giọng Việt có sẵn (Mai Anh, Minh Quân, Ngọc Huyền...)
python -I $A giong "Xin chào các bạn" vo.wav --giong "Mai Anh"  # hoặc @kichban.txt; --mau giong_toi.wav để nhân bản giọng; --gpu cho nhanh
python -I $A tach video.mp4 tach/                               # -> tach/giong.wav + tach/nhac.wav (Demucs)
python -I $A khu-on in.mp4 out.mp4 [--muc 30]                   # khử ồn AI (DeepFilterNet); video vào -> video ra, hình giữ nguyên
python -I $A phu-de in.mp4 pd/                                  # WhisperX: .srt + .json mốc TỪNG CHỮ (căn theo sóng âm)
python -I $A cat-lang in.mp4 out.mp4 [--margin 0.2s]            # auto-editor: cắt khoảng lặng tự động
python -I $A sfx "chuyển cảnh"                                  # tìm trong 611 SFX CC0 (Kenney): click, whoosh, impact, coin, laser...
python -I $A nhac [hài|vui|hùng tráng|rùng rợn|lãng mạn|nền phim|điện tử|dân tộc|thư giãn]   # 114 bài nhạc CC0 (FreePD)
python -I $A nhac-ai "calm lofi piano, warm" bg.wav --dur 30   # ACE-Step tạo nhạc mới (cần card NVIDIA; lần đầu tự tải model ~ vài GB)
```
**Chọn công cụ:**
- **Giọng đọc:** mặc định vẫn dùng Edge TTS của engine giải thích (online, ổn định). Dùng VieNeu khi cần **offline**, **nhân bản giọng người dùng** (`--mau`, file 3-8s sạch), hoặc giọng tự nhiên có cảm xúc (`[cười]`, `[hắng giọng]` trong câu). Chỉ nhân bản giọng **của chính người dùng hoặc người đã đồng ý**.
- **Khử ồn:** `audio.py master --preset voice` cho ồn nhẹ; `khu-on` (AI) cho ồn nặng (quạt, xe, quán). Sau đó vẫn chạy `audio.py master --preset none` để chuẩn −14 LUFS.
- **Phụ đề:** `ingest.py` (faster-whisper) đủ cho đa số; `phu-de` khi chữ karaoke bị lệch hoặc video dài. Model `large-v3-turbo` tự tải lần đầu (~1.6 GB).
- **SFX:** ưu tiên kho CC0 (`sfx`), thiếu thì MCP **sfxmint** (đã khai báo trong `D:\EDIT VIDEO CLAUDE\.mcp.json`, miễn phí, 20 lượt tải/ngày, CC0), cuối cùng `foley.py` (tổng hợp bằng code).
- **Nhạc nền:** ưu tiên kho CC0 (`nhac`) → `nhac-ai` khi cần nhạc riêng đúng không khí → `music.py gen` (đơn giản, không cần GPU). Trộn bằng `audio.py master --music <file> --music-db -24`.
- `tach`: lấy giọng sạch từ video có nhạc nền để dựng lại với nhạc khác; chỉ với video người dùng có quyền.

**Giấy phép (đều cho phép chia sẻ lại):** VieNeu-TTS Apache-2.0 · Demucs MIT · WhisperX BSD-2 · DeepFilterNet MIT/Apache · auto-editor Unlicense · ACE-Step MIT (nhạc tạo ra dùng thương mại được) · Kenney SFX CC0 · FreePD CC0 · SFXMint CC0. Chi tiết: `TU-LIEU\SFX\kenney\*\License.txt`, `TU-LIEU\NHAC\freepd\LICENSE-CC0.txt`.
Em chưa nghe được bằng tai: luôn nhắc người dùng nghe lại giọng đọc/nhạc trước khi xuất bản.
