---
name: review-loop
description: Visual self-review loop for motion graphics — render a draft, build contact sheets at every timeline beat, look at them, critique against a checklist, fix, repeat. Use after any change to a video's visuals or timing, and before calling a video done.
---


## 0. Trên máy này (Windows · tiếng Việt · ổ D) — đọc trước
- Các lệnh `npm run sheet/still/draft/wave` chạy trong `D:\EDIT VIDEO CLAUDE\TOOLS\skill-repos\claude-motion` (dự án Remotion đã `npm ci`). Video không làm bằng Remotion thì áp dụng **cách làm** (contact sheet theo mốc, đối chiếu checklist, sửa, lặp) bằng `ffmpeg` (`-vf fps=…,tile=…`) và Read ảnh.
- Remotion: miễn phí cho cá nhân/công ty ≤ 3 người; tổ chức lớn hơn cần giấy phép công ty (remotion.dev/license) trước khi dùng thương mại.
- Thư mục: làm việc ở `D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\<dự-án>`, video xuất ở `D:\EDIT VIDEO CLAUDE\VIDEO-XUAT\<dự-án>`; không ghi vào thư mục skill.
- Chữ tiếng Việt: chỉ dùng phông có đủ dấu (thư viện `D:\EDIT VIDEO CLAUDE\TU-LIEU\FONT`, kiểm bằng `video-minh-hoa-bo-cuc\scripts\font.py scan`); xem khung kiểm để chắc dấu không vỡ.
- Thương hiệu: lấy từ `video-bo-nhan-dien` (EDITOR HUY) trừ khi người dùng nói khác.
- **Không chạy `npx skills add ...`** (cài skill vào ổ C, phá cách quản lý một nơi `SKILLS-AI`); công cụ cần thì đã có sẵn bên dưới.
- Dịch vụ trả phí (ElevenLabs, fal, OpenAI…) chỉ dùng khi người dùng đồng ý chi phí; mặc định dùng công cụ miễn phí trên máy (Edge TTS, nhạc/SFX tự tạo).
- Máy Windows: Python `D:\EDIT VIDEO CLAUDE\TOOLS\Python312\python.exe` (trong PATH), Node 24, ffmpeg 9 trong PATH; trình duyệt Playwright dùng chung ở `CACHE\ms-playwright` (biến `PLAYWRIGHT_BROWSERS_PATH` đã đặt). Lệnh `bash`/`sh` không có: làm các bước tương đương bằng PowerShell.
- Nguồn và giấy phép: `NGUON.txt`, `LICENSE` trong thư mục skill.

# Review loop

You can't watch the video, but you can look at frames. Never report a video as done without looking at contact sheets of the current render.

## Loop

1. `npm run draft` — half-resolution render to `out/draft.mp4` (fast).
2. `npm run sheet` — one frame per timeline beat, 0.3 s after it so motion has settled, tiled 4×2 into `out/sheets/beats-N.png`. Each tile is labelled with its timestamp.
3. Open every sheet image and go through the checklist below.
4. Zoom in on anything suspicious:
   - `npm run sheet -- --from 3 --to 5 --every 0.2` to scrub a transition,
   - `npm run sheet -- 3.7 3.75 3.8` for exact moments,
   - `npm run still -- out/still.png --frame=222` for one full-resolution frame.
5. Fix, then go back to step 1. Stop when a full pass finds nothing.
6. Final: `npm run build`, then `npm run sheet -- --video out/effort.mp4` and `npm run wave`.

## Checklist

Composition
- One focal point per frame. If two things compete, one of them waits.
- Nothing collides or overlaps unintentionally, especially during transitions where an exiting and an entering element share space.
- Safe area: nothing important within ~60 px of an edge.
- Frame 0 is a real image, not black (it's the X thumbnail).

Type
- Nothing clipped by a mask, container or the frame when it shouldn't be.
- Key message readable when the sheet tile is shrunk to phone width.
- Text isn't moving while it's meant to be read.

Timing
- Each readable state holds long enough (see `motion-design` §4). If a tile mid-hold shows text still animating, the hold is too short.
- Scenes overlap instead of cutting to empty frames.
- Exits are faster than entrances.

Consistency
- Only palette colors from `C`; the accent marks the point of the frame.
- Same element looks the same in every scene it appears in.

Sound (after `npm run wave`)
- Transients sit on beat lines in `out/wave.png`.
- −14 LUFS ±1, true peak ≤ −1 dBFS.

## Report

When you finish, say what you checked, what you fixed, and which sheet shows it. Don't claim a fix you haven't re-rendered and looked at.
