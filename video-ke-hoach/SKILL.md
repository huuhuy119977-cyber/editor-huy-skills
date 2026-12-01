---
name: video-ke-hoach
description: Lập kế hoạch dựng video trước khi edit - phân tích kịch bản/lời thoại thành các cảnh, xuất shot list (CSV + Markdown), storyboard HTML có ảnh xem trước, danh sách mốc timecode và file EDL, đánh giá chất lượng footage (độ nét, sáng, độ phân giải, giấy phép), xác định footage còn thiếu, và phân tích video tham khảo (nhịp cắt, độ dài shot, bảng màu, âm lượng) để rút ra phong cách. Dùng khi người dùng nói "lên kế hoạch dựng", "shot list", "storyboard", "phân tích kịch bản", "đánh dấu timecode", "kiểm tra footage", "xem video mẫu này làm kiểu gì", "kế hoạch B-roll".
---

# Kế hoạch dựng (shot list · storyboard · footage · tham khảo)

Script `scripts/plan.py` (Python 3.12 + OpenCV + ffmpeg). Cần `scenes.json` từ `video-thu-thap-phan-canh` cho lệnh `breakdown`.

```bash
P="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-ke-hoach/scripts/plan.py"
python -I $P breakdown "<DIR>/scenes.json" --out "<DIR>/kehoach"   # shotlist.md/.csv, storyboard.html, markers.csv, timeline.edl
python -I $P footage   "<thư mục footage>" [--out report.json]      # chấm điểm từng file
python -I $P reference "<video mẫu.mp4>" [--out ref.json]           # hồ sơ phong cách video mẫu
```

## Quy trình đề xuất
1. **Phân cảnh** video/lời thoại (`video-thu-thap-phan-canh`), rồi `breakdown`. Mỗi cảnh được gán vai trò (HOOK / NỘI DUNG / CHỐT-CTA), gợi ý kiểu shot, nhu cầu B-roll, chữ nhấn, cảnh báo (nói quá nhanh/chậm, cảnh >9s thiếu điểm nhấn).
2. **Đọc và sửa shot list bằng phán đoán:** gợi ý tự động là bản nháp (từ khoá lấy theo tần suất, đôi khi vô nghĩa). Viết lại chữ nhấn, quyết định B-roll thật cần ở đâu, trước khi dựng. Với kịch bản dạng chữ (chưa có video): dùng cùng cấu trúc, tự lập bảng từng cảnh: ý chính · thông điệp · hình cần có · chữ/icon · thời lượng.
3. **Storyboard:** mở `storyboard.html` (ảnh giữa mỗi cảnh + lời + gợi ý) để duyệt với người dùng. Muốn tranh phác từng cảnh trước khi quay thì dùng mô tả lời + `video-ai-sinh-noi-dung` (tạo ảnh phác qua dịch vụ đã kết nối, có hỏi chi phí).
4. **Footage:** `footage` chấm điểm (nét <60 = mờ, sáng <55 tối / >200 cháy, <720p thấp) và **báo file chưa rõ giấy phép** (thiếu `.json` nguồn). Đối chiếu cột B-roll trong shot list để xác định **footage còn thiếu**, rồi dùng `video-footage-tu-tim` để bổ sung.
5. **Video tham khảo:** `reference` cho nhịp (cắt/phút, độ dài shot trung bình → gợi ý `--style` nhanh/đời thường/sang), bảng màu chủ đạo, âm lượng, khung. Phần font, kiểu chữ, hiệu ứng: trích 6–8 khung (`ffmpeg -vf fps=...`) rồi **xem bằng mắt**, ghi lại vào brief. Chỉ học phong cách; không sao chép nguyên văn nội dung/hình/nhạc của người khác.
6. **EDL/markers:** `timeline.edl` (CMX3600) và `markers.csv` để mở trong Premiere/DaVinci/CapCut Pro nếu người dùng muốn chỉnh tiếp bằng phần mềm; mốc theo timecode non-drop ở fps của video.

## Kiểm tra bản quyền (cơ bản)
- File có sidecar `.json` do `video-footage-tu-tim` tạo thì có nguồn + giấy phép; file khác = "chưa rõ". Báo người dùng danh sách, không tự kết luận hợp lệ.
- Nhạc, logo, ảnh người nổi tiếng, clip từ nền tảng khác: chỉ dùng khi người dùng xác nhận có quyền.

## Giới hạn
Đánh giá footage là heuristic (độ nét/độ sáng/mặt): không thay mắt người (bố cục, cảm xúc, đúng nội dung). `breakdown` không hiểu ngữ nghĩa sâu; vai trò hook/cta chỉ theo vị trí cảnh.

## Bổ sung kế hoạch (plan2.py)
```bash
P2="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-ke-hoach/scripts/plan2.py"
python -I $P2 script kichban.txt --out DIR [--wps 2.7]      # kịch bản CHỮ (mỗi đoạn/dòng = 1 ý) -> shot list, thời lượng ước tính, từ khoá, hình cần
python -I $P2 gaps DIR/shotlist.csv library.json            # cảnh nào cần hình mà chưa có footage khớp
python -I $P2 broll scenes.json [--max-cover 0.4] --out broll.json   # kế hoạch B-roll (không phủ >40% thời lượng; giữ mặt ở hook) -> điền query_en -> footage.py fetch
python -I $P2 rights <thư_mục_footage> [--out bao_cao.md]   # báo cáo bản quyền: có nguồn/giấy phép, chưa rõ, nhạc cần xác nhận
```
Từ khoá/nhu cầu hình là heuristic theo tần suất và từ gợi ý (không hiểu ngữ nghĩa sâu): luôn đọc lại và sửa. Báo cáo bản quyền không thay tư vấn pháp lý; người dùng chịu trách nhiệm xác nhận quyền.
