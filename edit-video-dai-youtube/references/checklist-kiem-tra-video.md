# CHECKLIST KIỂM TRA VIDEO THÀNH PHẨM (bắt buộc sau MỖI lần render)

**Quy tắc: luôn XEM LẠI TOÀN BỘ video và đối chiếu từng mục dưới đây (cùng mọi cập nhật mới nhất của người dùng) trước khi báo hoàn thành.**
Cách làm: `python scripts/qa_video.py <video.mp4> <thư-mục-ảnh>` → xem LẦN LƯỢT mọi bảng `timeline_*.jpg` (1 khung/5s), `events_subs_*.jpg`, `events_other_*.jpg`;
chạy `check_overlap.py`, `check_events.py`, `verify_subs.py`; so khung hình đoạn bảo vệ với bản gốc; ghi các mục lỗi + sửa + render lại. Không báo "xong" khi chưa xem hết.

## A. Giữ nguyên tuyệt đối đoạn có sẵn (B-roll / demo / video & ảnh minh họa / clip người dùng tự đặt, kể cả 0:23)
- [ ] `protected.json` đủ mọi đoạn có sẵn; so từng khung với bản xuất Camtasia: chênh trung bình ≤~2/255, không khung nào >5; số khung và `start_time` bằng bản gốc.
- [ ] Không phụ đề / zoom / sketch / CTA / Like-Sub / chuyển cảnh / làm mờ / che taskbar trong các đoạn đó.

## B. Phụ đề
- [ ] Chỉ câu quan trọng (viết tay, `subs_tv.py`); không sub câu cụt/vô nghĩa/nghe không rõ; không sub lặp thứ đã có trên thẻ minh họa; có sub lời "tìm Editor Huy Topview AI trên YouTube".
- [ ] Hiện ĐỦ cụm từ khóa; tên/thuật ngữ đúng (Editor Huy, Seedance 2.5, Claude Opus 5, Topview AI…) và đối chiếu khung hình (`verify_subs.py` + xem ảnh).
- [ ] MỘT font (Montserrat Bold), từ quan trọng màu vàng, cỡ 50px, ≤~1180px, 2 dòng cân bằng; dấu câu dính từ trước.
- [ ] Sub ở dưới: gradient đen phủ 1/3 màn hình dưới (đậm ~0,87 ở đáy, đã +30%), nằm DƯỚI talking head; sub ở trên (đang thao tác nửa dưới): dải bo mềm.
- [ ] Mặt/cam không đè chữ (`check_overlap.py` = 0 lỗi, xem ảnh).
## C. Animation toàn màn hình
- [ ] Đè lên cả talking head, căn GIỮA màn hình; vàng–đen; không thẻ số liệu cho thứ đã hiện trên màn hình (giá, credit) — thay bằng zoom; số liệu lấy từ lời nói/màn hình.
## D. Zoom
- [ ] Vừa phải (≤1,4×), tâm cố định, con trỏ luôn trong khung; zoom khi click nút (Export, 3D Builder…) và khi gõ chữ/ô nhập; không lạm dụng (≤~15%); không zoom đoạn có sẵn; cam nguyên vẹn khi zoom.
## E. Sketch (khoanh vùng)
- [ ] Đủ cho mọi tính năng được gọi tên khi người dùng chỉ vào màn hình (Click to Edit, Draft 480p, Upscale, Clip Edit, Depth Extraction…).
- [ ] Chỉ xuất hiện SAU khi mục đã hiển thị đầy đủ & ổn định; đúng vị trí (kể cả lúc zoom); không đè thẻ animation/phụ đề/CTA/Like-Sub (`check_events.py` = 0).
## F. CTA, Like/Subscribe, chuyển cảnh
- [ ] CTA căn giữa phía dưới màn hình. Like/Sub dùng video của người dùng (key xanh), âm lượng giảm; ≥2 lần (1/3, 2/3) + lời kêu gọi cuối; không đè nội dung/cam.
- [ ] Chuyển cảnh đơn giản, thưa, đúng điểm đổi cảnh.
## G. Cam / riêng tư / taskbar / kỹ thuật
- [ ] Cam (talking head) không bị cắt viền ở bất kỳ lớp phủ nào (trừ thẻ toàn màn hình cố ý đè lên).
- [ ] Không lộ taskbar Windows (dò biểu tượng Start), email/SĐT/key/QR; không khung đen.
- [ ] 27711 khung (bằng bản gốc), `start_time` bằng bản gốc, âm thanh gốc (+ tiếng Like/Sub nhỏ), AAC 256k.
