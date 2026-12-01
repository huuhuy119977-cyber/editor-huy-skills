# QUY TẮC EDIT VIDEO YOUTUBE DÀI — Editor Huy

Áp dụng cho: video hướng dẫn quay bằng Camtasia (màn hình + talking head), dài 20–90 phút, tiếng Việt.
Đầu vào: **file Camtasia thô** vừa quay xong. Đầu ra: video hoàn thiện (.mp4) + phụ đề (.srt).

---

## 1. QUY TRÌNH 3 GIAI ĐOẠN (có cổng duyệt, không được bỏ bước)

| Giai đoạn | Việc làm | Giao cho Editor Huy | Dừng chờ? |
|---|---|---|---|
| **1. Cắt thô** | Chỉ cắt phần thừa (im lặng, ầm ừ, nói lắp, nói lại, đoạn chờ, đoạn vô nghĩa). **Không xử lý bất cứ thứ gì khác** | **File Camtasia (.tscproj) đã cắt** — không phải video — để mở trong Camtasia kiểm tra + `cut-plan.md` | **Có** |
| **2. Duyệt** | Người dùng mở Camtasia xem bản cắt → duyệt, hoặc yêu cầu cắt lại (khôi phục / cắt thêm đoạn cụ thể) | — | Chờ duyệt |
| **3. Dựng hoàn thiện** | Chỉ bắt đầu SAU KHI được duyệt. Dựng toàn bộ theo mục 3–5 | Video .mp4 hoàn thiện + `.srt` + báo cáo | Kết thúc |

- Không bao giờ ghi đè file gốc. Mọi bản cắt là file mới (`<tên>-CAT.tscproj`).
- Giai đoạn 1 tuyệt đối không đổi âm lượng, con trỏ, bố cục, không thêm overlay.

---

## 2. QUY TẮC CẮT (Giai đoạn 1)

**Phải cắt:**
1. Khoảng im lặng dài: im > 3,5s còn ~1,8s; chờ dài > 8s (tải file, cài đặt, AI đang chạy) còn ~2,5s.
2. **Ầm, ừ, ờ, à, hừm** và tiếng thở/âm thanh có giọng nhưng không phải lời.
3. **Nói lắp**: lặp từ/cụm ngay liền nhau ("các các bạn", "là cái là cái") → bỏ bản lặp, giữ bản cuối.
4. **Nói lại cả câu/đoạn nhiều lần → giữ LẦN CUỐI** (lần cuối thường trọn vẹn nhất), bỏ các lần trước.
5. Câu bỏ dở rồi nói lại; đoạn **thật sự vô nghĩa** (không mang thông tin).
6. Đoạn nhận dạng giọng "ảo" ở chỗ im lặng (kiểm tra năng lượng âm thanh trước khi kết luận).

**Không được:**
- Đảo thứ tự, ghép lại, sửa lời nói. **Chỉ bỏ, không sắp xếp lại.**
- Cắt giữa từ; cắt cụt hơi (đệm 2–4 khung, cắt ở chỗ lặng nhất ±0,15s).
- Cắt câu có nội dung thật chỉ vì "giống" câu khác (đã từng cắt nhầm khi dùng so khớp văn bản tự động) → nói lại phải kiểm bằng mắt/bản ghi trước khi cắt.

**Bắt buộc kèm theo:** `cut-plan.md` liệt kê từng đoạn cắt (mốc thời gian gốc, độ dài, lý do, nội dung bị bỏ) để người dùng đối chiếu trong Camtasia.

---

## 3. QUY TẮC DỰNG (Giai đoạn 3)

### 3.1 Bố cục và Talking head
- **KHÔNG BAO GIỜ** dùng video talking head làm cảnh toàn màn hình (kể cả đoạn đầu video). Khi không có màn hình: hiện **slide** (tiêu đề/hook) toàn khung, talking head vẫn ở khung nhỏ.
- **Khung talking head = hình dọc (chữ nhật bo góc), KHÔNG dùng khung tròn.** Vừa đủ phần thân trên: **thấy trọn đầu + vai + ngực**, đỉnh đầu có khoảng trống phía trên, **khung không được cắt đầu hay cơ thể**.
- **Vị trí mặc định: góc dưới bên phải. Hạn chế đổi vị trí tối đa** — chỉ đổi khi khung che nội dung quan trọng liên tục ≥ 10s, và giữ vị trí mới tối thiểu 10s. Không nhảy qua lại.
- Nội dung màn hình giữ nguyên vẹn, không bị méo/cắt mất.

### 3.2 Con trỏ chuột và Zoom
- **Luôn hiển thị con trỏ chuột, scale 350%** (to, rõ). Dữ liệu vị trí con trỏ nằm trong file `.trec` (không có sẵn trong khung hình).
- **Tự động zoom theo con trỏ** vào phần đang thao tác/hướng dẫn: **zoom vừa phải (≈1,25–1,4×, không quá to)**, vào/ra mượt (~0,5s), giữ 2–5s. **Chỉ zoom khi cần thiết** (vừa click vào mục nhỏ/khó thấy, hoặc con trỏ dừng lại chỉ vào thông tin); tránh lạm dụng: tối thiểu cách nhau ~10s, tổng thời gian zoom ≤ ~20% video. Chữ trong vùng zoom phải đọc được.

### 3.3 Âm thanh
- **Gain âm lượng gốc lên 200%** (bật chuẩn hóa loudness), rồi chuẩn hóa/giới hạn đỉnh để không vỡ tiếng.
- Mục tiêu ≈ −16 đến −14 LUFS, đỉnh ≤ −1 dBTP. Hiệu ứng âm thanh (nếu có) dùng âm thanh thật, không tự sinh bằng code.

### 3.4 Chữ overlay (pill, lower-third, CTA)
- Những gì người dùng **thực sự đã trình chiếu minh họa trên màn hình lúc quay → không thêm overlay nhắc lại**.
- Nếu cần overlay: **ưu tiên vị trí giữa-dưới khung hình** (cùng vị trí lớp phủ lower-third). **Không đè lên chữ/số liệu quan trọng đang hiện** trong video; nếu trùng thì dời chỗ hoặc bỏ.
- Từ khóa tô vàng (1–3 từ). Bám đúng lúc nói; không để chữ treo quá ý. Tối đa 1–2 overlay cùng lúc.
- **Mọi thông tin có số liệu/giá/ngày hiện lên phải có nguồn** (từ lời nói hoặc màn hình), không viết theo trí nhớ.

### 3.5 Slide minh họa (đoạn giải thích học thuật)
- Khi người dùng **giải thích khái niệm** (ví dụ "OpenRouter là đơn vị trung gian…", "VPS là gì", "MCP là gì") → **tự tạo hình minh họa dạng slide** và **chiếu toàn màn hình** trong lúc nói (talking head vẫn hiện).
- Phong cách: nền đen/xám đậm `#141414`, nhấn vàng `#FFD700`, tiêu đề lớn (từ khóa vàng), sơ đồ thẻ bo góc + đường nét đứt vàng, chân trang tên kênh. Mỗi slide một ý, ≤ 12s.

### 3.6 Sketch motion (khoanh vùng)
- Dùng **hiệu ứng khoanh/vẽ nét (sketch)** để khoanh thông tin quan trọng người dùng đang hướng dẫn (ô nhập, nút, dòng chữ chính): khung nét vàng vẽ tay + nền vàng nhạt, có thể kèm nhãn ngắn. Hiện đúng lúc nói, tự tắt sau 2–4s. Dùng có chọn lọc.

### 3.7 Call to action (CTA)
- **Mỗi khi người dùng kêu gọi hành động** ("link ở phần mô tả", "thông tin bên dưới phần mô tả", "bấm đăng ký"…) → thêm **motion CTA** (thẻ nổi, có mũi tên chỉ xuống/bounce) ở giữa-dưới.
- **Motion Like & Đăng ký kênh "Editor Huy"**: chèn **tối thiểu 2 lần, ở khoảng 1/3 và 2/3 thời lượng video**, đặt ở **1 trong 4 góc**, không đè nội dung quan trọng, không đè khung talking head. Diễn hoạt: nút Like bấm → Subscribe bấm (đổi trạng thái) → chuông, ~4–5s.

### 3.8 Bảo mật thông tin riêng tư (tự động làm mờ)
Tự động **làm mờ (blur) trong toàn bộ video**, kể cả khi chỉ xuất hiện chớp nhoáng:
- **Mã QR**, **email**, **số điện thoại**, **API key / token / mật khẩu** (chuỗi dài ngẫu nhiên, ô password, `sk-…`, bot token…), địa chỉ IP, thông tin tài khoản/thanh toán, các thông tin riêng tư khác.
- Quét OCR + dò QR trên khung hình nguồn; làm mờ từ trước khi chữ xuất hiện đến sau khi biến mất. Sau khi dựng **quét lại video thành phẩm** để chắc không còn sót.
- Thương hiệu công khai (tên kênh "Editor Huy") không cần làm mờ.

### 3.9 Thanh taskbar Windows
- **Không bao giờ để lộ taskbar Windows** (dải biểu tượng ứng dụng, đồng hồ, wifi/pin ở mép dưới màn hình): **cắt bỏ dải taskbar khỏi khung hình** (hoặc làm mờ nếu bắt buộc phải giữ). Taskbar có hay không tùy từng file quay → kiểm tra từng file, không giả định.

### 3.10 Chuyển tab và khung hình lỗi
- **Không được để lộ đoạn chuyển tab/chuyển cửa sổ** (ví dụ bảng chọn cửa sổ Alt-Tab, nháy chuyển tab): cắt bỏ các đoạn đó.
- **Không được có khung hình đen / trống chen vào lúc chuyển cảnh.** Luôn quét lại video thành phẩm tìm khung đen/trống và loại bỏ (giữ khung nội dung gần nhất thay cho khoảng trống).
- **Kiểm tra lại sau khi cắt**: nếu còn nói lắp, lặp một nội dung, hoặc đoạn thật sự vô nghĩa → loại bỏ nốt (ghi vào báo cáo).

---

## 4. KIỂM TRA TRƯỚC KHI GIAO (bắt buộc, tự xem bằng mắt)
1. Chụp khung hình các cảnh/ảnh ghép → xem từng cảnh (không xuất cả video chỉ để xem một cảnh).
2. Quét tự động: khung đen/trống · còn lộ email/SĐT/key/QR · còn lộ taskbar (đồng hồ/biểu tượng dưới đáy) · Alt-Tab/chuyển tab · overlay đè chữ quan trọng · talking head cắt đầu/thân · con trỏ có hiện (350%) · loudness/đỉnh.
3. Khớp tiếng–hình (không lệch), độ dài video = độ dài âm thanh.
4. Video dài: **xuất theo khúc** rồi ghép. Kiểm tra khung chốt (keyframe) của file nguồn trước khi dựng.
5. Báo cáo cuối: đã làm gì, bỏ bao nhiêu phút, điểm cần xem lại, giới hạn còn lại. **Không báo "xong" khi chưa xem khung hình thật.**

## 5. TUYỆT ĐỐI KHÔNG
- Dùng talking head toàn màn hình · khung tròn · che đầu/thân · đổi vị trí khung liên tục
- Để lộ QR/email/SĐT/API key · để lộ taskbar Windows · để lộ cảnh chuyển tab · để khung đen
- Đảo/sửa lời nói · cắt câu có nội dung thật · ghi đè file gốc
- Sang Giai đoạn 3 khi chưa được duyệt bản cắt
