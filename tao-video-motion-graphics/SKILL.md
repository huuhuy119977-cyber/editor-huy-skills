---
name: tao-video-motion-graphics
description: Tạo VIDEO ANIMATION (motion graphics, không có người) từ một file VOICE OVER, theo phong cách kênh Editor Huy — không logo. MẶC ĐỊNH kiểu GIẤY NHĂN - nền tờ giấy trắng nhăn nhẹ, chữ đen đậm IN HOA hiện từng từ, cụm nhấn quét vệt bút dạ VÀNG, đạo cụ là ẢNH VẬT THẬT đã tách nền (tự tìm trên Wikimedia Commons, tách nền rembg) có bóng đổ, đổi hình đúng lời. Kiểu MÀU PHẲNG (mẫu "Tôi không lười, tôi chỉ tiêu xài quá sớm cuộc đời mình", khi người dùng yêu cầu) - nền màu đặc đổi liên tục (than, xanh rêu, đỏ cam, vàng mù tạt, kem, bạc hà) có vòng tròn mờ trôi; chữ đậm hiện TỪNG TỪ đúng lúc nói, cụm nhấn đổi màu + gạch chân kéo; đổi màn 2–3s bằng panel nghiêng/rèm/vòng tròn/tách đôi; minh họa bằng emoji và widget: đồng hồ vòng đếm, điện thoại lướt feed + ngón tay, thẻ "thời gian sử dụng" đếm số + thanh, danh sách ✓/✗ bật theo lời, pin cạn, VS chia đôi, màn chương 01/02, trích dẫn, polaroid, vòng lặp, dòng thời gian, biểu đồ tăng, thông báo, chat, ≠ gạch ngang, nút CHẠM bung icon, bản đồ xe chạy, lưới vỡ, confetti, sổ tay tự viết, cây mọc/héo + rễ, màn hình 240p/4K + dấu SPOILER, biển hoàng hôn; thanh tiến độ + nhãn phần góc phải; SFX tự tổng hợp, −14 LUFS; dọc 9:16 (ngang 16:9 được). Dùng khi người dùng nói "làm video animation", "video đồ họa từ voice", "motion graphics", "video kiểu Editor Huy", "video kiểu Tôi không lười", "animation chữ + emoji", "video nền giấy nhăn", "đạo cụ thật", hoặc gọi /tao-video-motion-graphics. Người que nét chì → tao-video-nguoi-que.
---

# Skill: VIDEO ANIMATION từ voice over (giấy nhăn + đạo cụ thật / đồ họa phẳng)

## QUY TẮC CHUNG — TỰ QUYẾT ĐỊNH, KHÔNG HỎI LẠI (chủ kênh chốt)
- **KIỂU MẶC ĐỊNH CỐ ĐỊNH = GIẤY NHĂN** (nền `"bg": "paper"` + chữ đen in hoa, nhấn vệt dạ vàng + đạo cụ ảnh thật tách nền). Không tự đổi sang kiểu khác theo ý mình, không hỏi "kiểu nào". **Chỉ dùng kiểu khác (màu phẳng/emoji…) khi người dùng YÊU CẦU rõ trong tin nhắn** (vd "nền màu", "kiểu Tôi không lười", "dùng emoji"). Không có yêu cầu → luôn giấy nhăn.
- **Độ phân giải: mặc định xuất 1080p** (9:16 = 1080×1920, 16:9 = 1920×1080), không phóng to video nhỏ hơn. Chỉ xuất 2K (`--res 2k`) hoặc 4K (`--res 4k`) khi người dùng YÊU CẦU rõ. Bản gốc 4K vẫn được hạ về 1080p khi xuất.
- **Tiêu đề hook: tự nghĩ và tự chốt**, không đưa phương án để người dùng chọn, không hỏi "tiêu đề này được chưa". Chỉ dùng tiêu đề người dùng đưa nếu họ tự nêu.
- **Nội dung sub / chữ hiển thị: nghe không rõ thì tự suy từ bối cảnh** (chủ đề video, các câu trước–sau, tên riêng/thuật ngữ cùng ngành) rồi sửa chính tả; không hỏi lại về từ nghe không rõ, tên riêng, màu nhấn, kiểu chèn.
- **Mọi lựa chọn khác (màu nhấn, kiểu chữ, hiệu ứng, bố cục, đoạn cắt, bảng đề xuất…) Claude tự quyết** và làm tới khi ra video hoàn chỉnh. Chỉ dừng hỏi khi người dùng yêu cầu rõ "cho tôi duyệt/hỏi trước", hoặc thiếu file đầu vào, hoặc có hành động không thể hoàn tác. Cuối cùng báo ngắn gọn những gì đã tự quyết.
- Các bước "duyệt / xác nhận / hỏi" ghi ở dưới là bước **Claude tự kiểm tra bằng ảnh/âm thanh**, KHÔNG phải chờ người dùng trả lời (trừ khi người dùng yêu cầu duyệt).

Người dùng đưa **voice over** (mp3/wav/m4a, hoặc video lấy tiếng) → skill ra **video animation hoàn chỉnh**. Không có người, không logo, không chữ "bản test".

Engine: `scripts/anim.py` (CLI) + `runtime/engine.js` (hình vẽ bằng HTML/CSS, Chrome headless chụp từng khung → ffmpeg NVENC). Font Inter trong `fonts/`, emoji dùng font màu của máy (Segoe UI Emoji).
Gọi bằng **đường dẫn tuyệt đối**: `python "$HOME/.claude/skills/tao-video-motion-graphics/scripts/anim.py" …`
Cần: Python 3.10+, `pip install playwright faster-whisper numpy rembg pillow opencv-python`, Chrome hoặc Edge đã cài, ffmpeg trên PATH.
(transcribe giải mã âm bằng ffmpeg → không vướng lỗi `metadata_errors` của thư viện `av` ≥ 15.)

Đọc trước khi viết plan:
- [references/phan-tich-video-mau.md](references/phan-tich-video-mau.md) — phong cách mẫu, bảng màu, ý nào → thành phần nào.
- [references/plan-schema.md](references/plan-schema.md) — mọi khóa của `plan.json` và 29 thành phần.
- [examples/plan-mau.json](examples/plan-mau.json) — plan 45 màn kiểu MÀU PHẲNG chạy thật trên voice mẫu (có đủ mọi thành phần).
- [examples/plan-giay-mau.json](examples/plan-giay-mau.json) — plan 10 màn kiểu GIẤY NHĂN + đạo cụ thật (voice "1 triệu đô", 27s) — mẫu chuẩn mặc định (kèm `voice-giay.mp3`, `words-giay.json`, `props/` 9 đạo cụ đã tách nền + CREDITS.txt — chạy `check`/`snap` được ngay).

## Ảnh mẫu — xem để biết video sẽ ra sao
- [examples/preview/giay-nhan.png](examples/preview/giay-nhan.png) — kiểu GIẤY NHĂN (mặc định): 10 màn của `plan-giay-mau.json`.
- [examples/preview/giay-chuyen-dong.png](examples/preview/giay-chuyen-dong.png) — kiểu giấy theo thời gian (2 khung/giây): chữ hiện từng từ, vệt dạ vàng quét, sách đổi sang robot đúng lời "AI", chuyển màn.
- [examples/preview/mau-phang.png](examples/preview/mau-phang.png) — kiểu MÀU PHẲNG: 45 màn của `plan-mau.json`.

## Chọn kiểu
| Kiểu | Khi nào | Cách bật |
|---|---|---|
| **GIẤY NHĂN** (mặc định, cố định) | luôn dùng; chỉ bỏ khi người dùng yêu cầu rõ kiểu khác | mọi màn `"bg": "paper"`; hình = `image` PNG đạo cụ thật trong `WORK/props/` |
| MÀU PHẲNG (chỉ khi người dùng yêu cầu) | người dùng nói "nền màu", "kiểu Tôi không lười", "emoji" | `bg` xoay vòng dark/red/yellow/cream/green/mint; hình = emoji + widget |

### Kiểu GIẤY NHĂN — luật riêng
- **Nền**: `"bg": "paper"` → ảnh `runtime/paper.jpg` (giấy trắng xám nhăn nhẹ, sinh bằng `scripts/make_paper.py [rộng] [cao] [seed] [độ nhăn]` — đổi seed để có tờ khác, độ nhăn 1.0 mặc định). Mỗi màn tờ giấy tự lật/lệch khác nhau và trôi rất chậm. Cùng nền nên **ghi `trans` cho từng màn** (`slide` `wipe` `tilt` `zoom` xoay vòng) — không để mặc định (sẽ chỉ fade).
- **Chữ**: theme paper tự IN HOA, Inter Black, màu mực #151515. Cụm `*…*` → **vệt bút dạ vàng** quét sau chữ (không đổi màu chữ). Chữ 1 mình dùng cỡ 92–110 (`w: 1000` nếu dài); kèm ảnh dùng cỡ m (72).
- **Đạo cụ = ảnh vật thật**, KHÔNG dùng emoji/icon: tiền, laptop, router, sách, robot, micro, đồng hồ cát, sổ tay, điện thoại… Mỗi màn có ý cụ thể → 1 đạo cụ to (w 450–650, hoặc h 450–560 cho vật cao) phía trên chữ. Đổi vật đúng lời bằng `swap: [{src, say}]` (đặt cả `w` và `h` để 2 ảnh cùng khung). Liệt kê vật → `row` các `image` có `cap` (nhãn in hoa dưới vật) + `say` riêng. Con số/mốc → `pill` `bg: dark` (mốc cuối `yellow`), nghiêng nhẹ `rot` ±2–3.
- Thẻ widget (list, chart, timeline…) vẫn dùng được trên giấy nhưng ưu tiên ảnh thật; tối đa ~1/3 số màn là thẻ.
- Ảnh chứa thông tin riêng (email, tên, SĐT trên màn hình điện thoại…) → vẽ đè bằng PIL trước khi dùng (mẫu: điện thoại có trang hồ sơ + nút FOLLOW vàng).

## Luật chung
| # | Luật |
|---|---|
| 1 | **Đổi màn dày: 2–4s/màn** (mẫu ~2.5s). 1 màn = 1 ý / 1 vế câu. Không để màn đứng > 8s (`check` báo). |
| 2 | **Chữ trên màn là bản RÚT GỌN của lời** (≤ 3 dòng, ≤ ~12 từ), viết đúng chính tả dù whisper nghe sai. Từng từ hiện đúng lúc nói (engine tự dò trong lời). |
| 3 | **Nhấn 1 cụm/màn** bằng `*…*` (giấy: vệt dạ vàng · màu phẳng: đổi màu + gạch chân) — từ đắt, số liệu, vế đối lập. Mọi số liệu đều nhấn / minh họa. |
| 4 | **Cứ 1–2 màn chữ thì 1 màn có hình** (giấy: ảnh đạo cụ thật; màu phẳng: emoji to (đĩa tròn), widget (đồng hồ, pin, điện thoại, thẻ số…). Hình minh họa ẨN DỤ của ý, không chép chữ. Liệt kê → `list` bật từng dòng theo lời. So sánh → `vs`. Lặp lại/nghiện → `cycle`. Tiến bộ dần → `chart`/`timeline`.) |
| 5 | (Màu phẳng) **Màu nền đổi gần như mỗi màn**, xoay vòng dark/red/yellow/cream/green/mint; giữ cùng nền khi chữ chỉ đổi tiếp ý (tự fade). Màn chương luôn `red` hoặc `dark` + sọc. |
| 6 | **Chia phần**: video > 90s → 3–6 màn `chapter` ("01 · …") ở chỗ đổi ý lớn; nhãn phần tự hiện góc phải; thêm `"chapters": [{"say": …, "label": "Kết"}]` cho đoạn kết. |
| 7 | **Không logo** (`brand` để trống) trừ khi người dùng đưa tên kênh của họ. |
| 8 | **Âm**: voice + SFX nhẹ (whoosh chuyển màn, pop, tick danh sách) `sfx_volume` 0.5; video > 3 phút dùng 0.35. Nhạc nền chỉ khi người dùng đưa file. Tự chuẩn −14 LUFS, đuôi 0.5s. |
| 9 | Tự lập **bảng đề xuất màn** (mốc · lời · chữ trên màn · hình) và render luôn, không chờ duyệt (chỉ chờ nếu người dùng yêu cầu). |

## Quy trình
1. **Thư mục làm việc** `<tên voice>__anim/` cạnh file voice.
2. **Nghe voice**: `transcribe VOICE -o WORK/words.json` → `words.json` + `words.txt` (large-v3, GPU). Đọc `words.txt` để hiểu nội dung. KHÔNG cần sửa chính tả words.json — chỉ cần chép `say` giống cách whisper viết (engine dò mờ, bỏ dấu, sai 1 ký tự vẫn khớp).
3. **Đạo cụ thật** (kiểu giấy): liệt kê vật cho từng ý → `props.py search WORK/props_raw "từ khóa 1" "từ khóa 2" …` (từ khóa tiếng Anh, đơn giản: "laptop computer open", "pile of books", "hourglass sand", "condenser microphone studio") → **mở `props_raw/_sheet.jpg` xem thật**, chọn ảnh chụp thật, vật rõ, một mình → `props.py fetch WORK/props tên=nhãn …` (tách nền + dọn vụn + cắt sát + ghi `CREDITS.txt`) → **mở `props/_cut.jpg` kiểm tra** viền sạch; mảnh vụn còn sót → chạy lại có/không `--no-clean`, hoặc chọn ảnh khác. Commons trả 429 thì chờ vài giây rồi chạy tiếp (script đã tự nghỉ).
4. **Lên màn**: chia lời thành màn 2–4s; mỗi màn chọn `bg`, chữ rút gọn, hình. Mở màn bằng `say` = 3–5 từ đầu của vế câu đó, chép từ `words.txt`. Video dài → viết script Python nhỏ sinh `plan.json` cũng được. Màn mở đầu (hook) có thể đặt theo công thức trong [references/100-tieu-de-thu-hut.txt](references/100-tieu-de-thu-hut.txt).
5. `check WORK/plan.json` → sửa hết cảnh báo (lời không thấy, màn quá ngắn/dài, tràn khung, chữ > 3 dòng).
6. `snap WORK/plan.json --sheet --cols 8` → **mở `qa/sheet.png` xem thật** (checklist: [references/checklist-qa.md](references/checklist-qa.md)). Soi thêm màn động bằng `snap --at 12.3,12.8`.
7. `render WORK/plan.json -o WORK/<tên>_anim.mp4` (nháp: `--preview`, một đoạn: `--from 30 --to 60`).
8. Tách tờ khung vài đoạn để kiểm chuyển động, rồi giao file + tóm tắt số màn/phần. Kiểu giấy: **nhắc người dùng ghi nguồn ảnh theo `props/CREDITS.txt`** (CC BY / CC BY-SA bắt buộc).

```
S="$HOME/.claude/skills/tao-video-motion-graphics/scripts/anim.py"
P="$HOME/.claude/skills/tao-video-motion-graphics/scripts/props.py"
python "$S" transcribe "voice.mp3" -o "WORK/words.json"
python "$P" search "WORK/props_raw" "laptop computer open" "pile of books"   # tờ duyệt props_raw/_sheet.jpg
python "$P" fetch  "WORK/props" laptop=laptop_0 books=pile_4                 # PNG tách nền + CREDITS.txt
python "$S" check  "WORK/plan.json"
python "$S" snap   "WORK/plan.json" --sheet --cols 8            # mọi màn, ảnh ở qa/
python "$S" snap   "WORK/plan.json" --scenes 10-20 --pos 0.5
python "$S" render "WORK/plan.json" -o "WORK/video_anim.mp4"
```
Tốc độ đo được: 60s video 1080×1920 → 22s (4 luồng Chrome + NVENC, ~90 khung/s). `--cpu` ép libx264, `--workers N` đổi số luồng.

## Plan tối thiểu — kiểu GIẤY NHĂN (mặc định)
```json
{
  "audio": "voice.mp3", "words": "words.json", "intro_label": "", "chapter_pill": false,
  "scenes": [
    { "bg": "paper", "say": "Bạn có tin", "items": [
      { "type": "image", "src": "props/money.png", "w": 560, "rot": -4 },
      { "type": "text", "text": "Người bình thường
kiếm *1 triệu đô?*", "say": "một người bình thường có thể kiếm được một triệu đô" } ] },
    { "bg": "paper", "trans": "zoom", "say": "Tôi bắt đầu học", "items": [
      { "type": "image", "src": "props/books.png", "w": 620, "h": 480, "swap": [{ "src": "props/robot.png", "say": "tận dụng AI" }] },
      { "type": "text", "text": "Học kỹ năng mới
tận dụng *AI*", "say": "Tôi bắt đầu học kỹ năng mới tận dụng AI" } ] }
  ]
}
```
Video < 90s: `intro_label: ""` + `chapter_pill: false` (không có nhãn phần).

## Plan tối thiểu — kiểu MÀU PHẲNG
```json
{
  "audio": "voice.mp3", "words": "words.json",
  "scenes": [
    { "bg": "dark", "text": "Tôi *không lười.*", "size": "xl" },
    { "bg": "red", "say": "tôi chỉ tiêu xài", "text": "Tôi chỉ *tiêu xài quá sớm*\ncuộc đời của mình." },
    { "bg": "yellow", "say": "Có một giai đoạn", "items": [
      { "type": "timer", "from": "00:00", "to": "07:12" },
      { "type": "text", "text": "Không làm nổi việc gì\nquá *30 phút*", "say": "không thể làm được một việc gì quá 30 phút" } ] }
  ]
}
```

## Lưu ý kỹ thuật
- Màn bắt đầu ở từ đầu của `say` (lùi 0.12s) và kéo tới màn sau → không khoảng trống. Màn 1 luôn từ 0s.
- `text` tự dò `say` = chính chữ của nó; khi chữ rút gọn khác xa lời, **ghi `say` là cụm lời thật** để từng từ hiện đúng nhịp.
- Mục con (dòng list, tin chat, mốc timeline, dấu stamp, swap emoji…) đều nhận `say`/`at` riêng.
- Kích thước tính theo khung 1080 (dọc) — khung ngang 1920×1080 dùng cùng số, `valign`/`gap` chỉnh bố cục.
- Emoji hiển thị theo font máy (Windows 10: Segoe UI Emoji viền đen). Muốn giống mẫu hơn (emoji Noto bóng mịn) → (chỉ khi người dùng yêu cầu) tải Noto Color Emoji vào `fonts/` rồi thêm `@font-face` trong `runtime/style.css`.
- Ảnh `image` đuôi `.png` tự coi là đạo cụ đã tách nền (`cut`): không bo góc, bóng đổ theo dáng vật, vào màn kiểu `pop`. Engine chờ mọi ảnh (cả ảnh `swap` và nền giấy) tải xong trước khi chụp khung đầu.
- Thêm thành phần mới: viết hàm `C.ten = (it, ctx) => ({ el, upd(t) })` trong `engine.js` (mọi chuyển động là hàm của `t`), ghi vào `plan-schema.md`.

- Kích thước xuất mặc định 1080p (dọc 1080×1920, ngang 1920×1080). Không tự nâng 2K/4K trừ khi người dùng yêu cầu.
