# edit-video-dai-youtube

Skill cho **Claude Code** + bộ công cụ để edit video YouTube dài (hướng dẫn màn hình + talking head, tiếng Việt) của kênh **Editor Huy**.

> ### 🎥 Xử lý được CẢ HAI cách — không bắt buộc Camtasia, không cần xuất video
> 1. **Tải file dự án từ app quay/dựng video** (ví dụ file Camtasia `.tscproj`/`.trec`) — **không cần xuất ra video**, Claude cắt trực tiếp trên file dự án.
> 2. **HOẶC chỉ cần tải video thô lên** (file `.mp4`/`.mov`/`.mkv`… quay bằng OBS, Loom, ScreenFlow, QuickTime, Bandicam, CapCut, Zoom, điện thoại…) — **không cần file Camtasia**.
>
> Dùng được với **hầu hết ứng dụng quay màn hình**; bạn chọn cách nào tiện hơn.

## 🧭 Giới thiệu skill

| Tên Skill | Mô tả | Áp dụng khi | Phù hợp với ai |
|---|---|---|---|
| **Skill Edit Video YouTube Dài**<br>(video hướng dẫn quay màn hình + talking head; từ video thô của **bất kỳ app quay màn hình nào** hoặc file Camtasia) | • Tự động cắt phần thừa: khoảng lặng dài, ừm/ờ/à, nói lắp, nói lại, đoạn chờ (có bước duyệt trước khi dựng)<br>• Tự động chèn phụ đề chọn lọc, chỉ những câu quan trọng, từ khóa tô vàng, có lớp phủ đen nhẹ phía dưới<br>• Tự động zoom vào thao tác đang hướng dẫn (bấm nút, gõ chữ vào ô nhập), mượt và không lạm dụng<br>• Tự động khoanh vùng (sketch) tính năng đang giới thiệu<br>• Tự động dựng thẻ minh họa animation toàn màn hình (so sánh, sơ đồ luồng, số liệu), chuyển cảnh nhẹ, CTA, nút Like/Subscribe<br>• Tự động làm mờ thông tin riêng tư, che taskbar; **giữ nguyên tuyệt đối B-roll và demo bạn đã làm sẵn** | Video hướng dẫn dài (10–30 phút trở lên) **vừa quay xong chưa cắt**, từ **bất kỳ ứng dụng quay màn hình nào** (OBS, Camtasia, Loom, ScreenFlow, QuickTime, Bandicam…). **Tải file dự án từ app (không cần xuất video) HOẶC chỉ cần tải video thô lên** — không bắt buộc file Camtasia. Cần xử lý, cắt và edit nâng cấp video sẵn sàng đăng YouTube.<br><br>*Lưu ý: Claude cắt trên video thô → bạn xem bản cắt và duyệt → Claude dựng hoàn thiện trên bản cắt đã duyệt (nếu bạn tự chỉnh trong app khác, hãy xuất bản đã duyệt ra MP4 1080p30).* | Người làm kênh YouTube hướng dẫn phần mềm, công cụ AI hoặc kiến thức có thao tác trên màn hình, đang tự quay và tự dựng; muốn giảm hàng giờ chỉnh sửa mà vẫn giữ video chuyên nghiệp, dễ theo dõi và đúng phong cách thương hiệu của mình. |

Quy trình 3 giai đoạn có cổng duyệt:
1. **Cắt thô** → giao lại **video đã cắt** (`.mp4`, nếu bạn gửi video thô) hoặc file Camtasia `.tscproj` đã cắt (nếu bạn gửi dự án Camtasia), kèm `cut-plan.md`
2. **Duyệt** bản cắt (xem trực tiếp video, hoặc mở trong Camtasia)
3. **Dựng hoàn thiện** → video `.mp4` (phụ đề in sẵn) + `.srt`

Toàn bộ quy tắc nằm trong [`SKILL.md`](SKILL.md) (file chuẩn); ghi chú thêm ở [`references/`](references/).

## 🎬 Xem Demo Video Hoàn Thiện

> ### 🤖 Toàn bộ phần chèn và edit bên dưới đều do **Claude TỰ ĐỘNG thực hiện** — từ phụ đề, chuyển cảnh, zoom, sketch, thẻ minh họa animation, CTA cho tới Like/Subscribe. Không dựng tay một khung hình nào.

Các ảnh chụp từ video **Topview AI Film Studio 2** đã dựng xong bằng skill này (tông vàng–đen thương hiệu **EDITOR HUY**): phụ đề chọn lọc, chuyển cảnh, zoom, sketch, thẻ minh họa toàn màn hình, CTA và Like/Subscribe — **tất cả do Claude tự động chèn và edit**.

| 📝 Caption lớn cho câu chốt | 💬 Phụ đề gradient + từ khóa vàng |
|---|---|
| ![Caption lớn cho câu chốt](docs/demo/01-caption-lon-cau-chot.webp) | ![Phụ đề gradient, từ quan trọng màu vàng](docs/demo/02-phu-de-gradient-tu-khoa-vang.webp) |
| *Thẻ toàn màn hình: "tạo video không tốn **credit**", căn giữa, nền làm tối và mờ.* | *Phụ đề 1 font, gradient đen nhẹ phủ 1/3 màn hình dưới, nằm dưới talking head.* |

| 🔀 Chuyển cảnh dissolve | ⌨️ Zoom khi gõ chữ vào ô nhập |
|---|---|
| ![Chuyển cảnh dissolve nhẹ](docs/demo/03-chuyen-canh-dissolve.webp) | ![Zoom khi gõ chữ vào ô nhập](docs/demo/04-zoom-go-chu-o-nhap.png) |
| *Dissolve ~0,5s kèm đẩy nhẹ, chỉ đặt ở điểm đổi cảnh thật.* | *Zoom vừa phải, tâm cố định, con trỏ luôn nằm trong khung.* |

| ✏️ Sketch khoanh vùng | ⚖️ Thẻ so sánh 2 cột |
|---|---|
| ![Sketch khoanh vùng Click to Edit](docs/demo/05-sketch-khoanh-vung-click-to-edit.webp) | ![Thẻ so sánh 2 cột chọn model](docs/demo/06-the-so-sanh-2-cot.png) |
| *Khoanh viền vàng + nhãn "Click to Edit" sau khi giao diện đã hiện đủ và ổn định.* | *Thế giới phức tạp vs đơn giản (GPT-6 Astra, Claude Fable 5, Claude Opus 5 / Qwen 3.8 Flash).* |

| 🔗 Sơ đồ luồng animation | 🔢 Thẻ số liệu |
|---|---|
| ![Sơ đồ luồng animation Upscale](docs/demo/07-so-do-luong-animation.webp) | ![Thẻ số liệu 200 skill](docs/demo/08-the-so-lieu-200-skill.webp) |
| *Video nháp 480p → Upscale → 1080p · 2K · 4K, mũi tên vẽ dần.* | *Icon + số lớn "200+ skill" + caption vàng.* |

| 👉 CTA căn giữa phía dưới | 👍 Like & Subscribe (video riêng) |
|---|---|
| ![CTA Link ở phần mô tả](docs/demo/09-cta-link-phan-mo-ta.webp) | ![Like và Subscribe từ video của người dùng](docs/demo/10-like-subscribe-video-rieng.webp) |
| *Thẻ "Link ở phần mô tả" căn giữa phía dưới, mũi tên nảy.* | *Video nền xanh của kênh, key xanh, giảm âm lượng, đặt góc trên trái.* |

*Ảnh từ bản đã duyệt (v5), **toàn bộ do Claude tự động chèn và edit**; số liệu trong demo là snapshot ngày 15/10/2026.*

## Cài trên laptop mới (Windows)
1. Cài **Claude Code** (hoặc app Claude desktop) và đăng nhập.
2. Clone repo:
   ```powershell
   git clone <URL kho mã nguồn của bạn>
   cd edit-video-dai-youtube
   ```
3. Chạy cài đặt (cài ffmpeg, Node.js, Python 3.12, git, gh; tạo venv; cài thư viện; chép skill vào `%USERPROFILE%\.claude\skills\`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File setup\install.ps1 -Work "D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\video-edit-work"
   ```
4. Mở lại terminal, kiểm tra: `ffmpeg -version`, `node -v`, `<Work>\venv\Scripts\python.exe -c "import faster_whisper, cv2, rapidocr_onnxruntime"`.
5. Lần chạy đầu `transcribe.py` sẽ tự tải model Whisper `large-v3` (~3 GB, cần internet). Cần GPU NVIDIA ≥4 GB VRAM cho chạy nhanh (không có GPU vẫn chạy được nhưng rất chậm: sửa `device`/`compute_type` trong `scripts/transcribe.py`).
6. Dùng: trong Claude Code gọi skill `edit-video-dai-youtube` và gửi **file dự án từ app (không cần xuất video)** HOẶC **video thô vừa quay (bất kỳ app nào)**.

## Yêu cầu máy
- Windows 10/11, ≥16 GB RAM, ổ đĩa trống ≥100 GB (file `.trec` rất lớn; thư mục trung gian ~8 GB mỗi video 1 giờ).
- Một ứng dụng quay màn hình bất kỳ (Camtasia, OBS…). Camtasia chỉ cần nếu bạn muốn nhận/duyệt bản cắt dưới dạng file dự án `.tscproj`.
- GPU NVIDIA (khuyến nghị) cho Whisper. ffmpeg không cần NVENC (dùng `libx264`).

## Lưu ý quan trọng
- Các script có **đường dẫn cứng** theo máy gốc (ví dụ `PROJ = "D:/EDIT VIDEO CLAUDE/VIEC-DANG-LAM/camtasia/...tscproj"`, `D:/EDIT VIDEO CLAUDE/VIEC-DANG-LAM/...`). Khi dùng cho dự án mới, Claude sẽ sửa các biến này; nếu tự chạy, hãy sửa trước.
- Font **Montserrat** (SIL OFL) đã kèm trong `fonts/`; script tự ưu tiên font trong repo.
- Công cụ cắt `cut_tscproj.js` **chưa được kiểm thử trong app Camtasia** (chỉ kiểm tra cấu trúc JSON). Nếu Camtasia không mở được file `-CAT.tscproj`, báo lại để sửa.
- Bộ dựng Giai đoạn 3 (`render_units.py`, `build_overlays.py`) vẫn là bố cục cũ; các quy tắc mới (khung cam dọc, con trỏ 350%, zoom, làm mờ…) mới có asset/bản thử, chưa ghép vào renderer. Xem bảng trạng thái trong `SKILL.md` mục 5.
- Phong cách motion mẫu (phụ đề sans đậm + serif nghiêng vàng, cảnh minh họa toàn màn hình, animation, tông vàng–đen) đã được đặc tả trong `SKILL.md` mục 4.11 và `references/phong-cach-motion.md`; **đã hiện thực ở chế độ "video xuất từ Camtasia"** (`SKILL.md` mục 4.12: `tvlib.py`, `render_tv.py`, `render_all.py`, `plan_tv.py`...). Font nghiêng dùng Cormorant Infant có sẵn trong Windows.
- **Cắt ầm ừ:** cắt mọi ừm/ờ/à (SKILL.md 2.0b); âm dính liền từ phải xác minh bằng Whisper lại trước khi cắt.
- **Đoạn demo / B-roll / video minh họa có sẵn** trong file của bạn được giữ nguyên TUYỆT ĐỐI ở mọi bước (cắt, dựng, hoàn thiện cuối): không cắt/xử lý/phủ overlay/đổi âm thanh (SKILL.md 2.4 và 4.0; `scripts/find_protected.js`, tham số `protected.json` của `cut_tscproj.js`).
- `assets/youtube-subscribe-like-green.mp4`: video Like+Subscribe nền xanh của bạn (tự đặt vào; chưa có thì skill dùng bản vẽ sẵn) (dùng lại cho mọi video; key xanh + giảm âm thanh khi dùng).
- Không commit file video/âm thanh/`.trec`/`.tscproj` (đã chặn bởi `.gitignore`).

## Cấu trúc
```
SKILL.md            quy trình + toàn bộ quy tắc (skill của Claude Code)
references/         bản sao quy tắc, ghi chú kỹ thuật .trec/.tscproj, phong cách mẫu (+ phong-cach-motion.md)
scripts/            công cụ: cắt (make_audio.js, transcribe.py, plan_cuts.py, cut_tscproj.js),
                    dựng (plan_atoms.py, render_units.py, build_overlays.py, compose.py, assets*.py),
                    quét/QA (ocr_scan.py, detect_taskbar.py, detect_taskswitch.py, scan_blank.py, trec_cursor.py)
fonts/              Montserrat
setup/install.ps1   cài đặt tự động cho máy mới
requirements.txt    thư viện Python (đã ghim phiên bản)
```
