---
name: video-minh-hoa-bo-cuc
description: Minh hoạ tự động và tự sắp xếp bố cục - chèn chữ nhấn (pill/khối/serif), icon emoji, ảnh thẻ hoặc ảnh toàn khung đúng thời điểm lời nói; engine tự chọn vị trí theo khung 9:16 hay 16:9, tránh khuôn mặt (OpenCV), tránh chồng nhau, chừa vùng phụ đề, có hiệu ứng hiện mờ + trượt. Nối với skill tìm footage để AI tự tìm ảnh, và chỉ sang tao-video-motion-graphics cho motion graphics phức tạp. Dùng khi người dùng nói "chèn chữ/icon/ảnh minh hoạ", "tự sắp xếp bố cục", "minh hoạ cho video", "đặt chữ nhấn cho khỏi đè mặt".
---

# Minh hoạ + bố cục tự động

Script `scripts/overlay.py` (Python 3.12 + Pillow + OpenCV + ffmpeg). Ghép lên video, **không đổi độ dài, giữ nguyên tiếng**.

```bash
O="$HOME/.claude/skills/video-minh-hoa-bo-cuc/scripts/overlay.py"
python -I $O layout "<video>" items.json     # xem vị trí đã xếp, không render
python -I $O render "<video>" items.json "<out.mp4>" [--faces faces.json]
```

## items.json
```json
{"items":[
 {"type":"text","text":"12 SKILL MIỄN PHÍ","t0":15.5,"t1":19,"style":"bold","color":"#FFD400"},
 {"type":"icon","name":"gift","t0":15.5,"t1":19},
 {"type":"image","file":"a.jpg","t0":6,"t1":10,"slot":"upper"}]}
```
- `type`: `text` (style `bold` chữ khối vàng bóng đổ · `pill` chữ trên nền đen bo tròn · `serif` chữ nghiêng sang), `icon` (`name` trong bảng bên dưới hoặc `emoji` tự do), `image` (thẻ viền trắng; `slot:"full"` = phủ toàn khung).
- `type:"lower"` (lower third): `"text":"Tên|Chức danh"`, `color` vạch nhấn; xuất hiện ở `lower`/`chest`. `type:"arrow"`: `dir` down|up|left|right (hướng mũi tên chỉ), `color`; đặt `slot` gần vật cần chỉ (callout = arrow + text cạnh nhau).
- `slot`: `auto` (mặc định, engine tự chọn) | `top upper chest lower left right center tr tl full`.
- Tên icon sẵn: rocket fire star check cross warning idea money chart down heart like free ai video gift clock target search lock mic phone pc gear question wow up share bell book magic time.
- `t0,t1` giây trên video đầu vào.

## Tự bố cục làm gì
Dò mặt lớn nhất ở giữa mỗi mục → loại các slot đè mặt → loại slot chồng mục khác cùng lúc → chọn slot ưu tiên (chữ: top → upper → lower; icon: góc trên → hai bên; ảnh: upper → center). Đáy 20% (9:16) chừa cho phụ đề. Không tìm được chỗ sạch thì in cảnh báo `⚠` và đặt tạm; khi đó rút bớt mục hoặc dời thời điểm.

## Quy trình
1. Có `scenes.json` (skill `video-thu-thap-phan-canh`). Mỗi cảnh chọn tối đa 1 chữ nhấn (≤ 5 từ, in hoa cụm khoá) + 0–1 icon/ảnh. Cứ ~8–10s một minh hoạ, đừng phủ đầy.
2. Ảnh minh hoạ do AI tự tìm: dùng `video-footage-tu-tim` (`search`/`fetch`) rồi gắn đường dẫn vào `file`. Duyệt ảnh bằng mắt trước khi dùng.
3. `layout` xem vị trí → sửa cảnh báo → `render`.
4. Xem ≥3 khung: chữ dễ đọc, không đè mặt/phụ đề, không tràn mép, dấu tiếng Việt đúng.

## Phạm vi
- Chữ/icon/ảnh tĩnh có hiệu ứng hiện mờ + trượt nhẹ. **Motion graphics phức tạp** (đồ hoạ chuyển động, sơ đồ, đếm số, biểu đồ) → skill `tao-video-motion-graphics` (cần voice-over) hoặc `tao-video-giai-thich-noi-bat` (HTML + GSAP, dọc 9:16) tạo clip riêng rồi chèn bằng `video-footage-tu-tim insert`.
- Phụ đề karaoke cả video → skill `edit-video-sub-va-hieu-ung` / `edit-video-cao-cap` (không làm ở đây). Không chồng hai hệ chữ lên cùng một đoạn.
- Font: Inter (kèm trong `edit-video-cao-cap/fonts`, hỗ trợ tiếng Việt); emoji: Segoe UI Emoji (Windows).

## Kiểm typography trước khi render (lint.py)
```bash
python -I "D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-minh-hoa-bo-cuc/scripts/lint.py" video.mp4 items.json
```
Đo độ tương phản chữ/nền video tại đúng chỗ đặt (tỉ lệ WCAG), cỡ chữ, độ dài, thời gian hiện đủ đọc, độ rộng. Cảnh báo → dùng `style: pill`, đổi màu/vị trí, rút chữ ≤5 từ, kéo dài thời gian. Không thay mắt người: vẫn xem ảnh thật.

## Font chữ của người dùng (thư viện FONT)
Thư viện `D:\EDIT VIDEO CLAUDE\TU-LIEU\FONT` (Montserrat, SVN-Gilroy, Roboto, DesignerVN-Poppins, UTM Impact, Anton; **đều đủ dấu tiếng Việt**, đã kiểm). `style` trong items.json nay gồm: `bold` (Montserrat Black), `pill` (Montserrat ExtraBold), `impact` (UTM Impact), `anton`, `gilroy`, `gilroy-bold`, `poppins`, `roboto`, `regular`, `serif`; hoặc truyền **đường dẫn .ttf/.otf** làm style. Quản lý: `font.py scan|list|preview <style>`. Font mới: chép vào `TU-LIEU\FONT\<họ>\` rồi `font.py scan`; **font thiếu dấu tiếng Việt** (cột `vi` false) thì không dùng cho chữ Việt.
