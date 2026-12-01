---
name: kich-ban-video
description: Viết kịch bản lời thoại cho video người nói 9:16 (quảng cáo tuyển sỉ, đại lý, CTV, nhà phân phối; sau này thêm bán lẻ) theo hồ sơ thương hiệu và kho công thức kịch bản của Agent Edit Video Editor Huy. Dùng khi anh nói "viết kịch bản", "lên kịch bản", "kịch bản tuyển đại lý", "kịch bản cho HTOP", "viết lời cho video", hoặc đưa chủ đề/ý tưởng và muốn có lời thoại để quay. Chỉ viết kịch bản; không lập storyboard, không dựng video.
---

# Skill viết kịch bản video (Agent Edit Video)

Người dùng nói tiếng Việt, xưng "anh"; em xưng "em". Skill này thuộc trang 04 trong `D:\Editor Huy\planning.md`.

## Đầu vào cần có
1. **Thương hiệu** → đọc hồ sơ `D:\Editor Huy\references\brand\<ma>\` (`company-context.md`, `uu-dai-va-cau-chu.md`, `video-guidelines.md`). Chỉ đọc hồ sơ của thương hiệu đang làm; không lấy thông tin thương hiệu khác.
2. **Hướng video:** sỉ (đại lý, CTV, NPP) hay bán lẻ. Hồ sơ có quy định riêng (vd. HTOP: bán lẻ chỉ khi anh nói rõ). Anh không nói thì **hỏi**, không tự chọn.
3. **Chủ đề / nhóm sản phẩm / thông điệp chính.**
4. **Thời lượng** (mặc định video sỉ 45–60s) và **người nói** (đại diện công ty, chủ shop tự quay, giọng đọc).
5. **Ưu đãi còn hiệu lực:** luôn hỏi lại anh trước khi đưa ưu đãi vào lời, rồi ghi ngày xác nhận vào `uu-dai-va-cau-chu.md`.

Thiếu mục nào quan trọng thì hỏi anh trước khi viết (gom thành một lần hỏi, tối đa 4 câu).

## Các bước
1. Đọc hồ sơ thương hiệu và `D:\Editor Huy\references\script-formulas\` (hiện có `kb-si-tuyen-dai-ly.md`).
2. **Chọn công thức** theo mục đích và thời lượng; nói ngắn lý do chọn (1–2 câu). Hướng bán lẻ chưa có công thức → báo anh, đề xuất nghiên cứu bổ sung (skill nghiên cứu, trang 03) trước khi viết.
3. **Viết kịch bản** theo mẫu đầu ra bên dưới:
   - mỗi câu ≤20 chữ, nói được trong một hơi;
   - hook là câu hỏi ≤5s nói thẳng nhu cầu người xem;
   - mỗi quyền lợi một câu, để dựng thành checklist;
   - một CTA duy nhất ở cuối.
4. **Đếm chữ, ước thời lượng:**
   ```powershell
   python -I "D:\EDIT VIDEO CLAUDE\SKILLS-AI\kich-ban-video\scripts\dem_chu.py" "<duong-dan>\brief\script.md"
   ```
   Lệnh này đếm chữ từng đoạn ở tốc độ 3,5 chữ/giây. Lệch quá ±15% so với thời lượng anh muốn thì sửa lại.
5. **Tự soát trước khi gửi:**
   - đúng hồ sơ thương hiệu: tên viết đúng (vd. ZANG0), ưu đãi đúng cách viết ("chiết khấu **đến** 40%");
   - không vi phạm danh sách "Không được" của hồ sơ và của công thức;
   - không bịa số liệu (số đại lý, số đơn, thu nhập);
   - thực phẩm không gán công dụng chữa bệnh;
   - không chép nguyên câu của quảng cáo mẫu.
6. **Gửi anh duyệt.** Chưa duyệt thì file mang trạng thái "BẢN NHÁP". Anh sửa thì tạo bản mới (`script-v2.md`), không ghi đè.
7. Duyệt xong: đổi trạng thái thành "ĐÃ DUYỆT", ghi ngày. Dừng ở đây; **không tự lập storyboard hay dựng video** khi chưa có source và yêu cầu của anh.

## Nơi lưu
- Dự án video mới: `D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\<yyyy-mm-dd-ten>\brief\script.md`.
- Câu chữ hay được anh duyệt nhiều lần → đề xuất thêm vào `uu-dai-va-cau-chu.md` của thương hiệu (chờ anh duyệt).

## Mẫu đầu ra (`brief\script.md`)
```markdown
# Kịch bản: <tên video>
> Trạng thái: BẢN NHÁP | Thương hiệu: <ma> | Hướng: sỉ/lẻ | Công thức: KB-SI-0x v0.x | Thời lượng mục tiêu: <n>s | Người nói: <ai>
> Ưu đãi đã xác nhận với anh ngày: <dd/mm/yyyy>

## Lý do chọn công thức
<1–2 câu>

## Lời thoại
| # | Đoạn | Lời thoại | Gợi ý hình / chữ trên màn hình |
|---|---|---|---|
| 1 | Hook | ... | ... |

## Cảnh cần quay hoặc tư liệu cần có
- ...

## Tự soát
- [x] Đúng hồ sơ thương hiệu · [x] Không bịa số liệu · [x] Không câu cấm · [x] Thời lượng ước tính: <n>s
```
Cột "Gợi ý hình / chữ" chỉ là ghi chú cho người quay; bản đồ dựng chi tiết do skill `editor-huy` làm sau khi có source.

## Khi thiếu dữ liệu
- Không có hồ sơ thương hiệu → hỏi anh có muốn lập hồ sơ trước (trang 02) không; nếu anh muốn viết luôn thì ghi rõ các thông tin chưa xác nhận bằng **[?]**.
- Không có công thức phù hợp → nói rõ, đề xuất nghiên cứu thêm; không tự chế công thức rồi coi như đã duyệt.
- Anh đã có video quay sẵn hoặc transcript → không viết mới, dùng nội dung có sẵn (chuyển sang `editor-huy`).
