---
name: video-dieu-phoi
description: Điều phối cả chuỗi edit video - nhận một clip, tự phân cảnh, quyết định dùng skill nào ở khâu nào (cắt ghép, footage, zoom/chuyển cảnh, minh hoạ, chữ/phụ đề, nhạc nền) và chạy đúng thứ tự để các lớp không đè nhau. Dùng khi người dùng nói "edit cho anh clip này", "làm trọn bộ", "dùng cả bộ skill", "tự chọn skill phù hợp", "làm combo", hoặc gửi một video mà không nói rõ cần skill nào.
---

# Điều phối edit video

Skill này **không tự edit**, nó chọn và xếp thứ tự các skill khác, rồi chạy. Mỗi lần làm theo 5 bước.

## QUY TẮC Ổ ĐĨA (bắt buộc): mọi thứ chạy trên ổ D
- Skill: `D:\EDIT VIDEO CLAUDE\SKILLS-AI\` (ổ C chỉ giữ liên kết junction).
- **Thư mục làm việc/trung gian/kết quả: `D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\<tên-dự-án>\`** (mọi `--dir`/`--out` trỏ vào đây, KHÔNG dùng thư mục tạm của ổ C hay scratchpad). Video xuất cuối: `D:\EDIT VIDEO CLAUDE\VIDEO-XUAT\` hoặc cạnh video gốc.
- File tạm của script: `D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp` (đặt `$env:TMP`/`$env:TEMP` về đây trước khi chạy; script tự dọn PNG tạm). Xong dự án thì dọn `_tmp` và các `s*_*.mp4` trung gian nếu người dùng đồng ý.
- Cache cũng ở D: `D:\EDIT VIDEO CLAUDE\CACHE\` (mô hình Whisper qua biến người dùng `HF_HOME`, pip qua `pip config global.cache-dir`, npm qua `npm config cache`). Không cài thêm gì lên ổ C ngoài chương trình/gói Python-Node bắt buộc (Python, ffmpeg, node, site-packages vẫn ở C: chương trình cài đặt, không phải dữ liệu làm việc).

## Đường tắt: dùng BỘ theo loại video (ưu tiên)
| Loại video | Bộ |
|---|---|
| Talking-head dọc → short TikTok/Reels/Shorts | **bo-short-doc** (đã hoàn chỉnh, chạy một lệnh `short.py`) |
| Quảng cáo/marketing/bán hàng (hook, lợi ích, CTA, A/B, rút gọn) | **bo-quang-cao** (brief → nhiều phiên bản, có soát lời quảng cáo) |
| Video dài → nhiều short (podcast, livestream, bài giảng) | **bo-cat-short** (gợi ý đoạn hay → duyệt → dựng hàng loạt có hook) |
| YouTube dài, người nói trước camera 16:9 (podcast, bài giảng, review) | **bo-youtube-dai** (bỏ lặng, chương, SRT, thumbnail, mô tả, QC 16:9); quay màn hình/Camtasia → `edit-video-dai-youtube` |
| Giải thích/motion từ chủ đề, link, voice-over (không có video thô) | **bo-giai-thich** (chọn `tao-video-giai-thich-noi-bat` dọc / `tao-video-giai-thich` ngang / `tao-video-motion-graphics`, `tao-video-nguoi-que` cần voice; rồi QC + bàn giao bằng `gt.py finish`) |
Mô-đun dùng chung do bộ tự gọi: `video-am-thanh`, `video-mau-chat-luong`, `video-xuat-ban-qc` (xuất khung, QC, bàn giao), cùng `video-thu-thap-phan-canh`, `video-footage-tu-tim`, `video-zoom-chuyen-canh`, `video-minh-hoa-bo-cuc`, `video-hieu-ung-nang-cao` (tốc độ, freeze, J/L-cut, split, PiP, chroma, before/after).
Bổ sung (đợt 4): `video-vfx-nang-cao` (motion blur, glitch, rung, vignette, tia sáng, hạt phim, logo animation, parallax), `video-bo-nhan-dien` (logo/thẻ mở-kết/watermark/lower third đúng thương hiệu EDITOR HUY: gọi ở bước cuối), `video-mau-template` (mẫu dựng dùng lại, phiên bản v001…, phản hồi/việc cần sửa), `video-am-thanh` có thêm foley, `video-mau-chat-luong` có thêm HSL/cân bằng trắng/khớp màu.
Đợt 5 (cập nhật các kỹ năng còn lại): `video-vfx-nang-cao/anim.py` (chữ động, kinetic từng từ, số đếm, biểu đồ cột, thanh tiến trình, keyframe, mặt nạ hình, tách người nền trong suốt .webm + bóng), `video-zoom-chuyen-canh/cam.py` (pan/tilt/zoom theo đường đi, Ken Burns), `video-am-thanh/music.py` (nhạc nền tự tạo, SFX tự đặt, sửa phụ đề theo từ điển + cờ độ tin cậy, làm sạch voice-over), `video-ke-hoach/plan2.py` (kịch bản chữ → shot list, khoảng trống footage, kế hoạch B-roll, báo cáo bản quyền), `video-ky-thuat-chuyen-sau/match.py` (match on action), `video-minh-hoa-bo-cuc/lint.py` (kiểm tương phản/typography), `video-marketing-playbook/beatsheet.py` (beat sheet + z-test A/B), `video-xuat-ban-qc/platform.py` (preset nền tảng + giới hạn dung lượng), `video-mau-chat-luong --skin-smooth`, `bo-short-doc` in thời gian từng bước.
Hiệu ứng có dò mặt và tách người (đợt 6): `effects` — 51 hiệu ứng + 8 hiệu ứng của motion-studio-15 (chữ/đồ hoạ nằm SAU lưng người nói, ảnh xoay quanh đầu, tắt đèn chỉ còn người, đèn LED, checklist, biểu đồ kính, match-cut…). Dùng cho video người nói khi cần điểm nhấn 1.5–4 giây; luôn chạy `custom\fx_vi.py` để chữ tiếng Việt đủ dấu. Thứ tự: sau cắt ghép/zoom, TRƯỚC phụ đề và nhạc; tính là một hệ chữ.
Đợt 7 (21 skill cộng đồng, MIT/Apache, đã chỉnh cho máy này — mỗi skill có mục "0. Trên máy này"):
| Cần | Skill |
|---|---|
| Video giải thích **vẽ tay** (bảng trắng, bản thiết kế, thủy mặc, typo Thuỵ Sĩ… 8 kiểu, đổi kiểu không cần viết lại) | `explainer-studio` |
| Phim theo **phong cách đặt tên** (66 kiểu: sơn dầu, màu nước, phù thế hội, bản tin vệ tinh, tách lớp sản phẩm…) | `lemo-opuscar` |
| Hoạt hình kể chuyện / lịch sử ngắn, duyệt storyboard trước | `animate` · vẽ màu nước nhân vật: `painted-animation` |
| MV có chữ lời bài hát chuyển động | `vocaloid-style-mv` |
| Chữ chạy kiểu showreel, intro | `kinetic-reel` · title điện ảnh 3D: `title-sequence-3d` |
| Biểu đồ chạy / mốc số liệu (follower, doanh số) | `animated-chart` · `milestone-reveal` |
| Video ra mắt sản phẩm, quảng cáo cao cấp | `launch-video` + `motionmaxxing` (nâng chất) · 16 hiệu ứng cao cấp: `motion-effects` |
| Vox cắt dán giấy 30–60 s | `vox-explainer` |
| B-roll đồ hoạ khớp lời cho video quay sẵn | `motion-broll` |
| Bắt chước video mẫu | `reference-to-motion` → `motion2code`; tên gọi chuẩn của chuyển động: `motion-prompt` |
| Tự duyệt khung hình / thiết kế âm thanh theo timeline / mô phỏng 3D | `review-loop` · `sound-design` · `web-sims` |
| Hồ sơ thương hiệu cho bộ motion | `brand-intake` (đọc `video-bo-nhan-dien` trước) |
Chọn giữa các bộ giải thích: dọc 9:16 công nghệ, có theme theo nội dung → `tao-video-giai-thich-noi-bat`; người dùng muốn **vẽ tay** → `explainer-studio`; nêu **tên phong cách phim** → `lemo-opuscar`; tài liệu ngang dài → `tao-video-giai-thich`. Remotion (dùng trong `review-loop`/`sound-design`) chỉ miễn phí cho cá nhân/công ty ≤ 3 người.
Kỹ thuật chuyên sâu: `video-ky-thuat-chuyen-sau` (chữ/mũi tên BÁM vật thể, multi-camera đồng bộ + tự chuyển góc, beat sync, kinetic typography, gợi ý match cut).
Đợt 3: `video-ke-hoach` (shot list, storyboard, kiểm footage, phân tích video mẫu: gọi TRƯỚC khi dựng khi cần lập kế hoạch), `video-marketing-playbook` (hook/pacing/retention, `retention.py` soát video thành phẩm, đọc số liệu quảng cáo: gọi SAU khi dựng), `video-ai-sinh-noi-dung` (prompt AI nhất quán, giọng AI, kiểm hình AI; tạo ảnh/video bằng dịch vụ ngoài chỉ khi người dùng đồng ý chi phí). Thư mục gốc: `D:\EDIT VIDEO CLAUDE\SKILLS-AI\`.

## Bước 1 — Hiểu clip và mục tiêu
Chạy phân cảnh (đồng thời lấy lời + ảnh xem trước):
```bash
python -I "$HOME/.claude/skills/video-dieu-phoi/scripts/run.py" scenes "<video>" --out "<DIR>"
```
Đọc `DIR/scenes.json`, xem vài `scene_NN.jpg`. Xác định: người nói trước camera hay quay màn hình? 9:16 hay 16:9? dài bao nhiêu? có nhiều vấp/khoảng lặng không?
Mục tiêu người dùng chưa nói rõ (cắt ghép? chữ kiểu nào? chèn minh hoạ? xuất khung nào?) thì **chọn theo mặc định ở bước 2, nêu lựa chọn trong một câu rồi làm**, chỉ hỏi khi thiếu thứ không đoán được (vd chủ đề đoạn giải thích chèn).

## Bước 2 — Chọn skill theo clip
| Tình huống | Chọn |
|---|---|
| Nói trước camera, có vấp/ngắt/khoảng lặng dài | **edit-video-toan-dien** (cắt ghép trước tiên) |
| Đã cắt sẵn, chỉ cần chữ | bỏ cắt; vào bước 4 |
| Cần ảnh/video minh hoạ khớp lời | **video-footage-tu-tim** |
| Cần nhịp (zoom, chớp, chuyển cảnh) | **video-zoom-chuyen-canh** |
| Cần chữ nhấn/icon/ảnh thẻ gọn gàng, né mặt | **video-minh-hoa-bo-cuc** |
| Chữ sang, tạp chí, chữ chìm sau người | **edit-video-cao-cap** |
| Chữ khối vàng, sub karaoke, hiệu ứng nhịp nhanh | **edit-video-sub-va-hieu-ung** |
| Điểm nhấn kiểu Reels: chữ sau lưng, ảnh xoay quanh đầu, tắt đèn, LED, checklist, biểu đồ | **effects** (`custom\fx_vi.py`) |
| Cần đoạn giải thích/motion graphics chèn | **tao-video-giai-thich-noi-bat** (dọc) / **tao-video-giai-thich** (ngang) / **tao-video-motion-graphics** (cần voice-over) |
| Video hướng dẫn quay màn hình dài | **edit-video-dai-youtube** (riêng, không trộn với chuỗi này) |

**Quy tắc chống đè:** hệ chữ chỉ có MỘT. Chọn đúng một trong {cao-cap, sub-hiệu-ứng, minh-hoạ-bố-cục}, hoặc chia theo đoạn (hook một kiểu, thân một kiểu). `video-minh-hoa-bo-cuc` hợp khi cần chữ/icon nhấn lẻ không sub cả video. `sub-hiệu-ứng` có zoom/chuyển cảnh riêng nên bỏ `video-zoom-chuyen-canh` ở đoạn dùng nó.

## Bước 3 — Thứ tự chạy (bắt buộc)
1. **Cắt ghép** (toan-dien) → ra video sạch. *Mọi mốc thời gian sau này tính trên video này.* Chạy lại `scenes` trên bản đã cắt.
2. **Footage** (tìm/khớp/chèn) → duyệt ảnh bằng mắt.
3. **Zoom + chuyển cảnh** (`apply`, không đổi độ dài). Nếu dùng `xfade` thì làm ở đây và chạy lại `scenes` vì mốc dịch.
4. **Chữ/icon/ảnh minh hoạ hoặc phụ đề** (luôn sau cùng: không bị zoom cắt/làm mờ).
5. **Nhạc nền + chuẩn âm −14 LUFS** (toan-dien `add_music.py`), xuất.

Các bước 2–4 có thể chạy một lệnh:
```bash
python -I "$HOME/.claude/skills/video-dieu-phoi/scripts/run.py" build "<video đã cắt>" --dir "<DIR>" \
   [--inserts inserts.json] [--plan plan.json | tự gợi ý] [--no-zoom] [--items items.json] --out "<final.mp4>"
```
Chữ/icon (`items.json`) và `inserts.json` **do Claude tự viết** từ `scenes.json`; engine không tự bịa nội dung.

## Bước 4 — Viết kế hoạch từ scenes.json
Với mỗi cảnh quyết định ngắn: (a) có footage không + `query_en`; (b) zoom (cảnh chẵn, câu nhấn) hoặc để nguyên; (c) chữ nhấn ≤ 5 từ nếu có cụm khoá (con số, tên, lời hứa), icon 0–1. Mật độ: ~1 minh hoạ/8–10s, ≤2 zoom và 2–3 chuyển cảnh/15s, footage không phủ quá 40% thời lượng. Sửa lỗi nghe sai tên/thuật ngữ trong `text` trước khi làm chữ.

## Bước 5 — Kiểm trước khi giao
- `ffprobe` đúng khung/độ dài; `ffmpeg -v error -i out -f null -` sạch.
- Trích ≥ 6 khung (đầu, đỉnh zoom, mốc chuyển, có chữ/icon, cuối); Read và xem: chữ đọc được, không đè mặt/phụ đề, dấu tiếng Việt đúng, ảnh đúng chủ đề.
- Ghi rõ điều chưa kiểm: **chưa nghe bằng tai** (chỗ cắt nối, giọng), nguồn/giấy phép ảnh tải về (đưa vào mô tả video).
- Báo đường dẫn file, các skill đã dùng và thứ tự, các lựa chọn mặc định đã áp dụng. Không đăng mạng xã hội, không xoá bản trung gian của người dùng.

## Ghi chú máy Windows
Làm mới PATH từ Machine+User trước khi gọi ffmpeg; để nguyên `-I` và dấu nháy quanh đường dẫn tiếng Việt; Python 3.12 (3.14 không build được `av`); `opencv-python<5`.
