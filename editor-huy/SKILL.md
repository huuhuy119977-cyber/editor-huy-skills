---
name: editor-huy
description: ĐẠO DIỄN DỰNG của kênh Editor Huy - dựng video người nói (short, quảng cáo, kể chuyện) có ý đồ theo nội dung thay vì chạy khuôn - lập BẢN ĐỒ DỰNG từng mốc (đẩy máy rất nhẹ và thưa, đóng băng, cảnh trám, chữ nhấn, hiệu ứng, SFX; không giật zoom, sản phẩm luôn trong khung), chọn 1 trong 5 phong cách dựng và không lặp phong cách video trước, kiểm mật độ bằng script, dựng thẳng (không storyboard trừ khi người dùng yêu cầu), tự xem lại sau khi render. Dùng khi người dùng nói "editor-huy", "edit cho anh video này", "dựng có điểm nhấn", "thêm zoom / đóng băng / cảnh trám", "làm storyboard", "cho anh xem trước", "video đang một màu", "edit linh động hơn", hoặc đưa video thô mà không nêu skill. Ưu tiên skill này trước video-dieu-phoi và các bộ bo-* khi mở dự án Editor Huy.
---

# Editor Huy: dựng theo ý đồ, không chạy khuôn

Skill này **chỉ đạo**, không thay các skill khác. Nó thêm 4 thứ mà các bộ `bo-*` / `video-dieu-phoi` chưa có: (1) bản đồ dựng theo lời nói, (2) chuẩn mật độ có kiểm bằng script, (3) phong cách luân phiên, (4) vòng tự xem lại. Mật độ trong skill này **thay** các con số "≤2 zoom/15s, 1 minh hoạ/8–10s" của `video-dieu-phoi` và `video-zoom-chuyen-canh`.

Thư mục: làm ở `D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\<yyyy-mm-dd-ten>\`, xuất `D:\EDIT VIDEO CLAUDE\VIDEO-XUAT\`. Ghi JSON bằng UTF-8 không BOM.

## Bước 0 — Chọn phong cách (30 giây)
1. Đọc `D:\Editor Huy\NHAT-KY-DUNG.md` (nếu có): phong cách và "chiêu riêng" của 3 video gần nhất.
2. Chọn 1 phong cách trong bảng dưới theo nội dung. **Không dùng lại phong cách của video ngay trước** trừ khi người dùng yêu cầu hoặc cùng một chiến dịch. Người dùng nêu phong cách thì theo họ.
3. Chọn 1–2 **chiêu riêng** cho video này (cột cuối), khác chiêu của video trước.

Phong cách khác nhau ở **nhịp, zoom, chuyển cảnh, cách trám, nhạc**. Lớp chữ thì mọi phong cách dùng chung "Chuẩn hiển thị" bên dưới.

| Phong cách (`--style` của chuẩn) | Hợp với | Zoom | Chuyển cảnh | Nhạc nền | Chiêu riêng (chọn 1–2) |
|---|---|---|---|---|---|
| `nhanh-giat` | mẹo, top list, tin nhanh | 3–6 lần/phút, đẩy chậm ≤1.12 | flash, dip, whip (xfade slideleft) | điện tử, nhịp nhanh | danh sách hiện dần · speed ramp · số đếm `anim.py` |
| `sang-tap-chi` | làm đẹp, lifestyle, thương hiệu | 2–4 lần/phút, rất chậm ≤1.10 | dip, dissolve, fadeblack | piano/lofi | Ken Burns ảnh toàn khung · thẻ câu chốt · light leak, grain |
| `doi-thuong` | vlog, chia sẻ, review thật | 2–5 lần/phút, ≤1.10 | cắt thẳng + flash/dip | nền thấp, ấm | ghép nhiều ngày quay + ghi chú góc · J-cut · thẻ ảnh chụp màn hình |
| `ke-chuyen` | câu chuyện, case study, trước/sau | 2–5 lần/phút, dồn chậm ≤1.12 | dip ở chuyển hồi, match cut | nền phim | **đóng băng + thẻ câu chốt** ở cú twist · before/after wipe |
| `quang-cao-ugc` | quảng cáo sản phẩm | 2–4 lần/phút, ≤1.08, sản phẩm luôn trong khung | flash, dip, dipwhite | vui, nhẹ | ưu đãi ngay đầu + thanh tiêu đề cố định · trám cận sản phẩm thật · thẻ câu chốt trước CTA |

Chuẩn số của từng phong cách: `chuan.json` cạnh file này (người dùng sửa được).

## Zoom và sản phẩm (anh duyệt 18/11/2026) — áp dụng cho MỌI video
Anh chê bản clip 8 v2 / clip 6 (19–27 zoom, nhiều punch): "zoom in zoom out quá nhiều, rối mắt", "zoom vào KOL làm mất hình ảnh sản phẩm", chữ và hiệu ứng "trôi quá nhanh". Từ nay:
1. **Máy gần như đứng yên.** Zoom chỉ là đẩy máy rất chậm (`in` 3–5s), rất nhẹ (≤1.08 với video bán hàng, ≤1.12 phong cách khác), thưa (số lần theo `chuan.json`). Nhịp video đến từ bảng chữ, cảnh trám, hiệu ứng, đóng băng, không đến từ zoom.
2. **Không giật zoom:** không chuyển cảnh `punch`, không "nhấn giả" zoom giật, không hiệu ứng kiểu zoom (`lean-in`, `vertigo`, `slow-push`, `locked-on`, `over-the-shoulder-zoom`). `kiem_mat_do.py` báo CHƯA nếu có punch.
3. **Sản phẩm luôn trong khung** (video bán hàng): tâm zoom giữa/thấp (`cx 0.5, cy 0.5`), không zoom vào mặt khi người nói đang cầm sản phẩm ở nửa dưới khung. Đoạn người nói không cầm sản phẩm → **thẻ ảnh sản phẩm cố định góc dưới phải** (tạo bằng `VIEC-DANG-LAM\2026-11-18-mau-ads\the_san_pham.py`, ghép cùng thanh tiêu đề bằng 1 lớp PNG phủ sau bước hiệu ứng).
4. **Chữ và hiệu ứng đọc kịp:** hiệu ứng (nhất là có chữ/số) giữ **≥3s**; dòng hiện dần (`"at"`) còn **≥2s** trước khi bảng tắt; thẻ câu chốt ≥1,5s. `kiem_mat_do.py` kiểm cả hai.
5. **Quảng cáo đang chạy tốt của anh (18/11)** là clip gốc gần như không edit: ưu đãi ở giây đầu, giữ đủ lời, thanh tiêu đề cố định. Video anh đã tự cắt sẵn thì giữ 90–100% lời.

## Chuẩn hiển thị (người dùng duyệt 16/11/2026, tham khảo kênh Duy Muối) — áp dụng cho MỌI video
Bản tổng hợp và lý do: `D:\Editor Huy\DE-XUAT-CAU-HINH-HIEN-THI.md`. Công cụ: `scripts/hien_thi.py` (thay `overlay.py` + `anim.py caption` cho lớp chữ) và `scripts/am_nhe.py` (thay `foley.py`).

1. **Phụ đề:** in hoa, trắng viền đen, không nền; **1 dòng** 3–6 từ; tâm **cố định ở 72%** chiều cao; từ khoá tô vàng (khai trong `keywords`, 1–2 cụm mỗi câu, không tô cả câu). Sửa lỗi nghe sai trong words.json trước.
2. **Chữ nhấn = bảng tối bo góc ở vùng trên** (đỉnh bảng ở 9% chiều cao), tối đa 2 dòng (trắng + vàng) hoặc danh sách ≤4 dòng **hiện dần** (`"at"`) và giữ. **Tối đa 1 bảng mỗi 6–8 giây**, mỗi bảng giữ ≥2,5 giây.
3. **Không chồng lớp:** cùng lúc chỉ phụ đề + 1 bảng trên. Không đặt chữ ở ngực/giữa khung.
4. **Không icon, không emoji, không sticker.** Chỉ dùng sticker khi người dùng đưa bộ riêng (PNG nền trong suốt) và dặn dùng trong lần đó.
5. **Màu chữ:** trắng + vàng `#FFD400`. Không dùng chữ đỏ (người dùng muốn cảnh báo đỏ thì họ sẽ dặn).
6. **Câu chốt / twist:** thẻ toàn khung nền tối (`"type":"card"`, dòng trên vàng, vạch kẻ, dòng dưới trắng), ≥1,5 giây; hợp nhất với đoạn đóng băng.
7. **Cảnh trám:** toàn khung; ảnh chụp màn hình/tài liệu thì làm thẻ giữa trên nền mờ tối; có nguồn ngoài thì thêm `"type":"note"` ghi nguồn ở góc trên trái. Phụ đề giữ nguyên vị trí.
8. **Âm thanh:** chỉ `whoosh` nhẹ (chuyển cảnh, cảnh trám vào) và `pop` mềm (bảng chữ hiện), bằng file thật; −20 đến −24 dB; **tối đa 1 tiếng mỗi 4 giây**; không hit/ding/knock/riser. Có nhạc nền nhẹ (`video-am-thanh` `nhac`, −24 dB) để SFX không trơ. Người dùng để file `whoosh*.wav` / `pop*.wav` vào `TU-LIEU\SFX\editor-huy\` thì công cụ ưu tiên dùng.

```bash
H="D:\EDIT VIDEO CLAUDE\SKILLS-AI\editor-huy\scripts"
python -I "$H\hien_thi.py" check  --words words.json --panels panels.json          # kiểm trước
python -I "$H\hien_thi.py" render in.mp4 out.mp4 --words words.json --panels panels.json
python -I "$H\am_nhe.py"   place  out.mp4 sfx.json out_sfx.mp4
```
`panels.json`: xem ví dụ ở đầu file `hien_thi.py`. Bảng có thể che đầu người phụ đứng phía sau khi khung đang zoom; mặt người nói chính không được bị che: xem khung hình rồi mới giao.

## Hiệu ứng (skill `effects`) — BẮT BUỘC xem xét ở mỗi lần edit
Người dùng dặn rõ (17/11/2026): mỗi lần được giao edit, phải **xem xét phương án dùng các hiệu ứng của skill `effects`**, không chỉ zoom + trám + chữ. Hai clip dầu gội đầu tiên không có hiệu ứng nào và bị chê một màu.

Cách làm ở bước viết bản đồ dựng:
1. Sau khi gắn nhãn lời nói, dò bảng dưới: mỗi nhãn có hiệu ứng ứng viên. Chọn **1–3 hiệu ứng cho video ≤60 giây** (thêm 1 cho mỗi 30 giây tiếp theo), mỗi hiệu ứng 1,5–5 giây, không đặt hai hiệu ứng sát nhau dưới 6 giây, không dùng lại hiệu ứng của video ngay trước (xem `NHAT-KY-DUNG.md`).
2. Ghi vào bản đồ dựng một mục **"Hiệu ứng đã xét"**: cái nào chọn, đặt ở mốc nào, vì sao; cái nào bỏ và lý do (không hợp nội dung, khung có 2 người, nền rối, chữ cháy sẵn). Quyết định **không dùng hiệu ứng nào** vẫn phải ghi lý do và nói với người dùng trong phần tóm tắt.
3. Chạy khung kiểm `--still` cho từng hiệu ứng **trước** khi dựng cả video và tự xem bằng Read; hiệu ứng nào che mặt người nói, bị đầu người khác che, chữ bị cắt, tách người bẩn, còn chữ mẫu tiếng Anh hay emoji (vd. `comment-box`) thì chỉnh hoặc bỏ.

| Nhãn lời nói | Hiệu ứng ứng viên (`fx`) |
|---|---|
| HOOK / mở đầu | `orbit` (nhiều sản phẩm, dự án), `cover-star` look=editorial (tên series), `reel-frame`, `headline-wall` |
| CON SỐ / kết quả | `liquid-glass-graph`, `split-graph`, `paper-cut` (số ghép chữ cắt dán), `select-resize` |
| TWIST / câu chốt | `spotlight`, `backdrop-word` (1 từ ngắn), `huge-strike`, hoặc đóng băng + thẻ câu chốt (không dùng `vertigo`/`lean-in`/`slow-push`: là zoom) |
| LIỆT KÊ / các bước | `checklist`, `todo`, `apple-toggles`, `lineup` |
| DEMO app, công cụ, tin nhắn | `phone-mockup`, `messages`, `ui-world`, `pull-back`, `editor` |
| THÀNH TÍCH / bằng chứng | `profile-wall`, `place-in-grid`, `headline-wall`, `comment-box` |
| SO SÁNH | `swipe` (trước/sau), `tier-list` |
| CHUYỂN Ý | `rabbit-hole`, chuyển cảnh `zoomin` của `video-zoom-chuyen-canh` |
| Trang trí cá tính (clip vui) | `scribble`, `paper-cut`, `tape-label` |

Gọi skill (đọc `effects\SKILL.md` trước lần đầu):
```bash
E="D:\EDIT VIDEO CLAUDE\SKILLS-AI\effects"
& "$E\.venv\Scripts\python.exe" "$E\custom\fx_vi.py" --plan plan_fx_effects.json <video> check.png --still 4.6,10.4     # khung kiểm
& "$E\.venv\Scripts\python.exe" "$E\custom\fx_vi.py" --plan plan_fx_effects.json <video> out.mp4                       # dựng
```
- Plan: `{"face":"lowest","effects":[{"fx":"checklist","start":7,"end":12,"text":"…"}]}`. **Khung có 2 người trở lên**: bắt buộc đặt `"face"` (`lowest` = người ngồi thấp/phía trước, hoặc `"x,y"` 0–1 gần mặt người nói), nếu không hiệu ứng sẽ bám nhầm người.
- Thứ tự trong chuỗi dựng: sau cắt + đóng băng + trám + zoom, **trước** `hien_thi.py`. Trong khoảng có hiệu ứng mang chữ (checklist, phone-mockup, ui-world, pull-back, headline-wall…) **không đặt bảng chữ** của `hien_thi.py`; phụ đề vẫn chạy. Hiệu ứng thay cả khung (ui-world, pull-back, paper-cut) không đặt chồng lên zoom.
- Màu: ưu tiên trắng + vàng (`color` = `#FFD400` khi hiệu ứng có tuỳ chọn màu). Hiệu ứng có màu riêng cố định (dấu tích xanh của checklist, đỏ của reject-stamp) chỉ dùng khi người dùng đã đồng ý; không thì chọn hiệu ứng khác.
- 5 hiệu ứng viết thêm cho Editor Huy (`effects\custom\fx_huy.py`): `vertigo`, `paper-cut`, `phone-mockup`, `ui-world`, `pull-back`.
- Hiệu ứng tách người đẹp nhất khi 1 người, nền đơn giản, máy đứng yên. Nền rối hoặc 2 người: ưu tiên hiệu ứng **không cần tách người** (checklist, phone-mockup, ui-world, pull-back, liquid-glass-graph).
- Mỗi hiệu ứng giữ ≥3s (anh dặn 18/11: không trôi quá nhanh). Hiệu ứng có mốc bật (`apple-toggles` tính `ticks` theo giây **kể từ lúc hiệu ứng bắt đầu**, còn `todo` tính theo mốc video) phải giữ thêm ≥1,5s sau mốc bật cuối. Hiệu ứng không được che sản phẩm.

## Bước 1 — Hiểu lời nói
Cắt ghép trước nếu cần (`edit-video-toan-dien` giai đoạn A), rồi phân cảnh + phiên âm từng từ (`video-thu-thap-phan-canh`). Đọc **toàn bộ lời** và gắn nhãn từng câu:

| Nhãn | Dấu hiệu | Xử lý hình mặc định |
|---|---|---|
| HOOK | 3 giây đầu | bảng tiêu đề 2 dòng ở vùng trên (ưu đãi/giá nếu là quảng cáo) + đẩy máy rất chậm |
| CON SỐ / TÊN RIÊNG | "38 tuổi", "3 bước", tên sản phẩm | tô vàng trong phụ đề; bảng chữ hoặc hiệu ứng số (`select-resize`, `liquid-glass-graph`) |
| NỖI ĐAU / CẢNH BÁO | vấn đề, sai lầm | bảng chữ + tô vàng từ khoá + cảnh trám minh hoạ (không chữ đỏ, không icon, không zoom mạnh vào mặt) |
| TWIST / CÂU CHỐT | "nhưng", "hoá ra", kết luận | **đóng băng + thẻ câu chốt** |
| LIỆT KÊ | "thứ nhất…", các bước | bảng danh sách hiện dần từng dòng |
| MÔ TẢ VẬT/CẢNH | nhắc đồ vật, nơi chốn, hành động | **cảnh trám** đúng thứ được nhắc |
| SO SÁNH | trước/sau, A với B | split, before/after |
| CHUYỂN Ý | sang phần mới | chuyển cảnh + whoosh, zoom out về 1.0 |
| CTA | kêu gọi | nút/chữ CTA, zoom chậm vào |

## Bước 2 — Viết BẢN ĐỒ DỰNG (kế hoạch nội bộ, không chờ duyệt)
Ghi `DIR\BAN-DO-DUNG.md` (bảng: mốc · lời nói · nhãn · hình sẽ làm · âm thanh) và các file máy đọc:
- `plan_fx.json` (zooms, transitions) cho `video-zoom-chuyen-canh`
- `panels.json` (bảng chữ vùng trên, thẻ câu chốt, ghi chú nguồn, `keywords` tô vàng) cho `hien_thi.py`
- `sfx.json` cho `am_nhe.py`
- `inserts.json` (cảnh trám) cho `video-footage-tu-tim`
- `ban-do-dung.json`: `{"phong_cach":"…","chieu_rieng":["…"],"dong_bang":[{"at":12.4,"dur":0.9,"chu":"…"}],"hieu_ung":[{"t0":20,"t1":23,"ten":"checklist"}]}`

Quy tắc viết:
- **Zoom:** theo mục "Zoom và sản phẩm" ở trên: vài lần đẩy máy rất chậm (`in` 3–5s), ≤1.08–1.12, tâm giữa/thấp để không cắt sản phẩm; chỉ đặt ở đoạn dài cần dồn cảm xúc (nỗi đau kéo dài, câu chốt, CTA), không đặt cho từng câu. Không punch, không zoom giật, không zoom out giật.
- **Đóng băng:** 1–2 lần/phút ở twist/câu chốt, dùng *đóng băng thật* (`video-hieu-ung-nang-cao` `adv.py freeze --at --dur 1.5…2`): hình dừng, tiếng im, video dài thêm. Làm **trước** zoom/chữ, sau đó **cộng `dur` vào mọi mốc phía sau** trong các file kế hoạch. Trong lúc dừng: thẻ câu chốt (`card`), mỗi dòng ≤17 ký tự kẻo xuống dòng xấu.
- **Cảnh trám:** đạt % của phong cách. Tìm theo thứ tự, đừng dừng ở nguồn đầu tiên bị thiếu:
  1. `TU-LIEU\FOOTAGE\` và `TU-LIEU\ANH\` của người dùng;
  2. cảnh khác trong chính video gốc (cận sản phẩm, tay, góc khác): cắt ra và chèn đè hình;
  3. Pexels/Pixabay nếu có khoá (`PEXELS_API_KEY`), video ưu tiên hơn ảnh;
  4. ảnh Wikimedia + Ken Burns (`cam.py ken`) để ảnh tĩnh có chuyển động;
  5. **đồ hoạ tự dựng khi không có hình thật**: `motion-broll` (B-roll đồ hoạ khớp lời), `effects` (checklist, biểu đồ kính, điện thoại, comment box), `video-vfx-nang-cao\anim.py` (số đếm, biểu đồ cột, kinetic).
  Mỗi cảnh trám 2–5 giây, đổi cách trình bày (toàn khung / thẻ viền / PiP / split), xem ảnh bằng mắt trước khi dùng. Không trám đè câu hook và câu chốt cần thấy mặt.
- **Chữ và phụ đề:** theo đúng "Chuẩn hiển thị" ở trên. Không dùng `overlay.py` (chữ khối/pill/icon) và `anim.py caption` cho video người nói nữa: bản clip dầu gội dùng hai công cụ đó đã bị chê rối, icon xấu, chữ đè sát phụ đề.
- **Tâm zoom vào vật** (chai, tay): xem khung hình gốc ở **độ phân giải đầy đủ** tại đúng mốc để lấy toạ độ (ước trên ảnh thu nhỏ dễ lệch); vật sát mép khung thì bỏ zoom, dùng cảnh trám cận vật thay.
- **Chuyển cảnh:** flash / dip / dipwhite / xfade, không `punch`; không lặp cùng kiểu hai lần liền; ≥3 kiểu trong video dài hơn 30s.
- **SFX/nhạc:** theo mục 8 của Chuẩn hiển thị. SFX chỉ gắn với chuyển cảnh, cảnh trám vào và bảng chữ hiện; nhạc theo phong cách, hạ nhạc ở đoạn đóng băng. Người dùng từng chê SFX "nhói tai": thà thiếu còn hơn thừa.

**Kiểm bằng script trước khi dựng** (lặp đến khi đạt hết, hoặc ghi rõ lý do mục nào cố ý không đạt):
```bash
python -I "D:\EDIT VIDEO CLAUDE\SKILLS-AI\editor-huy\scripts\kiem_mat_do.py" --dur <giây> --style <phong-cách> --plan plan_fx.json --panels panels.json --inserts inserts.json --map ban-do-dung.json
python -I "D:\EDIT VIDEO CLAUDE\SKILLS-AI\editor-huy\scripts\hien_thi.py" check --words words.json --panels panels.json
python -I "D:\EDIT VIDEO CLAUDE\SKILLS-AI\editor-huy\scripts\am_nhe.py" check sfx.json
```
Kiểm đạt thì **dựng thẳng cả video** (Bước 3), không gửi kế hoạch hay storyboard cho người dùng duyệt. Người dùng bỏ bước storyboard ngày 24/11/2026 vì thấy không có nhiều tác dụng; họ duyệt bằng video thành phẩm.

### Storyboard có hình (CHỈ khi người dùng yêu cầu trong lần edit đó)
Mỗi cảnh trong storyboard phải có khung hình thật kèm chú thích; công cụ từ chối xuất nếu thiếu hình của bất kỳ cảnh nào.
```bash
python -I "D:\EDIT VIDEO CLAUDE\SKILLS-AI\editor-huy\scripts\storyboard.py" make <video> shots.json "D:\Editor Huy\storyboard\<ten-video>.jpg" --words words.json --panels panels.json
```
- `<video>`: bản gần thành phẩm nhất đang có. Tốt nhất là dựng nhanh hình nền trước (cắt → đóng băng → trám → zoom, chưa có chữ) rồi để `storyboard.py` vẽ phụ đề và bảng chữ lên từng khung: hình trong storyboard = hình sẽ ra. Mới chỉ có bản đã cắt thì vẫn làm được, nhưng ghi rõ trong `hinh` rằng zoom/trám chưa thể hiện trên ảnh, và với cảnh trám thì lấy khung từ chính file trám (làm một storyboard riêng cho các cảnh trám).
- `shots.json`: một cảnh cho **mỗi thay đổi đáng kể** (hook, mỗi bảng chữ, mỗi lần đóng băng, mỗi cảnh trám, câu chốt, CTA). Thường 6–8 cảnh cho 15 giây, 12–16 cảnh cho 60 giây; quá 16 thì chia nhiều ảnh. Mỗi cảnh ghi `t`, `title` (mốc · nhãn), `loi`, `hinh`, `bang`, `phu_de`, `am`, và `tram` (file nguồn + đoạn) nếu là cảnh trám.
- Người dùng muốn xem thử chuyển động và âm thanh: dựng **đoạn mẫu 10–15 giây** (không dựng cả video) rồi làm storyboard từ đoạn đó, không cần `--words/--panels`.
- Xem lại ảnh storyboard bằng Read trước khi gửi: đủ hình, chữ không che mặt người nói chính, chú thích khớp hình. Gửi ảnh cho người dùng (SendUserFile) kèm 3–5 dòng tóm tắt: phong cách, chiêu riêng, số zoom / đóng băng / trám %, nguồn cảnh trám, kết quả kiểm, điểm em thấy chưa ổn.

Khi người dùng đã yêu cầu storyboard thì chờ họ duyệt rồi mới dựng cả video.

## Bước 3 — Dựng theo đúng thứ tự
1. Cắt ghép → 2. hiệu ứng thời gian (đóng băng thật, speed ramp) → cập nhật mốc → 3. cảnh trám → 4. zoom + chuyển cảnh → 5. hiệu ứng `effects` (nếu có) → 6. phụ đề + bảng chữ (`hien_thi.py`, một lượt) → 7. SFX nhẹ (`am_nhe.py`) + nhạc + chuẩn âm → 8. màu, xuất, QC (`video-xuat-ban-qc`).
Dùng script của từng skill tương ứng (đọc SKILL.md của skill đó trước khi gọi). Chỉ gắn logo/thẻ kết khi người dùng dặn.

## Bước 4 — Tự xem lại (bắt buộc)
- Trích khung ở **mọi** mốc zoom đỉnh, đóng băng, cảnh trám, hiệu ứng + 1 khung mỗi 5 giây; ghép contact sheet (cách làm: `review-loop`); Read và xem.
- Đối chiếu bản đồ dựng: mốc nào không thấy trên hình thì sửa. Kiểm mặt không bị cắt ở đỉnh zoom, chữ không đè mặt/phụ đề, cảnh trám đúng chủ đề.
- Video bán hàng: **mọi khung trong contact sheet phải thấy sản phẩm** (trên tay, trên bàn, cảnh trám, hoặc thẻ sản phẩm góc dưới). Khung nào mất sản phẩm thì sửa.
- Chữ và hiệu ứng: trích thêm 1 khung ở giữa và 1 khung cuối mỗi hiệu ứng/bảng có dòng hiện dần, xem đã hiện đủ và còn đọc được (vd. công tắc đã bật hết, dòng cuối đã hiện).
- Tự hỏi: "tắt tiếng xem có thấy nhịp không? có 2 đoạn liền nhau nào trông giống hệt nhau không?" Có thì sửa một vòng.
- Soát giữ chân bằng `video-marketing-playbook` `retention.py` nếu là quảng cáo.

## Bước 4b — Trang chỉnh sửa Editor Huy (BẮT BUỘC kèm mỗi video giao, anh yêu cầu 24/11/2026)
Anh muốn tự sửa trực tiếp sau khi em giao, không phải nhắn lại từng chi tiết (học từ reel Mike Like Design: cửa sổ Editor ngay trong app Claude).

**Trang có:**
- danh sách thành phần;
- khung xem vẽ phụ đề, bảng chữ trực tiếp lên video nền, có ô bật vùng an toàn TikTok/Reels;
- timeline 7 lớp: cảnh trám, hiệu ứng, zoom, bảng chữ, phụ đề, SFX; kéo thả bảng chữ và SFX;
- bảng sửa chữ, màu, vị trí, cỡ, thời gian, từ khoá vàng, âm lượng nhạc;
- hoàn tác, Lưu, Kiểm chuẩn, "Lưu & dựng lại video".

Sửa không tốn lượt nhắn. Cảnh trám, hiệu ứng, zoom chỉ xem; muốn đổi thì anh nhắn em.

**Đóng gói thành THƯ MỤC VIDEO (anh yêu cầu 24/11/2026, giống "Mike Editor 1.1" trong reel):** mỗi video giao là một thư mục `VIDEO-XUAT\<ten> (Editor Huy)\`. Thư mục gồm:
- bản xuất, video nền chưa chữ, video gốc;
- từng cảnh trám, lớp phủ PNG;
- giọng nói, nhạc;
- mọi file kế hoạch;
- `editor.json`, `dung_lai.py` (dựng lại độc lập, chuyển chỗ vẫn chạy);
- `CLAUDE.md` (mở thư mục trong Claude Code là em tự mở trang chỉnh sửa);
- `.claude\launch.json` (tên `editor`, cổng 8766), `MO-EDITOR.cmd` (bấm đúp), `DOC-TRUOC.md`.

Lệnh đóng gói, chạy sau bước 1 bên dưới:
```
python -I "D:\EDIT VIDEO CLAUDE\SKILLS-AI\editor-huy\editor\dong_goi.py" <editor.json dự án> --ten <ten-video> --goc <video gốc> --lop <các PNG lớp phủ>
```
Mẫu đã làm: `VIDEO-XUAT\dau-goi-mud_clip7 (Editor Huy)\`.

**Bản 1.1 (24/11/2026, theo giao diện Mike Editor):**
- Mở bằng `MO-EDITOR.cmd` thành **cửa sổ ứng dụng riêng** (Edge `--app`). Sau khi giao, em chạy luôn `Start-Process <thư mục>\MO-EDITOR.cmd` để cửa sổ hiện ra cho anh.
- Tab Tại đây / Tất cả / Đã chỉnh, ô tìm chữ.
- Kéo chữ để di chuyển (cả ngang, `"x"`), **kéo góc để phóng to** (`"scale"`), Alt+mũi tên dịch 1px.
- Tự lưu, hoàn tác/làm lại, menu **Lịch sử** khôi phục bản lưu.
- Ô **Ghi chú cho Claude** từng mục. Khi anh nói "xem ghi chú trong editor" thì đọc:
  - `ke-hoach\ghi-chu.json`;
  - trường `ghi_chu` trong `bang-chu.json` và `sfx.json`. Video nền trung gian thường nằm ở scratchpad ổ C (có thể bị dọn), nên phải đóng gói ngay khi giao.

**Cách làm sau mỗi lần dựng:**
1. Trong thư mục kế hoạch của video, ghi `editor.json` (khuôn ở đầu `editor\server.py`; ví dụ `VIEC-DANG-LAM\2026-11-12-dau-goi-bun-khoang\clip57\clip7\editor.json`). Nội dung:
   - `video_nen` = bản **trước** `hien_thi.py` (đã trám, zoom, hiệu ứng, lớp PNG; chưa chữ);
   - `video_cuoi` = file đã giao;
   - đường dẫn `words` / `panels` / `sfx` / `inserts` / `plan_fx` / `effects`;
   - `nhac` = `am_nhac.json` (`{"file","db","tat"}`);
   - `lenh_dung_lai` = lệnh chạy lại bước chữ → SFX → nhạc → xuất.
2. Script dựng của video phải đọc `am_nhac.json` ở bước nhạc (mẫu: hàm `finish()` trong `clip57\dung.py`).
3. Mở trang: `preview_start` tên `editor-huy` (`D:\Editor Huy\.claude\launch.json`, cổng 8765). Trang tự liệt kê mọi dự án có `editor.json` trong `VIEC-DANG-LAM`.
4. Mở dự án vừa dựng, xem nhanh 1–2 khung so với bản đã dựng (ô "Xem bản đã dựng") để chắc khớp. Báo anh đường dẫn trang trong phần bàn giao.

`hien_thi.py` nhận thêm các chỉnh của trang, nên bản dựng lại khớp khung xem:
- `panels.json` → `"style": {"sub_y","sub_size","panel_top","panel_size"}`;
- mỗi bảng: `"y"` (0–1), `"scale"`.

Mỗi lần lưu, file cũ được chép vào `_lich-su\` cạnh dự án để khôi phục.

## Bước 5 — Giao và ghi nhật ký
Bàn giao: đường dẫn file, phong cách, chiêu riêng, bảng số (zoom / đóng băng / trám %), nguồn và giấy phép hình, điều **chưa kiểm** (chưa nghe bằng tai). Thêm một dòng vào `D:\Editor Huy\NHAT-KY-DUNG.md`:
`| ngày | tên video | phong cách | chiêu riêng | zoom/đóng băng/trám% | nhận xét của anh |`
Người dùng góp ý về gu (thích/không thích) thì ghi vào cột nhận xét và áp dụng cho video sau; góp ý lặp lại 2 lần thì đề nghị sửa `chuan.json`.

## Khi thiếu nguyên liệu
Không có footage và không có khoá stock: vẫn phải đạt % trám bằng nguồn 2, 4, 5 ở trên. Báo người dùng một dòng về thứ nên bổ sung (quay cận sản phẩm, khoá Pexels), không dùng đó làm lý do bỏ trám.
