---
name: video-mau-chat-luong
description: Chỉnh màu và chất lượng hình - tự cân độ sáng, preset màu (tự nhiên, ấm, sáng, điện ảnh), chỉnh da nhẹ không ngả vàng, khử nhiễu, làm nét, chống nhấp nháy, chống rung. Âm thanh giữ nguyên. Dùng khi người dùng nói "chỉnh màu", "làm đẹp video", "tăng sáng", "trắng da", "video tối/nhiễu/rung", "color grading", hoặc là bước màu trong các bộ edit video.
---

# Màu + chất lượng hình

Script `scripts/grade.py` (ffmpeg full: có vidstab, deflicker).

```bash
python -I grade.py in.mp4 out.mp4 --look natural|warm|cinematic|bright|none [--auto-exposure] [--skin 0.3] [--denoise] [--sharpen] [--deflicker] [--stabilize]
```
| Cờ | Tác dụng |
|---|---|
| `--auto-exposure` | đo độ sáng trung bình, kéo về ~118/255 (giới hạn ±0.15) |
| `--look` | natural (đa dụng) · warm (ấm, đồ ăn/đời thường) · bright (sáng, short nhịp nhanh) · cinematic (tương phản, teal-cam) |
| `--skin 0..1` | sáng và hồng da nhẹ; để ≤0.4 tránh bệt, **không ngả vàng** |
| `--denoise` / `--sharpen` | giảm nhiễu hqdn3d / unsharp nhẹ; không bật cả hai mạnh cùng lúc trên video đã nén nhiều |
| `--deflicker` | đèn huỳnh quang/màn hình nhấp nháy |
| `--stabilize` | chống rung hai lượt (chậm hơn, cắt viền ~3%) |

## Quy tắc
- Xem 3 khung trước/sau trước khi giao; so với bản gốc, đừng để mất chi tiết vùng sáng (bầu trời cháy) hay da bị sáp.
- Video nhiều cảnh khác nguồn: chạy cùng một preset cho mọi đoạn để màu khớp nhau (color matching).
- Làm màu TRƯỚC zoom và chữ (chữ không bị đổi màu).
- Chuyển sang HDR/Log hoặc LUT riêng: không có sẵn; nếu có file `.cube` thì thêm `lut3d=file.cube` vào chuỗi.

## Chỉnh từng dải màu (HSL), cân bằng trắng, khớp màu
```bash
python -I grade.py in.mp4 out.mp4 --look none --hsl "green:sat=1.4,hue=-6;red:sat=0.8,light=-0.05"   # dải: red yellow green cyan blue magenta
python -I grade.py in.mp4 out.mp4 --auto-wb                       # cân bằng trắng tự động (giả định thế giới xám: cảnh nhiều một màu dễ sai)
python -I grade.py in.mp4 out.mp4 --match ref.mp4                 # khớp màu trung bình với video/ảnh tham chiếu (color matching)
```
- `--hsl`: `hue` độ, `sat` hệ số (1 = giữ), `light` −1…1. Làm nhẹ từng bước, kiểm ảnh trước/sau; da người nằm ở dải đỏ/vàng nên đừng đẩy mạnh.
- `--auto-wb`/`--match` chỉ kéo trung bình RGB (giới hạn hệ số 0,8–1,25): đủ cho lệch nhẹ, không thay chỉnh màu chuyên nghiệp. Cảnh có người, dùng `--skin`.

## Làm mịn da chọn lọc
`python -I grade.py in.mp4 out.mp4 --look natural --skin-smooth 0.4` — chỉ nhoè vùng màu da (mặt nạ Cb/Cr làm mềm biên), tóc/mắt/nền giữ nét. 0,3–0,5 tự nhiên; >0,6 dễ "sáp". Vùng nền màu giống da (gỗ, cát) cũng bị mịn nhẹ: xem ảnh trước/sau.
