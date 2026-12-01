---
name: edit-video-dai-youtube
description: Edit video YouTube dài của kênh Editor Huy (video hướng dẫn quay màn hình + talking head bằng Camtasia), bắt đầu từ VIDEO THÔ chưa cắt quay bằng BẤT KỲ app quay màn hình nào (OBS, Camtasia, Loom, ScreenFlow, QuickTime, Bandicam...) hoặc từ file Camtasia. 3 giai đoạn có cổng duyệt - (1) cắt thô (khoảng thừa, ầm ừ, nói lắp, nói lại, chờ dài) rồi giao lại FILE CAMTASIA .tscproj đã cắt, (2) chờ người dùng duyệt, (3) dựng hoàn thiện (talking head khung dọc, con trỏ 350%, gain 200%, zoom theo con trỏ, phụ đề burn-in chọn lọc (1 font, từ quan trọng vàng), cảnh minh họa toàn màn hình + animation vàng-đen, giữ nguyên tuyệt đối demo/B-roll/minh họa có sẵn ở mọi bước, slide minh họa, sketch, CTA, Like/Subscribe, làm mờ thông tin riêng tư, cắt taskbar) và giao video mp4. Dùng khi người dùng gọi skill này và gửi video thô (mp4/mov/mkv...) hoặc file Camtasia (.tscproj/.trec) vừa quay xong để đăng YouTube.
---

# Skill: Edit video YouTube dài từ file Camtasia thô (kênh Editor Huy)

Đây là dạng video người dùng quay để **đăng lên kênh YouTube của họ**: hướng dẫn tiếng Việt, 20–90 phút, màn hình + talking head, quay bằng Camtasia Recorder (`.trec`).
**Khi được gọi + nhận video thô (bất kỳ app) hoặc file Camtasia → bắt đầu NGAY Giai đoạn 1** (chọn chế độ A hoặc B theo file nhận được). Không hỏi lan man; chỉ hỏi khi có nhiều file hoặc thiếu thông tin chặn việc làm.
File này chứa TOÀN BỘ quy tắc, lưu ý, ghi chú kỹ thuật. (`references/` chỉ là bản sao/bổ sung; nếu khác nhau thì file này là chuẩn.) Script nằm ở `scripts/` (đường dẫn: `D:\EDIT VIDEO CLAUDE\SKILLS-AI\edit-video-dai-youtube\`).

---

## 📛 TÊN & THUẬT NGỮ PHẢI GHI ĐÚNG (phụ đề, overlay, thẻ)
- Người dùng và kênh YouTube: **Editor Huy** (kênh "Editor Huy - Học AI"). Whisper có thể nghe sai tên kênh → luôn sửa về đúng tên.
- **Claude Opus 5** (không phải "Claude Orbit 5" — Whisper nghe sai; màn hình ghi Opus 5), **Seedance 2.5** (không phải "CDN/CDM 2.5", "si đen"), **Topview AI**, **Claude**, **Qwen**, **ChatGPT Codex**, "dựng phim" (không phải "dẫn phim"), "credit" (không phải "grid"). Nhận ra tên/thuật ngữ mới sai → thêm vào `FIX`/`GLOBAL` trong `fix_transcript.py` và `PROPER`/`KEYS` trong `tvlib.py`.
- **TRƯỚC KHI SUB: quét khung hình đối chiếu (bắt buộc)** — chạy `scripts/verify_subs.py` (OCR ±6s quanh mỗi câu sub: mọi tên riêng/số Latin trong sub phải xuất hiện trên màn hình hoặc là tên người dùng đã xác nhận) rồi tự xem ảnh các khung có tên mô hình/giá/số liệu. Tên model/giá/tính năng lấy theo MÀN HÌNH, không theo bản ghi giọng nói.
- **Phụ đề burn-in luôn dùng `work/words_fixed.json` (đã rà tay), KHÔNG dùng `transcript.words.json` thô** (bài học: bản dựng đầu in nhầm bản thô → sai tên; kiểm bằng cách in thử các cụm có tên riêng trước khi render).

## 🎥 ĐẦU VÀO: VIDEO THÔ TỪ BẤT KỲ APP NÀO — KHÔNG BẮT BUỘC CAMTASIA
Người dùng có thể xử lý **CẢ HAI cách**: (1) gửi **file dự án từ app (vd Camtasia `.tscproj`/`.trec`) — không cần xuất video**, HOẶC (2) chỉ gửi **file video thô chưa cắt** (`.mp4/.mov/.mkv/.webm`…) quay bằng **bất kỳ ứng dụng quay màn hình nào** (OBS, Loom, ScreenFlow, QuickTime, Bandicam, CapCut, Zoom, điện thoại…); **không cần** file dự án Camtasia. Nhận file nào → dùng chế độ đó, **không đòi người dùng đưa file Camtasia**:
- **Chế độ A — Dự án Camtasia** (`.tscproj`/`.trec`): các bước ở mục 2.0–2.3 (cắt trực tiếp trên timeline, giao `-CAT.tscproj`).
- **Chế độ B — VIDEO THÔ (mọi app khác)**: 
  1. `python scripts/prepare_raw_video.py <video> <thư-mục-làm-việc>` → trích `master_16k.wav` (track âm thanh 0 = mic; nếu video có nhiều track, thử `--audio-stream 1`), `segments.json` đồng nhất (thời gian master == thời gian video), `manual_cuts.json` rỗng.
  2. Copy `scripts/` vào thư mục làm việc; chạy `transcribe.py` → `plan_cuts.py` (cùng luật cắt như 2.0b–2.2: khoảng lặng, **ừm/ờ/à**, nói lắp, nói lại, chờ dài) + rà tay `manual_cuts.json` → `cuts.json` + `cut-plan.md`.
  3. **Đoạn demo/B-roll/minh họa có sẵn trong video thô** (nếu có): người dùng nói mốc thời gian hoặc xem ảnh ghép để xác nhận → ghi `protected.json` (`[[bắt đầu, kết thúc, ghi chú], …]`). Không tự suy diễn; không chắc → hỏi/ghi vào `cut-plan.md`. **Giữ nguyên tuyệt đối** như mục tối thượng.
  4. `python scripts/cut_video.py <video> cuts.json <tên>-CAT.mp4 [protected.json]` → **video đã cắt** (chính xác từng khung hình, không sắp xếp lại, không ghi đè file gốc, giữ độ phân giải/fps; H.264 crf16 + AAC 256k; đã kiểm thử: cắt đúng độ dài, đoạn bảo vệ không bị cắt).
  5. Giao `<tên>-CAT.mp4` + `cut-plan.md` + tóm tắt; **DỪNG chờ duyệt**. Người dùng xem trực tiếp video (không cần Camtasia).
  6. Sau khi duyệt → **Giai đoạn 3** dùng chính `<tên>-CAT.mp4` làm **video nền** (mục 4.12): phụ đề chọn lọc, zoom, sketch, thẻ minh họa, CTA, Like/Sub…
- **Lưu ý riêng cho video thô (chưa tự động hoàn toàn):** (a) **Zoom theo con trỏ/click** cần dữ liệu con trỏ — chỉ có với `.trec` của Camtasia; với app khác phải **dò con trỏ từ hình** (so khớp khuôn mũi tên/ô nhập) hoặc **zoom theo mốc người dùng/OCR + lời nói** (`plan_tv.zoom(...)`), không có dữ liệu → nói rõ giới hạn. (b) **Vị trí talking head**: `render_tv.cam_rect()` hiện lấy từ thông số Camtasia; với video thô phải **đo hộp cam từ khung hình** (ảnh mẫu) và đặt `cam_rect`; video không có talking head thì bỏ phần cam. (c) Đường dẫn trong script dựng (`V`, `PD`…) đặt cứng cho dự án cũ — sửa theo dự án mới. (d) Mọi quy tắc phụ đề/zoom/sketch/CTA/kiểm tra video ở mục 4 áp dụng y nguyên.

## 🖼️ VÍ DỤ ĐẦU RA — MÔ TẢ ĐẦU RA (bản này không kèm ảnh mẫu `docs/demo/` — đọc bảng mô tả)
Mười ảnh chụp từ video **Topview AI Film Studio 2** đã dựng xong và được người dùng duyệt (bản v5, 15/10/2026): đây là **chuẩn thành phẩm** của skill. **Trước khi dựng Giai đoạn 3, hãy mở (Read) các ảnh này để thấy video cần ra như thế nào**, rồi đối chiếu khi tự kiểm tra thành phẩm.

| Ảnh | Mẫu | Điểm cần nhớ |
|---|---|---|
| `docs/demo/01-caption-lon-cau-chot.webp` | Caption lớn cho câu chốt | Thẻ toàn màn hình, nền làm tối + mờ, chữ trắng + từ khóa vàng, căn giữa, đè cả talking head |
| `docs/demo/02-phu-de-gradient-tu-khoa-vang.webp` | Phụ đề chọn lọc | 1 font, từ quan trọng vàng, gradient đen phủ 1/3 màn hình dưới, nằm DƯỚI talking head |
| `docs/demo/03-chuyen-canh-dissolve.webp` | Chuyển cảnh | Dissolve ~0,5s + đẩy nhẹ, thưa, đúng điểm đổi cảnh |
| `docs/demo/04-zoom-go-chu-o-nhap.png` | Zoom khi gõ chữ | Zoom vừa phải (~1,4×), tâm cố định, con trỏ luôn trong khung, cam nguyên vẹn |
| `docs/demo/05-sketch-khoanh-vung-click-to-edit.webp` | Sketch khoanh vùng | Viền vàng + nhãn, chỉ hiện sau khi giao diện hiện đủ, không đè sub/animation |
| `docs/demo/06-the-so-sanh-2-cot.png` | Thẻ so sánh 2 cột | Cột phải viền vàng nhấn mạnh, caption bên dưới |
| `docs/demo/07-so-do-luong-animation.webp` | Sơ đồ luồng | Ô → mũi tên vẽ dần → ô, caption vàng–trắng |
| `docs/demo/08-the-so-lieu-200-skill.webp` | Thẻ số liệu | Icon + số lớn vàng + nhãn; chỉ dùng cho số KHÔNG hiện sẵn trên màn hình |
| `docs/demo/09-cta-link-phan-mo-ta.webp` | CTA | Thẻ bo tròn căn GIỮA phía dưới, mũi tên nảy |
| `docs/demo/10-like-subscribe-video-rieng.webp` | Like & Subscribe | Video riêng của kênh, key xanh, góc trên trái, âm lượng giảm |

Toàn bộ các lớp phủ trên đều do Claude **tự động** chèn và edit. Tông thương hiệu: **vàng `#FFD700` – đen**.

## ⛔ QUY TẮC TỐI THƯỢNG — ĐOẠN DEMO / B-ROLL / VIDEO MINH HỌA NGƯỜI DÙNG ĐÃ XỬ LÝ SẴN = BẤT KHẢ XÂM PHẠM
Áp dụng cho **TOÀN BỘ các bước, cả 3 giai đoạn: cắt, dựng, hoàn thiện, xuất bản cuối** — không có ngoại lệ, và **thắng mọi quy tắc khác trong file này** (kể cả 4.x, phụ đề, loudness, zoom, làm mờ, chuyển cảnh).
Nếu trong file Camtasia hoặc file video có sẵn **demo, B-roll, video minh họa, ảnh/slide/callout** do người dùng đã làm xong → **không chạm, không xử lý bất kỳ điều gì** trong các đoạn đó: không cắt, không đổi tốc độ, không crop/scale/zoom, không vẽ con trỏ, không làm mờ, không chỉnh màu, không đổi/chuẩn hóa âm thanh, không phủ chữ/phụ đề/overlay/CTA/Like-Subscribe/talking head lên trên, không thêm/bớt chuyển cảnh ở biên bên trong, không mã hóa lại nội dung bên trong nếu tránh được. Chi tiết: mục 2.4 (khi cắt) và 4.0 (khi dựng). Nghi ngờ một đoạn có phải của người dùng không → **coi là có sẵn, giữ nguyên, và hỏi/ghi vào báo cáo**.

## ✅ BƯỚC BẮT BUỘC: LUÔN XEM & KIỂM TRA LẠI TOÀN BỘ VIDEO SAU MỖI LẦN RENDER
Trước khi báo hoàn thành, **phải xem lại toàn bộ video** và đối chiếu từng mục với **toàn bộ yêu cầu + mọi cập nhật mới nhất của người dùng**: chạy `scripts/qa_video.py <video.mp4> <thư-mục>` (bảng ảnh 1 khung/5s toàn video + khung giữa mọi phụ đề/zoom/thẻ/sketch/CTA/Like-Sub/chuyển cảnh, có nhãn thời gian), **xem LẦN LƯỢT từng bảng ảnh**, chạy `check_overlap.py` (mặt/cam không đè chữ), `check_events.py` (sketch không đè thẻ/phụ đề/CTA), `verify_subs.py` (tên/số trong sub khớp màn hình), so khung đoạn bảo vệ với bản gốc; rồi tick **`references/checklist-kiem-tra-video.md`** từng dòng. Phát hiện lỗi → sửa → render lại → kiểm lại. **Không báo "xong" khi chưa xem hết.** Mỗi khi người dùng thêm yêu cầu mới, **thêm nó vào checklist** để các lần sau luôn kiểm.

## 0. QUY TRÌNH 3 GIAI ĐOẠN — cổng duyệt (không được bỏ bước)

| Giai đoạn | Việc làm | Giao cho người dùng | Dừng chờ? |
|---|---|---|---|
| **1. Cắt thô** | Chỉ cắt phần thừa (im lặng, ầm ừ, nói lắp, nói lại, đoạn chờ, đoạn vô nghĩa). **Không xử lý bất cứ thứ gì khác** | **File Camtasia `.tscproj` đã cắt** (không phải video) để mở trong Camtasia + `cut-plan.md` | **Có** |
| **2. Duyệt** | Người dùng mở Camtasia xem bản cắt → duyệt, hoặc yêu cầu cắt lại (khôi phục / cắt thêm đoạn cụ thể) | — | Chờ duyệt |
| **3. Dựng hoàn thiện** | Chỉ bắt đầu SAU KHI được duyệt rõ ràng. Dựng toàn bộ theo mục 4–5 | Video `.mp4` + `.srt` + báo cáo | Kết thúc |

- Không bao giờ ghi đè file gốc; mọi bản cắt là file mới (`<tên>-CAT.tscproj`, đặt cùng thư mục dự án).
- Giai đoạn 1 tuyệt đối không đổi âm lượng, con trỏ, bố cục, không thêm overlay.
- Không sang Giai đoạn 3 khi chưa được duyệt bản cắt.

---

## 1. CHUẨN BỊ (mỗi dự án)
- Thư mục làm việc: `D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\<tên-dự-án>-edit\`; copy `scripts/` vào đó.
- Môi trường (đã dựng ở `D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\hermes-edit\venv`, dùng lại nếu còn): Python 3.12 + `faster-whisper` (cần `av<17`), `nvidia-cublas-cu12`, `nvidia-cudnn-cu12`, `opencv-python-headless==4.11.0.86` (có Haar cascade; không dùng opencv 5.x), `numpy`, `pillow`, `rapidocr-onnxruntime`. Máy có RTX 2050 4GB: Whisper `large-v3` chạy `int8_float16` (~0,6–1,5× thời gian thực). ffmpeg có sẵn nhưng **không có NVENC → dùng `libx264 -preset veryfast -crf 18`**.
- Dự án Camtasia: thư mục `X.tscproj/` chứa `X.tscproj` (JSON) + media; **mở file `.tscproj` bên trong**. Trích timeline thành `timeline.json` (xem `plan_atoms.py`, `make_audio.js`).
- `ffprobe` từng file: thời lượng, luồng (video0 màn hình, video1 cam, audio0 mic, audio1 âm hệ thống), khung chốt.

---

## 2. GIAI ĐOẠN 1 — CẮT THÔ → giao `.tscproj`

### 2.0 Khi người dùng gửi FILE CAMTASIA ĐÃ CẮT MỘT PHẦN → cắt TIẾP, không làm lại từ đầu
Nếu file `.tscproj` người dùng gửi **đã được họ tự cắt trước vài phần** (timeline đã ripple-delete, các clip có `mediaStart` nhảy cóc so với nguồn), thì ở Bước 1 **coi timeline hiện tại là đầu vào**:
- **KHÔNG** quay lại file thô, **KHÔNG** khôi phục các đoạn người dùng đã cắt, **KHÔNG** cắt lại từ đầu. Mọi quyết định cắt cũ của người dùng được giữ nguyên.
- Chỉ phân tích và cắt thêm phần thừa còn sót trong **chính timeline đã cắt** (ầm ừ, nói lắp, nói lại, chờ dài, vô nghĩa) theo 2.1–2.2.
- Cách làm: `scripts/make_audio_from_cut_project.js <dự-án.tscproj> <thư-mục-media> <thư-mục-làm-việc>` (thay cho `make_audio.js`) ghép mic của **các clip đang có trên track cam** theo thứ tự timeline (dùng `video.src` và `mediaStart`/`duration` của từng clip, đọc từ chính file đã cắt) → khi track cam liền mạch thì thời gian master == thời gian timeline, `cuts.json` dùng thẳng được; nếu có khoảng trống giữa clip thì ánh xạ qua `segments.json`.
- `cut_tscproj.js` chạy trên **file đã cắt sẵn đó** → ra `<tên>-CAT.tscproj` (file mới, không ghi đè). `cut-plan.md` ghi mốc theo timeline của file người dùng gửi.
- Lưu ý: JSON của `.tscproj` có thể chứa số `-1.79769313486232e+308` → `JSON.parse` của Node đọc được, nhưng `ConvertFrom-Json` của PowerShell thì lỗi (dùng Node).
- Nếu file có clip chèn ngoài (ví dụ `video.mp4`, video minh họa) trên track màn hình mà track cam vẫn tiếp tục thì vẫn bình thường: cắt theo mic của track cam, ripple mọi track.
- Báo cáo cho người dùng rõ: đã giữ nguyên các đoạn cắt trước đó, chỉ cắt thêm X đoạn / Y giây.

### 2.0b Độ dài mục tiêu & mức cắt (CẮT NHẸ TAY — ưu tiên không mất lời)
- **Độ dài video sau khi cắt: khoảng 10–30 phút tùy video** (không có con số cố định; theo nội dung thật). Không cắt nội dung thật chỉ để ép độ dài.
- **Không cắt quá chặt khoảng lặng.** Dùng tham số vừa phải: `GAP_MIN=2.0 GAP_KEEP=1.0 LONG=7 LONG_KEEP=2.5` (im >2,0s còn ~1,0s; chờ >7s còn ~2,5s). Mặc định cũ 3,5s/1,8s vẫn dùng được; **không** siết xuống ~1s/0,5s (từng bị người dùng chê quá tay).
- **ẦM Ừ: CẮT LUÔN mọi tiếng đệm "ừm, ờ, à, ưm, hừm, ơ…" của người dùng** (yêu cầu mới, thay quy tắc cũ "chỉ cắt cái đứng riêng"). Vẫn **không được cắt mất lời thật** (Whisper hay bỏ sót đuôi từ, tên riêng/tên model "OneBar, Minimax…" → đoạn có giọng ngoài mốc từ đôi khi là LỜI THẬT).
  1. **Từ Whisper đã ghi thành chữ** (`FILL` trong `plan_cuts.py`: ờ, ừ, ừm, ờm, à, hừm, ưm, ơ, ê, hm/hmm, um/uh/er…): **cắt tất cả**, kể cả khi dính liền câu (đệm 0,03s mỗi phía, cắt ở chỗ lặng nhất ±0,15s).
  2. **Âm có giọng mà Whisper không ghi thành chữ**: `scripts/find_filler_voiced.py` (ngưỡng đã hạ: dài ≥0,15s, im ≥0,05s hai phía; chỉnh bằng `FILL_MIN`, `FILL_QSIDE`) → ghi `ầm ừ` vào `manual_cuts.json` và **cắt luôn**.
  3. **Âm dính liền một phía với từ** (dài ≥0,3s) → script ghi vào `filler_candidates.json`, KHÔNG tự cắt. **Xác minh rồi cắt:** cắt đoạn ±0,5s quanh mốc, chạy lại Whisper riêng đoạn đó; nếu không ra từ có nghĩa chồng lên đoạn nghi ngờ → là ầm ừ → **cắt** (chỉ phần âm ầm ừ, giữ nguyên từ liền kề). Nếu ra từ thật → giữ. Vẫn không xác định được → giữ và ghi `ầm ừ? – chưa cắt` vào `cut-plan.md`.
  4. Chuỗi ầm ừ liên tiếp ("ờ… ừm… à") cắt cả cụm một lần; sau khi cắt **không để dính hai từ không có hơi thở** (giữ nhịp tự nhiên ~0,1–0,2s giữa hai câu).
  5. Báo cáo trong `cut-plan.md`: số lần ầm ừ đã cắt, tổng giây, danh sách đoạn "chưa chắc".
- Lệnh mẫu: `GAP_MIN=2.0 GAP_KEEP=1.0 LONG=7 LONG_KEEP=2.5 VG_MIN=99 python plan_cuts.py` (`VG_MIN=99` chỉ tắt luật đoán `voiced-gap`; việc cắt ầm ừ do `FILL` + `find_filler_voiced.py` đảm nhiệm).
- Bỏ các cắt `ghost-asr` ngắn trên từ đệm có thật ("Đấy", "Đó") — thường là lời thật.

### 2.1 Cái gì phải cắt
1. Im lặng dài: im > 3,5s còn ~1,8s; chờ dài > 8s (tải file, cài đặt, AI đang chạy) còn ~2,5s.
2. **Ầm, ừm, ừ, ờ, à, hừm** (mọi tiếng đệm — xem 2.0b), tiếng thở/âm thanh có giọng nhưng không phải lời.
3. **Nói lắp**: lặp từ/cụm liền nhau ("các các bạn", "là cái là cái") → bỏ bản lặp, giữ bản cuối.
4. **Nói lại cả câu/đoạn nhiều lần → giữ LẦN CUỐI**, bỏ các lần trước.
5. Câu bỏ dở rồi nói lại; đoạn **thật sự vô nghĩa** (không mang thông tin).
6. Đoạn nhận dạng giọng "ảo" ở chỗ im lặng (kiểm tra năng lượng âm thanh trước khi kết luận).

### 2.2 Cái gì không được làm
- Đảo thứ tự, ghép lại, sửa lời nói — **chỉ bỏ, không sắp xếp lại**.
- Cắt giữa từ; cắt cụt hơi (đệm 2–4 khung, cắt ở chỗ lặng nhất ±0,15s).
- Cắt câu có nội dung thật chỉ vì "giống" câu khác. **Tự phát hiện nói-lại bằng độ tương đồng văn bản đã từng cắt nhầm cả câu giới thiệu thật** → nói lại chỉ cắt bằng danh sách tự đọc bản ghi.

### 2.3 Các bước (script trong `scripts/`)
1. `make_audio.js` → `master_16k.wav` (mic của các clip theo thứ tự timeline) + `segments.json` (ánh xạ thời gian master ↔ timeline dự án; khoảng trống giữa clip bị bỏ).
2. `transcribe.py large-v3` (GPU, `word_timestamps`, tiếng Việt, prompt thuật ngữ) → `transcript.words.json`. Lỗi nhận dạng thuật ngữ là bình thường (Hermit→Hermes, "mạng giảm giá"→mã giảm giá…); mốc thời gian mới quan trọng.
3. `plan_cuts.py` → `cuts.json` + `cut-plan.md` + `cuts.detail.json`. Tự động: im lặng/chờ dài, ảo giác ASR (đối chiếu RMS), ầm ừ (từ ờ/ừ/à + khoảng "có giọng nhưng không có lời" → ghi `ầm ừ?`), nói lắp (lặp **từ chức năng** liền nhau; từ nội dung như "song song", "cực kỳ cực kỳ" có thể là nhấn mạnh → không tự cắt). **Nói lại / bỏ dở / vô nghĩa: tự đọc bản ghi, ghi vào `manual_cuts.json`** (mẫu `scripts/manual_cuts.example.json`: `[bắt đầu, kết thúc, "retake", ghi chú]`, giữ LẦN CUỐI). Whisper hay lặp một câu ở chỗ im lặng → kiểm RMS; nếu có tiếng thật (-30 dB) thì là người nói lại thật.
4. Rà kế hoạch: không cắt câu có nội dung thật, không đảo thứ tự, không cắt giữa từ; đọc lại transcript phần giữ lại ở các vùng nói-lại dày.
5. Đổi `cuts.json` (thời gian master) sang **thời gian timeline dự án** (qua `segments.json`), xác định đoạn demo có sẵn (mục 2.4, `find_protected.js`), rồi:
   `node cut_tscproj.js <dự-án>.tscproj cuts_proj.json <dự-án>-CAT.tscproj protected.json`
   (ripple-delete mọi track, căn khung, id duy nhất; transitions bị bỏ). Đã kiểm tra cấu trúc trên dự án Hermes (id duy nhất, không chồng lấp, căn khung, tổng thời lượng đúng) nhưng **chưa mở thử trong app Camtasia** → nói rõ với người dùng và nhờ báo nếu không mở được.
6. `cut-plan.md` ghi mốc **trên timeline gốc** (mm:ss), độ dài, lý do, nội dung bị bỏ; đánh dấu `ầm ừ?` là chưa chắc.
7. **Giao:** đường dẫn `<dự-án>-CAT.tscproj` + `cut-plan.md` + tóm tắt (bỏ bao nhiêu phút, các loại cắt, đoạn nghi ngờ). Nhờ mở trong Camtasia. **DỪNG.**

### 2.4 GIỮ NGUYÊN đoạn demo / B-roll / video minh họa SẴN CÓ (không xử lý, không động chạm)
Nếu trong file Camtasia hoặc file video người dùng gửi **đã có sẵn đoạn demo, B-roll hoặc video minh họa** (clip mp4/mov chèn sẵn, ảnh/slide/callout người dùng tự đặt, đoạn demo họ đã dựng hoàn chỉnh, track ≥2…) thì:
- **KHÔNG cắt** bên trong: không cắt im lặng, ầm ừ, nói lắp, chờ dài… dù đoạn đó "dài/vô nghĩa" — giữ đúng nguyên vẹn, kể cả âm thanh của chính đoạn đó.
- **KHÔNG sửa** hình/tiếng: không đổi tốc độ, không crop/scale, không đổi âm lượng, không loại bỏ khoảng lặng bên trong.
- Quy trình: `node scripts/find_protected.js <dự-án.tscproj> protected.json` → liệt kê **ứng viên** (media không phải `.trec` hoặc nằm track ≥2) → **xem ảnh khung hình tại các mốc để xác nhận** (bỏ dòng không phải demo/B-roll/minh họa) → chạy `node cut_tscproj.js <in> <cuts> <out> protected.json`: mọi đoạn cắt chạm vùng bảo vệ bị thu nhỏ/bỏ tự động.
- Ranh giới: chỉ cắt **ngoài** đoạn demo; đoạn cắt sát biên thì dừng đúng biên. Không đảo thứ tự, không dời vị trí đoạn demo trên timeline ngoài việc ripple do các đoạn cắt phía trước.
- Nếu không chắc một clip là "demo có sẵn" hay "đoạn quay thô cần cắt" → **giữ nguyên và hỏi/ghi vào `cut-plan.md`** thay vì cắt.
- Báo cáo: liệt kê các đoạn đã bảo vệ (mốc, tên file) và các đoạn cắt bị bỏ vì chạm vào chúng.

## 3. GIAI ĐOẠN 2 — DUYỆT
Người dùng duyệt hoặc yêu cầu sửa. Sửa = thêm/bớt dòng trong `manual_cuts.json` hoặc khôi phục khoảng thời gian, chạy lại 2.3 bước 3–7. Không làm gì khác tới khi có "duyệt".

---

## 4. QUY TẮC DỰNG (Giai đoạn 3) — người dùng yêu cầu

### 4.0 ĐOẠN DEMO / B-ROLL / VIDEO MINH HỌA CÓ SẴN → GIỮ NGUYÊN (áp dụng cả bước dựng và hoàn thiện cuối; cao hơn mọi quy tắc bên dưới)
Với đoạn người dùng đã có sẵn trong file Camtasia/video (demo hoàn chỉnh, B-roll, video minh họa, slide/ảnh/callout họ tự chèn; danh sách `protected.json` từ Giai đoạn 1, kiểm tra lại trên bản đã duyệt):
- **Không xử lý, không động chạm**: không zoom, không vẽ con trỏ 350%, không làm mờ/mosaic, không cắt taskbar/crop, không đổi bố cục, không chèn phụ đề/pill/lower-third/slide/sketch/CTA/Like-Subscribe lên trên, không đổi gain/loudness/tốc độ.
- **Bước hoàn thiện cuối cũng không ngoại lệ:** gain 200%/loudnorm/limiter (4.3) chỉ áp dụng cho phần **do mình dựng**, KHÔNG áp lên tiếng của đoạn có sẵn (xử lý theo từng khúc, khúc có sẵn đi nguyên từ nguồn; tuyệt đối không chạy `loudnorm`/`volume` toàn bộ video đã ghép). Phụ đề burn-in (4.11) và `.srt` **bỏ qua** các mốc này (không in chữ lên đoạn có sẵn). Không thêm chuyển cảnh/fade/dissolve chạm vào bên trong đoạn; vào/ra bằng cut thẳng.
- Giữ **đúng hình và tiếng như người dùng đã dựng** (kể cả vị trí/kích thước talking head nếu họ đã đặt trong đoạn đó); `compose.py` chỉ **ghép nguyên đoạn** vào đúng vị trí timeline, không mã hóa lại nội dung bên trong nếu tránh được (copy stream/chỉ chuẩn hóa khung hình khi bắt buộc).
- **Không có ngoại lệ**: cả thông tin riêng tư (4.8) và taskbar (4.9) trong đoạn có sẵn cũng **không tự xử lý** — chỉ **báo người dùng** (mốc + ảnh) để họ tự quyết.
- Quy tắc "không overlay lại thứ người dùng đã tự chiếu" (4.4) nay áp dụng chặt cho các đoạn này. Chuyển cảnh vào/ra đoạn có sẵn: cut thẳng hoặc cross-dissolve ngắn ở phần ngoài đoạn, không sửa biên bên trong.
- Báo cáo cuối: liệt kê các đoạn đã giữ nguyên + xác nhận không bị xử lý.

### 4.1 Bố cục & Talking head
- **KHÔNG BAO GIỜ** dùng video talking head làm cảnh toàn màn hình (kể cả đoạn đầu video, kể cả khi không có màn hình). Khi không có màn hình: hiện **slide** (hook/tiêu đề) toàn khung; talking head vẫn ở khung nhỏ.
- **Khung talking head = hình dọc, bo góc, KHÔNG dùng khung tròn.** Vừa đủ thân trên: **thấy trọn đầu + vai + ngực**, có khoảng trống trên đỉnh đầu, **khung không được cắt đầu hay cơ thể** (khung tròn bản cũ cắt mất đầu).
- **Vị trí mặc định: dưới-phải. Hạn chế đổi vị trí tối đa** — chỉ đổi khi che nội dung quan trọng liên tục ≥10s và giữ vị trí mới ≥10s. Không nhảy qua lại.
- Nội dung màn hình giữ nguyên vẹn, không méo/cắt mất.

### 4.2 Con trỏ chuột & Zoom
- **Luôn hiển thị con trỏ chuột, scale 350%** (to, rõ). Con trỏ không có trong khung hình `.trec`, phải vẽ từ dữ liệu (xem mục 6).
- **LUÔN LÀM bước zoom theo thao tác nếu video/file Camtasia chưa có hoặc có quá ít** (kiểm tra timeline có scale/zoom trên track màn hình chưa; đoạn có sẵn do người dùng làm thì giữ nguyên). Đặc biệt quan trọng khi người dùng **đang gõ chữ / thao tác trong ô nhập văn bản** (typing zoom ~1,4×). **Zoom VỪA PHẢI, không quá to** (thao tác/bấm nút ~1,25×, gõ chữ ~1,4×; không bao giờ >1,5×). **Tâm zoom CỐ ĐỊNH sau khi zoom** (không bám con trỏ liên tục, tránh hoa mắt) nhưng **con trỏ phải luôn nằm trong khung zoom**: chọn tâm = giữa bbox con trỏ (cả vùng cần xem) trong khoảng zoom, giảm mức zoom cho vừa; không vừa (<1,12×) thì **bỏ zoom đó** (`render_tv.plan_zoom`). Vào/ra smootherstep ~1s. **Khi click một nút/tính năng (Export, 3D Builder, Open 3D Builder, Generate, Upscale, Apply, Create Project…) thì zoom lên** vừa phải — dò nút bằng OCR + click thật. **Không zoom (và không chỉnh gì) trong đoạn B-roll/demo/minh họa/clip có sẵn**. **Không lạm dụng**: tổng ≤~15% thời lượng, auto-zoom cách mọi zoom khác ≥8s, mỗi lần 4–12s. Kiểm lại từng zoom: con trỏ có trong khung ở mọi thời điểm không (đặc biệt khi người dùng chọn chữ trên banner). Thay các thẻ minh họa số liệu cho thứ đã hiện sẵn trên màn hình (giá, credit…) bằng zoom vào chính thao tác/giá đó.
- **Tự động zoom theo con trỏ** vào phần đang thao tác/hướng dẫn: **vừa phải (≈1,25–1,4×, không quá to)**, vào/ra mượt (~0,5s), giữ 2–5s. **Chỉ zoom khi cần** (vừa bấm vào mục nhỏ/khó thấy, hoặc con trỏ dừng chỉ vào thông tin); cách nhau ≥~10s, tổng thời gian zoom ≤~20% video. Chữ trong vùng zoom phải đọc được.

### 4.3 Âm thanh
- **Gain âm lượng gốc lên 200%** (bật chuẩn hóa loudness), rồi chuẩn hóa + giới hạn đỉnh chống vỡ tiếng (bản gốc rất nhỏ ~−30 LUFS).
- Mục tiêu ≈ −16…−14 LUFS, đỉnh ≤ −1 dBTP. Hiệu ứng âm thanh (nếu có) dùng âm thanh thật, không tự sinh bằng code.

### 4.4 Chữ overlay (pill, lower-third, CTA)
- Những gì người dùng **thực sự đã trình chiếu minh họa trên màn hình lúc quay → không thêm overlay nhắc lại** (bản Hermes thêm 115 pill là quá nhiều).
- Nếu cần overlay: **ưu tiên giữa-dưới khung hình** (cùng vị trí lớp phủ lower-third). **Không đè lên chữ/số liệu quan trọng đang hiện**; trùng thì dời chỗ hoặc bỏ; không overlay lúc đang zoom hay trên slide người dùng đã làm.
- Từ khóa tô vàng (1–3 từ), bám đúng lúc nói, không để chữ treo quá ý; tối đa 1–2 overlay cùng lúc.
- Số liệu/giá/ngày hiện lên phải có nguồn (từ lời nói hoặc màn hình), không viết theo trí nhớ.

### 4.5 Slide minh họa (đoạn giải thích học thuật)
- Khi người dùng **giải thích khái niệm** ("OpenRouter là đơn vị trung gian…", "VPS là gì", "MCP là gì") → **tự tạo hình minh họa dạng slide** và **chiếu toàn màn hình** trong lúc nói (talking head vẫn hiện).
- Phong cách: nền `#141414`, thẻ `#222`, nhấn vàng `#FFD700`, tiêu đề lớn (từ khóa vàng), sơ đồ thẻ bo góc + đường nét đứt vàng, chân trang logo + "EDITOR HUY". Mỗi slide một ý, ≤12s. Mẫu: hub-and-spoke (như slide OpenRouter), so sánh 2 cột, các bước.

### 4.6 Sketch motion (khoanh vùng)
- Dùng **hiệu ứng khoanh/vẽ nét** để khoanh thông tin quan trọng người dùng đang hướng dẫn (ô nhập, nút, dòng chính): khung nét vàng vẽ tay + nền vàng nhạt, có thể kèm nhãn ngắn (như ảnh mẫu "ô đầu tiên: tên + một hai câu về việc của bạn"). Hiện đúng lúc nói, tự tắt sau 2–4s. Dùng có chọn lọc.

### 4.7 Call to action (CTA)
- Mỗi khi người dùng **kêu gọi hành động** ("link ở phần mô tả", "thông tin bên dưới phần mô tả", "bấm đăng ký"…) → **motion CTA** (thẻ nổi, mũi tên chỉ xuống/bounce) ở giữa-dưới.
- **Motion Like & Đăng ký kênh "Editor Huy"**: chèn **tối thiểu 2 lần, ở khoảng 1/3 và 2/3 thời lượng video** (+ khi người dùng nói kêu gọi like/đăng ký), ở **góc trên** (không đè cam, không đè nội dung quan trọng). **Dùng video Like+Subscribe nền xanh của bạn tại `assets/youtube-subscribe-like-green.mp4` (chưa có thì dùng bản vẽ sẵn `tvlib.likesub`)** (nền xanh 8,1s, có âm thanh): key xanh bằng `ffmpeg -vf "fps=30,colorkey=0x38FF16:0.28:0.12,despill=type=green:mix=0.5:expand=0,format=rgba"` ra PNG, cắt `(250,276)-(1056,480)`, thu rộng ~560px (`tvlib.likesub_video`). **Giảm âm thanh của video này** (`volume=0.3`) rồi trộn vào âm nền đúng mốc (`adelay` + `amix normalize=0`). Mã hóa lại AAC 256k (phần có sẵn của người dùng vẫn nguyên về nội dung, chỉ qua mã hóa AAC chất lượng cao).

### 4.8 Bảo mật thông tin riêng tư (tự động làm mờ)
Tự động **làm mờ trong toàn bộ video**, kể cả khi chỉ chớp nhoáng:
- **Mã QR**, **email**, **số điện thoại**, **API key / token / mật khẩu** (chuỗi dài ngẫu nhiên, ô password, `sk-…`, bot token…), địa chỉ IP, thông tin tài khoản/thanh toán, thông tin riêng tư khác.
- Quét OCR + dò QR trên khung nguồn; làm mờ từ trước khi chữ xuất hiện đến sau khi biến mất. Sau dựng **quét lại thành phẩm**. Thương hiệu công khai ("Editor Huy") không cần làm mờ.
- (Bản Hermes v2 từng lộ email trên trang OpenRouter và mật khẩu admin ở form Docker.)

### 4.9 Taskbar Windows
- **Không bao giờ để lộ taskbar Windows** (biểu tượng ứng dụng, đồng hồ, wifi/pin ở mép dưới): **cắt dải taskbar khỏi khung hình** (hoặc làm mờ nếu bắt buộc giữ). Có hay không tùy từng file quay → kiểm từng file.

### 4.10 Chuyển tab & khung hình lỗi
- **Không để lộ đoạn chuyển tab/chuyển cửa sổ** (bảng Alt-Tab, nháy chuyển tab): cắt bỏ.
- **Không có khung hình đen/trống chen vào lúc chuyển cảnh**; luôn quét lại thành phẩm và loại bỏ (giữ khung nội dung gần nhất thay cho khoảng trống).
- **Kiểm tra lại sau khi cắt**: còn nói lắp, lặp một nội dung, hoặc đoạn thật sự vô nghĩa → loại nốt (ghi vào báo cáo).

### 4.11 Phong cách MOTION mẫu: phụ đề + cảnh minh họa toàn màn hình + animation (VÀNG–ĐEN)
Người dùng gửi video mẫu (hệ thống tự động edit) để **bắt chước phong cách**. Đặc tả đầy đủ: **`references/phong-cach-motion.md`** (đọc trước khi dựng). Tóm tắt bắt buộc:
- **Giữ tông thương hiệu vàng–đen**: nền đen `#0B0B0B`, nhấn vàng `#FFD700`, chữ trắng; **KHÔNG dùng xanh navy/xanh lam của video mẫu**.
- **PHỤ ĐỀ: CHỈ NHỮNG CÂU QUAN TRỌNG, VIẾT TAY (`scripts/subs_tv.py`)** — không sub tự động theo từ khóa, không sub toàn video. Quy tắc (người dùng yêu cầu 15/10/2026):
  - Chỉ sub câu mang thông tin chính (tên công cụ, tính năng, con số, kêu gọi). **Tuyệt đối không sub** cụm cắt dở/vô nghĩa ("tạo video Seedance 2.5 không", "bạn upscale chi phí"…), câu đứng riêng lẻ vô nghĩa, và **bất cứ đoạn lời nào nghe không rõ/không chắc** (Whisper nghe sai) → bỏ qua.
  - **Một khi đã sub thì phải hiện ĐỦ cụm từ khóa** (vd phải đủ "Seedance 2.5 không giới hạn"), hiện cả cụm cùng lúc (fade ~0,2s) rồi mới tới animation khác; viết câu hiển thị gọn, đúng nghĩa lời nói (không bịa số liệu), tối thiểu ~2,4s.
  - **MỘT font duy nhất** (Montserrat Bold) cho mọi chữ sub — **không** dùng serif nghiêng; từ quan trọng chỉ đổi **màu vàng** `#FFD700`, còn lại trắng. **Cỡ chữ nhỏ: 50px** (đã giảm từ 74 → 59 → 50 theo yêu cầu) và **rộng tối đa ~1180px, xuống 2 dòng cân bằng** để không quá dài/to và không chạm talking head. Dấu câu dính vào từ trước, không để 1 từ lẻ.
  - **Lớp phủ khi sub Ở DƯỚI = GRADIENT đen nhẹ phủ 1/3 màn hình phía dưới** (trong suốt ở trên, đậm dần xuống đáy, tối đa alpha ~0,87 — đã tăng đậm thêm 30% so với bản đầu 0,67 theo yêu cầu để sub rõ hơn; như ảnh mẫu của người dùng) — KHÔNG dùng khối/pill đặc. **Khi sub ở TRÊN** (người dùng đang thao tác ở nửa dưới màn hình → zoom vùng dưới → đưa sub lên y≈140): giữ **dải đen nhẹ bo mềm** (alpha ~0,55) như đã làm. Mọi lớp phủ nằm **DƯỚI mặt/talking head**: sau khi vẽ phải **dán lại ô cam gốc NGUYÊN VẸN lên trên** (mặt nạ bo góc đúng kích thước cam, bán kính ~20px; KHÔNG được cắt/lùi viền cam vào trong — lỗi cũ làm cam bị cắt ~26px mỗi cạnh ở thẻ minh họa, vd 11:16). Chữ căn giữa **vùng trống cạnh cam** (cam trái → lệch phải, cam phải → lệch trái).
  - **Quét lỗi mặt đè chữ**: chạy `scripts/check_overlap.py` (tự kiểm mọi phụ đề tại nhiều thời điểm: không điểm chữ nào được nằm trong ô cam; thẻ toàn màn hình thì được đè cam) — phải ra 0 lỗi trước khi render; sau render xem ảnh các khung có cam + chữ.
  - **Không sub lặp**: nếu nội dung đã hiện ở thẻ minh họa/caption (vd thẻ so sánh model đã nêu Qwen 3.8 Flash) thì **không sub thêm** cùng nội dung. **Sub ngay khi người dùng nói lời hướng dẫn quan trọng** như "tìm Editor Huy Topview AI trên YouTube" (mọi lần, ở cả 1:59, 12:07, 13:26).
  - Không sub trong đoạn **B-roll/demo/minh họa/clip có sẵn** (protected, gồm cả 2 clip người dùng tự đặt ở 0:23–0:27) và không chồng thẻ minh họa; nếu zoom vùng dưới màn hình thì đưa phụ đề lên trên (y≈140).
  - Vẫn xuất `.srt` đầy đủ riêng nếu cần.
- **CTA** (thẻ "Link ở phần mô tả") **căn GIỮA màn hình theo chiều ngang, nằm phía dưới** (y≈905), không lệch.
- **Thẻ/animation minh họa TOÀN MÀN HÌNH: đè lên cả talking head và căn GIỮA màn hình** (`tvlib.CX = 960`; nền làm tối + mờ khung gốc, KHÔNG dán lại cam) — yêu cầu của người dùng. Còn **mọi lớp phủ khác (phụ đề, zoom, sketch, CTA, Like/Sub) vẫn giữ nguyên talking head** (không cắt cam). Caption lớn cỡ vừa phải (≤~1400px) để nằm gọn trong khung.
- **Khoanh vùng (sketch) — quy tắc đầy đủ** (`plan_tv.sketch_smart` + `render_tv`):
  - **Một sketch cho MỖI tính năng/nút người dùng gọi tên khi chỉ vào màn hình** (Click to Edit, Draft 480p, Upscale, Clip Edit, **Depth Extraction**, Export…) — rà transcript tìm câu "ở đây có … nè", đối chiếu OCR để lấy hộp; thiếu là lỗi.
  - **Chỉ vẽ khi mục đã hiển thị ĐẦY ĐỦ và ỔN ĐỊNH** (`stable_ranges`: vùng ảnh có chi tiết std>25, các khung liên tiếp gần như không đổi; nối đứt ngắn do con trỏ lướt qua) rồi chờ thêm ~0,4s; không vẽ lúc giao diện đang chuyển/đang hiện dần (lỗi 6:20, 8:05, 11:37).
  - **Sketch được vẽ trên khung gốc TRƯỚC khi zoom** (dính vào nội dung) nên luôn đúng vị trí kể cả lúc zoom; nhưng vẫn **chờ zoom vào xong** (+1,4s) hoặc kết thúc trước khi zoom bắt đầu, vì zoom làm hộp OCR lệch cảm nhận.
  - **Không bao giờ đè lên thẻ animation toàn màn hình, phụ đề, CTA, Like/Sub** (`check_events.py` kiểm theo thời gian ∧ không gian, có tính zoom; lỗi 10:49 sketch Upscale đè thẻ sơ đồ → đã dời thẻ sang 10:49,4 và khoanh trước đó).
  - Tự kiểm tra toàn bộ sketch (xem ảnh từng cái) trước khi giao.
- **Chuyển cảnh đơn giản, đúng chỗ, không lạm dụng**: dissolve ~0,5s kèm đẩy nhẹ 4,5% tại các điểm đổi cảnh/chủ đề thật (dò bằng `ffmpeg select=gt(scene,0.18)` + `showinfo`, lấy cut mạnh, cách nhau xa, ~8 lần/15 phút), không chạm vào đoạn có sẵn của người dùng, không chồng lên thẻ/sketch.
- **Đoạn quan trọng cần nhấn mạnh / cần minh họa → cảnh minh họa TOÀN MÀN HÌNH** (**đè lên cả talking head, căn giữa màn hình**): thẻ số liệu (icon + số lớn đếm tăng + chữ vàng + nhãn; KHÔNG dùng cho thứ đã hiện sẵn trên màn hình như giá/credit — thay bằng zoom), thẻ tham chiếu video/bài (thumbnail + thanh tiến trình + badge), sơ đồ luồng (ô → mũi tên → ô), thẻ cách/bước (cửa sổ giả + checklist tick + thanh tiến trình + caption lớn). Số liệu lấy từ lời nói/màn hình, không bịa.
- **Animation là yêu cầu ĐẶC BIỆT QUAN TRỌNG**: mọi phần tử vào/ra có chuyển động (fade + trượt + spring/overshoot), stagger theo word-timestamp, mũi tên vẽ nét, count-up số, tick pop, thanh tiến trình chạy, nền lưới trôi chậm, SFX nhẹ. Không bật/tắt cứng.
- Phụ đề chạy cả trên cảnh màn hình; làm tối nền khi hiện thẻ; thẻ số liệu có icon theo nghĩa (số vàng + đơn vị trắng); thẻ danh sách đánh số; khoanh vùng viền vàng; mô phỏng timeline/tiến trình "AI đang edit"; thẻ CÁCH n + icon (chi tiết mục 2b của file reference, rút từ video mẫu thứ 2).
- Chỉ bắt chước **phụ đề + minh họa + animation**; KHÔNG bắt chước việc dùng talking head toàn khung (vẫn theo 4.1).
- Dựng bằng template HTML+GSAP tham số hóa, chèn bằng `compose.py`. Mật độ: ≤1 cảnh toàn màn hình/45–60s, mỗi cảnh ≤10s, không chồng lên đoạn người dùng đang trình chiếu thật.

### 4.12 CHẾ ĐỘ "VIDEO XUẤT TỪ CAMTASIA" (khuyến nghị; đã chạy thật dự án Topview)
Khi file Camtasia đã có sẵn cam bo góc, con trỏ 350%, gain/loudness, B-roll/ảnh/video minh họa và chuyển cảnh người dùng tự làm: **KHÔNG dựng lại timeline bằng code** (sẽ lệch bố cục và có nguy cơ chạm vào phần có sẵn). Làm như sau:
1. Nhờ người dùng **xuất MP4 1920x1080 30fps từ bản đã duyệt** → đây là video nền (base). Âm thanh của base được **giữ nguyên bằng `-c copy`** (md5 trùng khớp bản gốc).
2. `protected.json` (từ `find_protected.js` + xác nhận bằng ảnh) = các đoạn demo/B-roll/minh họa có sẵn → `render_tv.py` **không vẽ gì** trong các đoạn này (kiểm tra: không điểm ảnh nào lệch >40, chênh trung bình ~3/255 do mã hóa lại; PSNR ~44 dB).
3. Quy trình (thư mục làm việc `<dự-án>-edit\`, đường dẫn trong script đang đặt cứng cho dự án Topview — sửa `V`, `PD`, `protected.json`):
   `transcribe_tv.py` (Whisper large-v3 trên âm thanh base) → **rà tay lỗi nhận dạng** rồi ghi `fix_transcript.py` (dict `FIX`: số đoạn → câu đúng; từ khớp giữ mốc Whisper, từ sửa được nội suy) → `ocr_scan_tv.py` (OCR+QR mỗi 4s trên base → tìm email/SĐT/key; QR của cv2 hay báo giả hộp rất lớn → kiểm bằng ảnh) → `zoom_plan.py` (con trỏ + click từ `.trec` ánh xạ qua timeline) → `plan_tv.py` (tác giả kế hoạch cảnh minh họa, CTA, Like/Sub, sketch, zoom theo click; **số liệu lấy từ lời nói/màn hình**) → `render_tv.py --stills t1,t2,.. outdir` (xem ảnh kiểm tra) → `render_all.py out.mp4 6` (dựng song song 18 khúc, ghép, copy âm thanh gốc; ~7 phút/15 phút video trên 12 nhân).
4. Mẫu lớp phủ có sẵn trong `tvlib.py` (vàng–đen): phụ đề (1 font Montserrat Bold, từ nhấn màu vàng; `subs_tv.py`), thẻ số liệu, sơ đồ luồng, danh sách đánh số, so sánh 2 cột, thẻ CÁCH/bước, caption lớn, thẻ tham chiếu, mô phỏng timeline, CTA, Like/Đăng ký/chuông, khoanh vùng (sketch). **Không dùng font nghiêng/serif nữa** (người dùng yêu cầu một font duy nhất; `tvlib.ital()` giờ trả về Montserrat ExtraBold).
5. Cam trong base nằm ở góc (vị trí đo theo khung: trái t<100s, phải về sau) → `cam_rect(t)` trong `render_tv.py`; **thẻ toàn màn hình và zoom đều dán lại ô cam gốc nên cam luôn nguyên vẹn**. Phụ đề căn giữa ≤1100px nên không đè cam; thẻ minh họa ẩn phụ đề (thẻ có caption riêng); CTA đặt trên phụ đề (y≈760).
6. **Cam (`cam_rect`)**: tính từ thông số Camtasia của track cam, không đoán: rộng = (1280 − cropTrái − cropPhải) × scale; tâm x = 960 + translation0 + (cropTrái − cropPhải)/2 × scale; tâm y = 540 − translation1; cao = 720 × scale (đổi theo từng nhóm clip, vd t<100,7 / <129,8 / <791 / ≥791 ở dự án Topview). Khi zoom phải **xoá ô cam khỏi khung (inpaint độ phân giải thấp `remove_cam`) trước khi phóng**, rồi dán lại cam gốc nguyên kích thước — nếu không cam bị phóng to chồng lên cam gốc (hai khuôn mặt).
7. **Click thật** nằm ở GUID `2b7b6af0` (bản ghi `<double t,int state>`, state 1 = nhấn, 2 = nhả); GUID `2b7b6af5` là phím đặc biệt (Backspace 8, Enter 13, Tab 9…), `2b7b6af1` là ảnh con trỏ (PNG) theo từng loại (0 mũi tên, 1 bàn tay, 3 I-beam = ô nhập chữ). Zoom gõ chữ lấy từ lời nói ("mình sẽ ghi/viết…") + click vào ô nhập.
8. **Khớp từng khung hình (bài học lớn)**: base của Camtasia có `start_time` = 1 khung (0,0333s). Giải mã mặc định (cfr) **nhân đôi khung đầu** làm mọi khung sau lệch 1 → khi dựng theo khúc phải dùng `-fps_mode passthrough`, `-ss = k/30 + 0,01` (đã đo: ra đúng khung k), `-frames:v` (không dùng `-t`), `-bf 0`, và khi ghép lại thêm `-itsoffset <start_time>` cho luồng hình; thời gian sự kiện của khung k = (k+1)/30. Kiểm tra: giải mã passthrough cả hai file rồi so từng chỉ số khung — các đoạn bảo vệ phải chênh trung bình ≤~2/255 (nhiễu mã hóa), không khung nào >5; số khung và `start_time` phải bằng bản gốc; âm thanh trộn Like/Sub rồi AAC 256k (SNR ~25 dB so với gốc, không nghe được).
9. **Taskbar Windows**: OCR đồng hồ có thể bỏ sót; dò thêm bằng so khớp biểu tượng Start (`matchTemplate` trên dải đáy 60px, 4 fps) → `TB_RANGES` trong `render_tv.py`; che bằng dải đen (14,14,14) từ y=1016 (không đụng ô cam). Ở dự án Topview chỉ lộ 150–169s (hộp thoại chọn ảnh).
10. **Phụ đề chọn lọc viết tay**: chạy `subs_tv.py` (in danh sách + cảnh báo mục không tìm thấy/bị bỏ vì chạm đoạn bảo vệ/thẻ) rồi xem ảnh kiểm tra; ~32 câu/15 phút (~200s).
11. Lưu ý: zoom chỉ dùng click thưa (≥12s), tránh đoạn bảo vệ/thẻ/sketch; sketch dùng hộp OCR; bài học: phụ đề burn-in làm lộ lỗi Whisper nên **bắt buộc rà transcript**.

---

## 5. QUY TRÌNH GIAI ĐOẠN 3 & TRẠNG THÁI SCRIPT
Nguồn: bản cắt đã duyệt. Bước dựng (4–5) **phải áp dụng mục 4.11** (phụ đề burn-in, cảnh minh họa, animation).
1. `plan_atoms.py` (giao track cam+mic với track màn hình thành "atom") → `render_units.py` dựng từng đơn vị (đã có sửa lỗi khung đen).
2. Quét trước (nền, lâu): `ocr_scan.py` (OCR+QR, mỗi 3–4s, **1 tiến trình**), `detect_taskbar.py` (từng file), `detect_taskswitch.py`, `trec_cursor.py`, `facetrack.py`.
3. Rà lại transcript phần giữ lại; loại nốt nói lắp/lặp/vô nghĩa.
4. Phân loại cảnh (xem ảnh ghép): demo màn hình / slide người dùng đã chiếu / cảnh không có màn hình / đoạn giải thích cần slide.
5. Dựng theo mục 4; `compose.py` (khúc 45s, chồng overlay, âm thanh, loudnorm+limiter); `export_srt.py` (xuất `.srt`) **và in phụ đề phong cách mẫu vào video (mục 4.11)**.
6. Kiểm tra mục 7, sửa, rồi giao.

Trạng thái: ✔ đã chạy thật (dự án Hermes) · ◐ đã thử riêng/tạo asset, **CHƯA ghép vào renderer** · ✘ chưa có.
**`render_units.py` / `build_overlays.py` hiện vẫn là LAYOUT CŨ (cam tròn, bộ chọn góc, zoom cam xen kẽ, pill trên-trái, cam toàn khung cho atom không màn hình). Phải sửa theo bảng này trước khi dựng thật.**

| Quy tắc | Cách làm | |
|---|---|---|
| Không cam toàn màn hình | Atom không màn hình → slide hook/tiêu đề toàn khung (`assets2.slide_*`) | ◐ renderer hiện sai |
| Khung cam dọc, dưới-phải cố định | Crop 540x720 từ cam 1280x720 quanh mặt (`facetrack`), scale 270x360, bo góc 22px, viền mảnh + bóng (`assets2.portrait_assets`), vị trí x=1622,y=692. Bỏ bộ chọn góc/zoom cam | ◐ |
| Con trỏ 350% | `trec_cursor.py` + `assets2.cursor_sprite(3.5)` (cao ~66px) vẽ lên khung nguồn 1920x1080 TRƯỚC zoom/thu nhỏ: `overlay@cur` + `sendcmd` x,y mỗi khung; mượt ~80ms; giữ vị trí khi không có sự kiện | ◐ |
| Gain 200% | `volume=2.0` rồi loudnorm 2 lượt + `alimiter` | ✔ loudnorm · ✘ volume |
| Zoom theo con trỏ / gõ chữ | Click thật (GUID `2b7b6af0`) qua `zoom_plan.py` + kế hoạch tay theo lời nói trong `plan_tv.py`; `render_tv.py`: smootherstep 0,9s, tâm Gauss, `remove_cam` + dán lại cam | ✔ (chế độ 4.12) |
| Làm mờ riêng tư | `ocr_scan_tv.py` (mỗi 4s) + regex → hộp mosaic+blur trong `render_tv.py` (`work/privacy.json`) | quét ✔ · làm mờ ✔ (Topview: không có gì cần mờ) |
| Cắt taskbar | `detect_taskbar.py` theo từng file; có → cắt 64px đáy khung nguồn, cửa sổ màn hình thu theo tỷ lệ mới | ◐ phát hiện ✔ |
| Bỏ chuyển tab | `detect_taskswitch.py` → xác nhận bằng ảnh → cắt | ◐ |
| Không khung đen | Đã sửa trong `render_units.py`; quét `scan_blank.py` | ✔ |
| Overlay giữa-dưới, không đè chữ | Dùng OCR kiểm chồng lấn; giảm số pill | ◐ `build_overlays.py` đang đặt pill trên-trái |
| Slide minh họa | `assets2.slide_hub / slide_compare / slide_steps`; chèn bằng cơ chế `cards.json` | ◐ asset ✔ |
| Sketch | `tvlib.sketch_box` (viền vàng vẽ dần + nhãn), hộp lấy từ OCR | ✔ |
| CTA | `tvlib.cta_card` (y≈760, mũi tên bounce) | ✔ |
| Like+Subscribe | video Like+Subscribe nền xanh của bạn tại `assets/youtube-subscribe-like-green.mp4` (chưa có thì dùng bản vẽ sẵn `tvlib.likesub`) → colorkey+despill → PNG → `tvlib.likesub_video`; âm thanh `volume=0.3` + `amix` trong `render_all.py` | ✔ |
| Giữ nguyên demo/B-roll/minh họa có sẵn | `find_protected.js` → `protected.json`; `cut_tscproj.js ... protected.json`; `render_tv.py` bỏ qua các mốc này, âm thanh `-c copy` | GĐ1 ✔ · GĐ3 ✔ |
| Phụ đề burn-in CHỌN LỌC viết tay (1 font, từ quan trọng vàng, 50px, gradient đen 1/3 màn hình dưới / dải bo khi ở trên, dưới cam) | `subs_tv.py` (neo theo transcript đã rà tay) → `tvlib.sub_layer` + dán lại cam | burn-in ✔ (chế độ 4.12) · `.srt` ✘ |
| Cảnh minh họa toàn màn hình (thẻ số liệu, tham chiếu, sơ đồ luồng, danh sách, so sánh, cách/bước, caption, timeline) | Template PIL vàng-đen vẽ từng khung (`tvlib.py` + `plan_tv.py`), trộn trong `render_tv.py` | ✔ (chế độ 4.12) |
| Animation (stagger, vẽ nét, count-up, tick, tiến trình, spring) | easing `out_back/out_expo` trong `tvlib.py` | ✔ · SFX ✘ |

Phong cách chung (đo từ video mẫu của người dùng): vàng nhấn `#F6E348`/`#FFD700`, chữ Montserrat ExtraBold (có dấu tiếng Việt), từ khóa vàng 1–3 từ, nền tối `#050508`–`#171E37`; pill nền đen mờ bo 10–14px; lower-third in hoa ~54px trên gradient đáy; thẻ chương nền đen có 3–5 ô số + "PHẦN n" vàng + tiêu đề lớn + thanh tiến trình pill ở đáy (bước hiện tại vàng). Chi tiết ở `references/phong-cach-mau.md` (phần cam tròn trong đó đã bỏ) và **`references/phong-cach-motion.md`** (phụ đề + cảnh minh họa + animation, vàng-đen).

---

## 6. GHI CHÚ KỸ THUẬT ĐÃ KIỂM CHỨNG

### File Camtasia (.tscproj)
- JSON version 7.0; `editRate = 705600000` tick/giây; 30fps → 1 khung = 23.520.000 tick; mọi `start/duration/mediaStart/mediaDuration` phải chia hết cho 1 khung.
- `timeline.sceneTrack.scenes[0].csml.tracks[]`: `medias[]`, `transitions[]`. Thường track 1 = cam (VMFile) + mic (AMFile); track 0 = màn hình (ScreenVMFile) + âm hệ thống; track 2+ = callout/slide người dùng chèn.
- `UnifiedMedia` = {video, audio} cùng `start/duration/mediaStart`. Cắt = nhân bản media, đổi `id` (mọi object có `id` số phải duy nhất), cập nhật `start` (ripple), `duration`, `mediaStart`, `mediaDuration` ở cả cấp UnifiedMedia và video/audio con.
- Tham số dùng ở Giai đoạn 3 (KHÔNG đụng ở Giai đoạn 1): `AMFile.attributes.gain` (2.0 = 200%), `loudnessNormalization`, `ScreenVMFile.parameters.cursorScale` (3.5 = 350%), `cursorOpacity`.

### File .trec (MP4 + hộp tùy biến)
- Luồng: video0 = màn hình (`tscc2`, 1920x1080), video1 = cam (h264 1280x720), audio0 = **mic**, audio1 = âm hệ thống (thường im).
- **Màn hình `tscc2` chỉ xuất khung khi nội dung đổi.** Sau khi tua `-ss`, khung đầu có thể đến trễ ~0,7s → lên nền thành **khung đen**. Sửa: tua sớm ≥3,2s (khung chốt cách nhau 2,667s) rồi `fps=30:start_time=0,trim=start=M:duration=D,setpts=PTS-STARTPTS`.
- **Con trỏ KHÔNG nằm trong khung hình.** Hộp `TSCM` cuối file (box size=1 → 64-bit; các chunk `DATA`): GUID `2b7b6af2` = bản ghi 16 byte `<double t, int32 x, int32 y>`; `t` = giây từ đầu video (âm = 3s đếm ngược), x,y = pixel 1920x1080; theo sự kiện (dày ~1 kHz), bản ghi cuối là rác (t rất âm). Vị trí tại T = bản ghi cuối có t ≤ T (nội suy nếu cách <0,1s). Đã xác nhận: giây 44,8 con trỏ đúng nút "+" mở tab mới. GUID `2b7b6af5` (`<double t,int a,int b>`) = sự kiện bấm (chưa phân loại chính xác). Đọc bằng `scripts/trec_cursor.py`.
- Sprite con trỏ: mũi tên Windows đen viền trắng, cao ≈66px (350%), đầu mũi tên đúng (x,y).

### Taskbar
- Quay vùng → không có; quay toàn màn hình → có, cao ~60px, đồng hồ/ngày ở góc phải dưới. Nhận diện bằng OCR đồng hồ/ngày vùng 520x110 góc phải dưới (`detect_taskbar.py`), bỏ phiếu 5 khung/file; có → cắt 64px đáy (không cắt khi không có, tránh mất chân trang slide).

### Làm mờ riêng tư
- QR: `cv2.QRCodeDetector().detect` chạy được (~0,4s/khung 1080p). OCR: `rapidocr-onnxruntime` nhận đúng email (tin cậy 0,98).
- **OCR chậm trên CPU: ~7s/khung 1080p; GPU onnxruntime không chạy được với CUDA 12 pip hiện có.** Chạy **1 tiến trình**, lấy mẫu 3–4s, bỏ qua khung giống khung trước, chạy nền (3 tiến trình song song còn chậm hơn).
- Mẫu cần mờ: email, SĐT (`(0|\+84)\d{9,10}`), chuỗi ≥20 ký tự lẫn chữ-số (key/token/password), `sk-…`, bot token `\d{8,}:[\w-]{30,}`, IP, QR, ô password. Dùng mosaic (pixelize)+blur để không khôi phục được; mở rộng 10px; giữ từ lúc xuất hiện đến lúc biến mất +0,3s.

### Phát hiện lỗi hình
- `scan_blank.py`: khung "chết" = vùng cửa sổ màn hình gần đồng nhất VÀ tối (p95−p5 ≤12 và p95 <60). `blackdetect` của ffmpeg báo sai với giao diện tối.
- `detect_taskswitch.py`: bảng Alt-Tab = vùng giữa xám trung tính rộng + viền xanh cửa sổ chọn → chỉ trả **ứng viên**, phải xem ảnh xác nhận (có thể nhầm hộp thoại).

---

## 7. KIỂM TRA TRƯỚC KHI GIAO (bắt buộc; tự xem ảnh bằng mắt)
1. Ảnh ghép 1 khung/20s + ảnh các cảnh có overlay/slide/zoom/Like-Subscribe → xem từng ảnh (không xuất cả video chỉ để xem một cảnh).
2. Máy (chỉ quét/đo, **không sửa** đoạn có sẵn): `scan_blank.py` (0 run); quét lại OCR/QR thành phẩm (không còn email/SĐT/key/QR); không còn taskbar (OCR đồng hồ đáy); `detect_taskswitch.py` (không còn Alt-Tab); cam không cắt đầu/thân; con trỏ hiện (350%); overlay không đè chữ lớn; loudness/đỉnh sau mã hóa AAC; độ dài video ≈ audio; khớp tiếng–hình.
3. Video dài: dựng/ghép theo khúc; kiểm tra khung chốt của file nguồn trước khi dựng.
4. Đối chiếu đoạn demo/B-roll/minh họa có sẵn (mục 2.4 / 4.0) trên **video xuất cuối**: so sánh khung hình + độ dài + âm thanh (băm/độ lệch) với nguồn → xác nhận y hệt, KHÔNG bị cắt/zoom/overlay/làm mờ/đổi tiếng/đổi âm lượng/phụ đề đè lên. Lệch → sửa quy trình, dựng lại.
5. Báo cáo: đã làm gì, bỏ mấy phút, điểm cần xem lại, giới hạn còn lại. **Không báo "xong" khi chưa xem khung hình thật.**

## 8. TUYỆT ĐỐI KHÔNG
- Dùng talking head toàn màn hình · khung tròn · che đầu/thân · đổi vị trí khung liên tục
- Để lộ QR/email/SĐT/API key · để lộ taskbar Windows · để lộ cảnh chuyển tab · để khung đen
- Đảo/sửa lời nói · cắt câu có nội dung thật · ghi đè file gốc
- Overlay đè chữ quan trọng · overlay lại thứ người dùng đã tự chiếu
- Sang Giai đoạn 3 khi chưa được duyệt bản cắt
- Cắt/sửa/phủ bất cứ thứ gì lên đoạn demo, B-roll hoặc video minh họa người dùng đã có sẵn, ở BẤT KỲ bước nào kể cả hoàn thiện cuối (mục tối thượng, 2.4, 4.0) · cắt mất lời thật chỉ vì nghi là ầm ừ

## 9. BẪY KỸ THUẬT ĐÃ GẶP (đừng lặp lại)
- NVENC lỗi → dùng `libx264`.
- ffmpeg `overlay` + `-itsoffset`/`setpts` trễ → **deadlock** khi nhiều overlay. Cách đúng: mỗi PNG là input `-loop 1 -t <độ dài khúc>` từ t=0 + `fade=t=in:st=<giây>:alpha=1`; video có alpha dùng `tpad` trong suốt.
- Vẽ thanh tiến trình SAU gradient lower-third (nếu không bị tối).
- Tên file đoạn = mã băm nội dung (không cần xóa file cũ; lệnh `rm` dạng glob bị hệ thống chặn).
- Tự phát hiện nói-lại bằng độ tương đồng văn bản → cắt nhầm câu thật; chỉ dùng danh sách tay.
- OCR nhiều tiến trình song song chậm hơn 1 tiến trình.
- Đỉnh âm thanh: dùng `alimiter` mạnh (limit ~0,5); AAC làm tăng đỉnh 1–3 dB; tiếng click mic hiếm có thể vượt 0 dBFS.
- Python Windows Store alias không dùng được → dùng `D:\EDIT VIDEO CLAUDE\TOOLS\Python312\python.exe` / venv.
- `faster-whisper` cần `av<17` (dùng `--only-binary :all: "av<17"`).

## 10. File trung gian (giữ lại để sửa từng chi tiết)
`transcript.words.json`, `cut-plan.md`, `manual_cuts.json`, `cuts.json`, `units.json`, `overlays.json`, `ocr.json`, `privacy.json`, ảnh storyboard… nằm trong thư mục làm việc của dự án.
