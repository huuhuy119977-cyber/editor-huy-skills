---
name: video-zoom-chuyen-canh
description: Zoom in/zoom out có easing theo ý nói và chuyển cảnh cho video - zoom vào điểm nhấn (bám vị trí mặt/vật), giật zoom (punch), chớp trắng, dip đen tại mốc cắt mà KHÔNG đổi độ dài video, hoặc chuyển cảnh xfade thật (slide, wipe, circle, pixelize...). Có chế độ tự gợi ý từ scenes.json. Dùng khi người dùng nói "zoom in/out", "zoom vào chỗ này", "thêm chuyển cảnh", "chớp trắng", "làm video có nhịp", "hiệu ứng chuyển cảnh".
---

# Zoom in/out + chuyển cảnh

Script `scripts/fx.py` (Python 3.12 + ffmpeg). Hai chế độ, chọn đúng theo việc cần làm:

| Chế độ | Lệnh | Độ dài video | Dùng khi |
|---|---|---|---|
| **apply** (mặc định) | `fx.py apply in.mp4 plan.json out.mp4` | **giữ nguyên** | zoom + flash/dip/punch tại mốc cắt; làm trước hoặc sau phủ chữ đều được |
| **xfade** | `fx.py xfade in.mp4 plan.json out.mp4` | ngắn lại ~0.35s mỗi mối nối | muốn chuyển cảnh kiểu slide/wipe/circle thật; **phủ chữ phải làm SAU** vì mốc thời gian dịch |

```bash
FX="$HOME/.claude/skills/video-zoom-chuyen-canh/scripts/fx.py"
python -I $FX auto scenes.json plan.json --density 1 --max 1.25   # gợi ý ban đầu từ phân cảnh
python -I $FX apply "<video>" plan.json "<out.mp4>"
```

## plan.json
```json
{"zooms":[{"t0":6,"t1":13,"to":1.25,"cx":0.5,"cy":0.4,"in":0.5,"out":0.5}],
 "transitions":[{"at":15.02,"type":"flash|dip|dipwhite|punch","dur":0.18}],
 "cuts":[{"at":15.02,"type":"slideleft|wipeleft|circleopen|fadeblack|zoomin|dissolve|pixelize","dur":0.35}]}
```
- `zooms`: zoom vào `to` lần (1.15–1.30 là đẹp), tâm `cx,cy` (0–1; mặt người thường cy≈0.35–0.45), vào/ra mượt `in`/`out` giây. Zoom ra = chỉ cần hết khoảng t0–t1 (tự về 1.0), hoặc đặt zoom lớn rồi kết thúc bằng `punch`.
- `transitions` (apply): `flash` chớp trắng, `dip` tối rồi sáng lại, `punch` giật zoom 12% xả dần. Đặt tại mốc đổi ý/đổi cảnh.
- `cuts` (xfade): cần các mốc `at` là chỗ video thật sự cắt/đổi cảnh.

## Quy tắc dùng cho đẹp
- Nhịp: tối đa ~2 zoom + 2–3 chuyển cảnh mỗi 15 giây; không lạm dụng. Cùng một kiểu chuyển cảnh không lặp liên tiếp.
- Zoom theo ý nhấn: gắn với câu quan trọng (từ `scenes.json`/`words.json`), vào ở đầu câu, ra ở cuối câu.
- Tâm zoom phải giữ mặt trong khung; không để cắt mất đỉnh đầu. Kiểm tra khung hình ở đỉnh zoom.
- Zoom làm mờ nhẹ (phóng to điểm ảnh): với video ≤720p đừng quá 1.25.
- Xuất xong xem ≥3 khung (đầu zoom, đỉnh zoom, mốc chuyển) rồi mới giao. Đối chiếu tiếng/hình không lệch (apply không đổi độ dài; xfade thì đã báo độ ngắn lại).
- Skill `edit-video-sub-va-hieu-ung` cũng có zoom/chuyển cảnh riêng gắn với chữ; chọn một nơi làm, đừng chồng cả hai lên cùng đoạn.

## Chuyển động máy theo đường đi (cam.py: pan / tilt / zoom)
```bash
C="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-zoom-chuyen-canh/scripts/cam.py"
python -I $C path in out --keys keys.json   # [{"t":0,"cx":0.5,"cy":0.5,"zoom":1.0},{"t":3,"cx":0.35,"cy":0.4,"zoom":1.35,"ease":"inout"},...]
python -I $C ken  anh.jpg out.mp4 --zoom 1.0:1.3 --from 0.5,0.4 --to 0.5,0.55 --dur 4   # Ken Burns (ảnh → video)
python -I $C pan  in out --dir left|right|up|down [--amount 0.2] [--zoom 1.15]            # lia máy ngang/dọc đều
```
Mượt bằng easing; không đổi độ dài video; nguồn 720p zoom >1.3 sẽ mờ. Dùng cho giả lập chuyển động máy trên video đứng yên và ảnh tĩnh.
