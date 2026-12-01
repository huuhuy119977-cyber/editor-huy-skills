---
name: video-ai-sinh-noi-dung
description: Ứng dụng AI trong dựng video - viết prompt ảnh/video AI nhất quán theo từng cảnh (khối nhân vật + phong cách giữ nguyên mọi cảnh), tạo giọng đọc AI tiếng Việt (Edge TTS miễn phí), kiểm lỗi hình AI (mờ, giật, mặt thay đổi), quy trình tạo ảnh/video/bối cảnh/storyboard bằng dịch vụ AI đã kết nối (luôn hỏi chi phí và xin đồng ý trước), và nêu rõ phần máy này không làm được (lip sync, xoá vật thể, mở rộng khung bằng AI). Dùng khi người dùng nói "tạo ảnh/video bằng AI", "viết prompt", "giọng AI", "nhân vật nhất quán", "tạo bối cảnh AI", "storyboard AI", "kiểm tra hình AI".
---

# AI trong dựng video

Script `scripts/ai_tools.py`:
```bash
T="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-ai-sinh-noi-dung/scripts/ai_tools.py"
python -I $T prompts scenes.json --bible bible.json --out prompts.json [--need 1,3,5]
python -I $T voice "<văn bản>" out.mp3 [--voice vi-VN-NamMinhNeural] [--rate -4%] [--pitch -2Hz]
python -I $T voices                      # giọng tiếng Việt có sẵn
python -I $T qc <ảnh|video> [--ref ảnh_nhân_vật]
```

## Làm được ngay trên máy (miễn phí)
- **Giọng đọc AI** (`voice`): Edge TTS (NamMinh nam, HoaiMy nữ). Cần internet; tự thử lại khi bị từ chối. Số/ngày/từ viết tắt viết bằng chữ cho đọc đúng (xem `tao-video-giai-thich-noi-bat/references/narration-guide.md`). Giọng AI nghe hơi máy: nói rõ với người dùng; **chưa nghe bằng tai**.
- **Khung prompt nhất quán** (`prompts`): từ `bible.json` (style, character, palette, aspect, seed, negative) + cảnh cần hình, tạo `prompts.json`. **Em phải điền `subject_en`** (tiếng Anh, cụ thể: chủ thể + hành động + bối cảnh đúng ý câu), rồi ghép template. Giữ nguyên khối `character`/`style`/`seed` ở MỌI cảnh để nhân vật nhất quán.
- **Kiểm lỗi hình AI** (`qc`): cờ mờ/độ phân giải thấp, nhảy khung/nháy, số mặt đổi giữa các khung, lệch màu so với ảnh tham chiếu. Cờ chỉ là gợi ý (dò mặt Haar có thể nhầm); **luôn xem khung hình bằng mắt**: bàn tay/ngón, chữ trong hình, vật thể biến dạng, logo lạ, mắt, nhất quán nhân vật.
- Ảnh/video AI tạo xong → đưa vào dựng qua `video-footage-tu-tim insert` / `video-minh-hoa-bo-cuc` (ảnh thẻ, toàn khung) / `video-hieu-ung-nang-cao` (PiP, split).

## Tạo ảnh/video bằng dịch vụ đã kết nối (có thể tốn tiền)
Máy này **không có model tạo ảnh/video cục bộ**. Phiên làm việc có thể có dịch vụ ngoài (tìm bằng ToolSearch từ khoá `generate image`, `generate video`, `firefly`, `canva`): ví dụ công cụ tạo ảnh/video của Higgsfield, Adobe Firefly, Canva — **chỉ dùng nếu thấy công cụ trong phiên**, không giả định có.
Quy tắc bắt buộc:
1. **Hỏi trước mỗi lần tạo:** nói dịch vụ nào, bao nhiêu cảnh, ước tính chi phí/credit (dùng công cụ báo giá/số dư của dịch vụ nếu có), và chờ người dùng đồng ý. Tạo thử **1 cảnh** trước khi tạo hàng loạt.
2. **Không tải khuôn mặt/video riêng tư của người dùng hoặc người khác lên dịch vụ** khi chưa được cho phép rõ; không tạo hình giống người thật (người nổi tiếng, người quen) hoặc "khách hàng giả" để trình bày như thật.
3. Gắn nhãn nội dung AI khi nền tảng yêu cầu; không dùng AI để giả mạo bằng chứng, đánh giá, kết quả.
4. Sau khi nhận hình: `qc` + xem bằng mắt; sai thì sửa prompt (chỉ đổi một thứ mỗi lần), giữ seed.

### Prompt tốt (ảnh/video)
Chủ thể + hành động → bối cảnh → ánh sáng → ống kính/khung (medium close-up, low angle) → chuyển động máy (slow push-in, pan) → phong cách/bảng màu → `aspect 9:16` → negative (text, watermark, extra fingers, deformed hands, blurry). Video: 3–5 giây mỗi clip, một chuyển động chính, mô tả hành động đơn giản. Nhân vật nhất quán: dùng ảnh tham chiếu của dịch vụ (nếu hỗ trợ), mô tả ngoại hình y hệt mỗi cảnh, cùng seed.

## Không làm được cục bộ (nói rõ, không hứa)
- **Lip sync AI, đổi giọng, lồng tiếng đa ngôn ngữ:** chỉ qua dịch vụ ngoài (nếu có công cụ trong phiên), cần sự đồng ý của người có giọng/mặt.
- **Xoá vật thể bằng AI, mở rộng khung hình (outpaint), nâng độ phân giải AI:** chỉ qua dịch vụ ngoài. Cục bộ chỉ có `delogo` (logo cố định) và `export.py fmt --fit blur` (nền mờ) của ffmpeg.
- **Tạo storyboard bằng AI:** tạo ảnh phác từng cảnh theo `prompts.json` qua dịch vụ ngoài; hoặc dùng `video-ke-hoach breakdown` ra storyboard có ảnh từ video thật.

## Kiểm tra thực tế các dịch vụ đã kết nối (2026-11-04)
Em đã gọi thử các lệnh chỉ-đọc (không tạo gì, không tốn tiền):
| Dịch vụ trong phiên | Kết quả kiểm | Hệ quả |
|---|---|---|
| Công cụ tạo ảnh/video kiểu Higgsfield (`generate_image`, `generate_video`, motion control, lồng tiếng, mở rộng video) | **Gói free, 0 credit, không có lượt miễn phí** (`balance`) | Chưa tạo được gì. Cần người dùng nạp credit/nâng gói rồi mới làm. Có model như Grok Video 1.5, Seedance 2.5 (text-to-video, image-to-video, video_extension, video_edit). |
| Adobe (Photoshop/Express/Premiere qua connector) | Tài liệu connector ghi: **tạo ảnh AI, xoá vật thể, thay nền theo prompt, upscale AI không có trong môi trường này**; chỉ `image_generative_expand` (mở rộng khung ảnh) dùng được; cắt video theo mốc không có | Không dùng Adobe cho tạo ảnh/xoá vật thể. Mở rộng khung **ảnh** làm được (cần tải ảnh lên Adobe + đăng nhập). |
Trước khi tạo bất kỳ nội dung nào: gọi lại `balance`/`models_explore`/báo giá, nói rõ chi phí, **xin đồng ý**, thử 1 cảnh. Không đưa mặt/video riêng tư lên dịch vụ ngoài khi chưa được phép.

### Từng kỹ năng AI: trạng thái
- Tạo ảnh AI, tạo video AI, bối cảnh AI (#98, #99, #103): sẵn quy trình (prompt khung nhất quán bằng `ai_tools.py prompts`) nhưng **chưa chạy được vì 0 credit**.
- Lip sync AI (#101): chỉ qua dịch vụ ngoài nếu model hỗ trợ (cần credit + sự đồng ý của người có mặt/giọng). Chưa kiểm model cụ thể.
- Xoá vật thể bằng AI (#104): **Adobe không hỗ trợ**; dịch vụ khác cần credit. Cục bộ chỉ có `delogo` cho logo cố định của chính người dùng.
- Mở rộng ảnh/video (#105): ảnh qua Adobe `image_generative_expand` (dùng được); video qua Seedance `video_extension` (cần credit); cục bộ dùng `video-xuat-ban-qc export.py fmt --fit blur`.

## Lồng tiếng cho video không có tiếng (dub.py)
`python -I scripts/dub.py video.mp4 kichban.txt out.mp4 [--voice vi-VN-NamMinhNeural] [--words words.json]` — giọng AI (Edge TTS, miễn phí, đọc từng câu có thử lại), ghép vào video, chuẩn −14 LUFS, và `words.json` cho phụ đề: **chữ lấy theo kịch bản** (giọng máy khiến whisper nghe sai dấu), mốc thời gian theo giọng đọc. Lời dài hơn video: giữ khung cuối đứng yên (báo rõ). Số/ngày/viết tắt viết bằng chữ trong kịch bản. Chưa nghe bằng tai: người dùng nghe lại.
