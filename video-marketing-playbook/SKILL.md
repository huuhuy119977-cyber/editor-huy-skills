---
name: video-marketing-playbook
description: Bộ quy tắc và công cụ dựng video marketing - công thức hook 1-3 giây, pacing và nhịp, giữ chân người xem (retention editing), edit cảm xúc, problem-solution, demo sản phẩm, UGC, social proof thật, CTA, tạo biến thể A/B, rút gọn video dài, và điều chỉnh theo số liệu quảng cáo (performance-based). Có script soát vùng chết của video thành phẩm và đọc file số liệu quảng cáo. Dùng khi người dùng nói "viết hook", "video bị tụt người xem", "giữ chân", "tối ưu video quảng cáo theo số liệu", "nhịp dựng", "dựng cảm xúc", "UGC", "social proof".
---

# Marketing playbook

Phần kiến thức dùng chung cho `bo-short-doc`, `bo-quang-cao`, `bo-cat-short`. Công cụ: `scripts/retention.py`.

```bash
R="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-marketing-playbook/scripts/retention.py"
python -I $R "<video.mp4>" [--win 3] [--json out.json]   # vùng chết, hook 3 giây, khoảng lặng
python -I $R perf metrics.csv                             # số liệu quảng cáo → nhận định (cột: name,impressions,views_3s,thruplays,clicks,spend,conversions)
```

## Hook (1–3 giây đầu)
Công thức có sẵn, chọn theo nội dung, **chỉ nêu điều đúng sự thật**:
- **Kết quả trước:** "Từ 0 lên [kết quả thật] chỉ bằng…" (chỉ khi người dùng có số thật).
- **Vấn đề đánh trúng:** "Bạn vẫn đang [sai lầm phổ biến] mỗi ngày?"
- **Tò mò có điểm rơi:** "Đây là lý do [điều ngược trực giác]" — phải giải đáp trong video.
- **Lệnh/hành động:** "Đừng [làm X] trước khi xem cái này."
- **Con số cụ thể** có nguồn; **câu hỏi** hai lựa chọn; **cảnh động ngay frame đầu** (không logo mở đầu, không chào hỏi dài).
Hook phải xuất hiện đồng thời ở 3 lớp: lời nói, chữ to ở trên, và chuyển động (zoom/cắt) trong 1.5s đầu.

## Pacing & retention
- Cứ **3–5 giây có một thay đổi** (cắt, zoom, chữ nhấn, B-roll, icon); đoạn nói liền >8s cần ít nhất một điểm nhấn.
- Đoạn mở: nhanh nhất; đoạn giữa: giãn nhịp có lý do (ví dụ/demo); đoạn cuối: tăng nhịp trước CTA.
- Cắt khoảng lặng >0.6s, bỏ "ừm/à" lặp; giữ nhịp thở ở câu quan trọng (không cắt sát mất ý).
- Nhắc "lời hứa" ở đầu và trả đúng ở cuối (tránh clickbait làm tụt retention và bị nền tảng hạ).
- Vòng lặp: câu cuối nối tự nhiên về câu đầu (xem lại) với video ngắn.
- Chạy `retention.py` sau khi dựng: vùng hình gần như không đổi ≥6s, hook yếu, quá nhiều khoảng lặng → sửa rồi chạy lại.

## Cảm xúc
Nhịp cắt nhanh = hưng phấn/khẩn cấp; cắt chậm + im lặng ngắn = suy tư/nhấn mạnh; zoom chậm vào mặt = thân mật; nhạc nền theo cảm xúc (không át giọng, ducking −20 dB). Màu ấm cho gần gũi, lạnh cho chuyên nghiệp (`video-mau-chat-luong`).

## Mẫu cấu trúc
Problem–Solution · Demo sản phẩm · UGC · Social proof · Chuyên gia (chi tiết ở `bo-quang-cao`). **Social proof chỉ dùng đánh giá/số liệu/khách hàng thật do người dùng cung cấp**, kèm nguồn; không tự tạo review, không dựng "khách hàng" giả bằng AI rồi trình bày như thật.

## Biến thể A/B và rút gọn
- Mỗi cặp A/B chỉ đổi MỘT yếu tố (hook, hoặc CTA, hoặc phong cách, hoặc thumbnail đầu); đặt tên rõ (`A-hook-ketqua`, `B-hook-vande`). `bo-quang-cao build` làm tự động từ brief.
- Rút gọn video dài: `bo-quang-cao cutdown` (theo từ khoá lợi ích) hoặc `bo-cat-short` (nhiều short từ video dài). Luôn giữ hook + chốt.

## Tối ưu theo số liệu (performance-based)
1. Người dùng cung cấp file số liệu thật (xuất từ trình quản lý quảng cáo). `retention.py perf` tính hook rate (3s/hiển thị), hold rate (xem hết/3s), CTR, CPA, và gắn cờ theo ngưỡng thô.
2. Mẫu <1.000 lượt hiển thị: **không kết luận**. Không suy ra kết quả khi thiếu dữ liệu; không bịa benchmark.
3. Hook rate thấp → sửa hook; hold rate thấp → sửa nhịp/đoạn giữa/độ dài; CTR thấp → sửa CTA/ưu đãi/thumbnail; CPA cao dù CTR ổn → vấn đề trang đích/giá (ngoài phạm vi dựng video).
4. Mỗi vòng thử một yếu tố; chạy cùng đối tượng, ngân sách, thời gian. Tính đủ ý nghĩa thống kê trước khi chọn bản thắng; em không tự chạy hay chỉnh quảng cáo trên nền tảng.

## Giới hạn
`retention.py` đo chuyển động hình và khoảng lặng, **không đo nội dung có hấp dẫn không**; retention thật chỉ đọc được từ số liệu nền tảng.

## Beat sheet và kiểm định A/B (beatsheet.py)
```bash
B="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-marketing-playbook/scripts/beatsheet.py"
python -I $B plan --len 30 --type problem|demo|ugc|story|proof [--out beats.md]   # khung thời gian + cảm xúc + nhịp từng khúc (UGC, kể chuyện, demo, bằng chứng, vấn đề-giải pháp)
python -I $B abtest metrics.csv --metric ctr|hook|hold                             # z-test hai tỉ lệ từng cặp biến thể: p-value, khoảng tin cậy 95%
```
Dùng beat sheet làm khung viết `brief`/`items`; cảm xúc chỉ là gợi ý dẫn dắt dựng. `abtest` cần số liệu thật; mẫu <1.000 báo chưa kết luận; không kết luận khi chạy khác đối tượng/ngân sách; thử nhiều cặp làm tăng dương tính giả.
