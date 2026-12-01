---
name: edit-video-cao-cap
description: Phủ CHỮ NHẤN KIỂU EDITORIAL (tạp chí sang trọng) lên video nói chuyện 9:16/16:9 theo MẪU CHUẨN 2 của kênh — gọn, dễ đọc. KHÔNG sub cả video (chỉ khi được yêu cầu). Mỗi ý quan trọng nhấn CẢ CỤM có ngữ cảnh - dòng ngữ cảnh vàng đậm + CHỮ KHÓA to VÀNG SÁNG (VD "sau bao nhiêu năm / NỖ LỰC", "các bạn có biết / TẠI SAO?"), giữ tới sát cụm sau cho người xem kịp đọc; chữ to sau đầu chỉ cho ~3 ý mạnh nhất / 15s, câu chốt và câu kết là cụm serif 2 dòng ở ngực (trắng + vàng nghiêng), câu phủ định là vạch gạch đỏ ở ngực. Tự dựng khung - căn nhân vật vào giữa khi đã đứng yên + zoom vào ý quan trọng (~2 lần / 15s, không lạm dụng); KHI NGƯỜI DÙNG YÊU CẦU LÀM ĐẸP VIDEO ("làm đẹp", "chỉnh màu", "tăng sáng", "mịn da", "trắng da") thì thêm bước làm đẹp hình - mịn da, trắng da vừa phải (không vàng), nâng sáng, màu trung tính sang trọng. Chữ chìm sau đầu, tự né mọi khuôn mặt (OpenCV), soát lại sau render; flash trắng ở bước ngoặt; SFX rất nhẹ, không nhạc, chuẩn −14 LUFS. KHÔNG cắt ghép. Dùng khi người dùng nói "sub kiểu editorial", "sub sang trọng kiểu tạp chí", "sub như video bất động sản / video mẫu Your home", "chữ serif + chữ mảnh", "sub kiểu luxury", "sub giống Short Hook Demo", hoặc gọi /edit-video-cao-cap. Muốn kiểu chữ khối Montserrat vàng/xanh → dùng skill edit-video-sub-va-hieu-ung (Phủ chữ & Hiệu ứng Video chia sẻ).
---

# Skill: Chữ nhấn kiểu EDITORIAL (tạp chí)

## QUY TẮC CHUNG — TỰ QUYẾT ĐỊNH, KHÔNG HỎI LẠI (chủ kênh chốt)
- **Độ phân giải: mặc định xuất 1080p** (9:16 = 1080×1920, 16:9 = 1920×1080), không phóng to video nhỏ hơn. Chỉ xuất 2K (`--res 2k`) hoặc 4K (`--res 4k`) khi người dùng YÊU CẦU rõ. Bản gốc 4K vẫn được hạ về 1080p khi xuất.
- **Tiêu đề hook: tự nghĩ và tự chốt**, không đưa phương án để người dùng chọn, không hỏi "tiêu đề này được chưa". Chỉ dùng tiêu đề người dùng đưa nếu họ tự nêu.
- **Nội dung chữ hiển thị: nghe không rõ thì tự suy từ bối cảnh** (chủ đề video, các câu trước–sau, tên riêng/thuật ngữ cùng ngành) rồi sửa chính tả; không hỏi lại về từ nghe không rõ, tên riêng, màu nhấn, kiểu chèn.
- **Mọi lựa chọn khác (màu nhấn, kiểu chữ, hiệu ứng, bố cục, chỗ zoom…) Claude tự quyết** và làm tới khi ra video hoàn chỉnh. Chỉ dừng hỏi khi người dùng yêu cầu rõ "cho tôi duyệt/hỏi trước", hoặc thiếu file đầu vào, hoặc có hành động không thể hoàn tác. Cuối cùng báo ngắn gọn những gì đã tự quyết.
- Các bước "duyệt / xác nhận / hỏi" ghi ở dưới là bước **Claude tự kiểm tra bằng ảnh/âm thanh**, KHÔNG phải chờ người dùng trả lời (trừ khi người dùng yêu cầu duyệt).
- **YÊU CẦU MỚI NHẤT CỦA CHỦ KÊNH = MẶC ĐỊNH CỦA SKILL** (chốt 2026-10-20). Mỗi khi chủ kênh góp ý / yêu cầu kiểu mới (VD tự zoom, tự căn giữa nhân vật, giữ chữ lâu hơn, tắt sub), Claude **cập nhật thẳng vào skill này** — SKILL.md (bảng MẪU CHUẨN mới nhất, ghi ngày chốt) + engine/script (giá trị mặc định, preset) + references + plan mẫu — để lần sau tự làm đúng mà không cần nhắc, KHÔNG chỉ lưu vào bộ nhớ. Luật mới mâu thuẫn luật cũ → luật mới thắng, sửa/đánh dấu luật cũ. Sau khi sửa, chạy thử lại trên video vừa làm để chắc mặc định mới cho ra đúng bản đã duyệt.

Skill phủ **lớp chữ + đồ họa nhẹ + SFX**, **dựng khung (căn giữa + zoom)** và — chỉ khi người dùng yêu cầu — **làm đẹp hình (mịn da, trắng da vừa phải, sáng, màu)** lên video đã dựng. Không cắt ghép.
Engine: `scripts/ed_overlay.py` (Python + ffmpeg/libass), dựng khung `scripts/reframe.py`, làm đẹp hình `scripts/grade.py`, font trong `fonts/`,
tách người `scripts/text3d/matte.py`, soát mặt `scripts/face_qa.py`. Gọi script bằng **đường dẫn tuyệt đối**.

## MẪU CHUẨN 2 — chủ kênh chốt 2026-10-20 (THẮNG mọi luật cũ bên dưới khi mâu thuẫn)
Plan mẫu: [examples/plan-mau-chuan-2.json](examples/plan-mau-chuan-2.json) (video 15s "lựa chọn quan trọng hơn nỗ lực").
Chủ kênh góp ý bản trước: sub chạy cả video thừa; chữ trôi nhanh không kịp đọc ("các bạn có biết TẠI SAO?");
nhấn 1 chữ trơ trọi ("NỖ LỰC") thì người xem không biết đang nhấn ý gì; lạm dụng chữ to sau đầu.

| # | Điều | Cụ thể |
|---|---|---|
| N1 | **Không sub cả video** | Engine mặc định `"subs": false`. Chỉ bật `"subs": true` khi người dùng yêu cầu sub. |
| N2 | **Nhấn CẢ CỤM có ngữ cảnh** | Không nhấn 1 chữ trơ trọi. Khuôn chuẩn `thin_silver`: dòng ngữ cảnh (Inter **Bold 118 vàng**, 2–5 từ) + chữ khóa to in hoa vàng: "sau bao nhiêu năm / NỖ LỰC", "các bạn có biết / TẠI SAO?", "lựa chọn sai / CON ĐƯỜNG". Dòng ngữ cảnh phải đọc được — không Light mảnh, không trắng trên trời sáng. |
| N3 | **Giữ chữ đủ lâu** | Engine tự kéo `end` tới sát cụm sau (`apply_hold`: tối đa +2.5s, tổng ≤ 6s). Câu hỏi/cụm ngắn đọc liền một hơi → `"sync": false` + `"t"` để hiện cả cụm một lúc. Tắt: `"hold": false`. |
| N4 | **Chọn đúng khuôn cho từng loại ý — không lạm dụng chữ to sau đầu** | Chữ to sau đầu (`thin_silver`/`caps_title`) chỉ cho **~3 ý mạnh nhất / 15s** (mở đầu, câu hỏi, khái niệm then chốt) — `check` báo "LẠM DỤNG CHỮ TO SAU ĐẦU" nếu vượt. **Câu chốt + câu kết** → `serif_pair` ở ngực (trắng + vàng nghiêng phẳng: "lựa chọn quan trọng / hơn nỗ lực", "cái đích / mong muốn"). **Câu phủ định** → `strike_chest` (chữ khóa vàng ở ngực, vạch đỏ gạch: "NỖ LỰC CÁCH MẤY"). |
| N5 | **TỰ ZOOM vào ý quan trọng (mặc định), không lạm dụng** | `reframe.py --plan` tự chọn từ plan: ~2 lần / 15s, cách nhau ≥ 4s — ưu tiên moment ghi `"zoom": true` → cụm `serif_pair` (câu chốt, +0.22 vào nhanh, giữ tới cụm sau) → cụm cuối video (câu kết, +0.08 đẩy chậm). Ép tay: `--zoom` hoặc plan `"zoom"`; tắt: plan `"zoom": false`. Cụm serif ở ngực trong lúc đã zoom nền (cảnh người đứng lệch) → cộng thêm ≤ +0.08, vì mặt to thì ngực hết chỗ, engine thu chữ ×0.7 (bù bằng `w` 0.84–0.9). |
| N6 | **TỰ căn nhân vật vào giữa khi đã đứng yên (mặc định)** | `reframe.py` tự dò điểm cắt cảnh + lúc đứng yên (tâm đầu lệch < 3% trong 0.5s); lúc đang đi vào khung thì không bám theo. Người đứng lệch → zoom nền vừa đủ (≤ 1.12) để dời khung về giữa. |
| N7 | **Làm đẹp hình — CHỈ KHI NGƯỜI DÙNG YÊU CẦU** ("làm đẹp video", "chỉnh màu", "tăng sáng", "mịn da", "trắng da"; chốt 2026-10-20) | Không yêu cầu → bỏ qua, giữ màu gốc. Có yêu cầu → `grade.py` sau `reframe.py`, trước khi phủ chữ (chữ không đổi màu): **làm mịn da** chỉ trên vùng da người (mask ∧ màu da, giữ vân da), **nâng sáng tự động** theo độ sáng trung bình (không làm tối), **da trắng VỪA PHẢI, KHÔNG VÀNG** (chủ kênh 2026-10-20: vùng da sáng thêm + bớt vàng trong Lab ở mức 0.6 — 1.0 thì trắng bệch; màu tổng thể TRUNG TÍNH hơi mát — KHÔNG làm ấm, bão hòa chỉ +3%, vì làm ấm/tăng bão hòa khiến da vàng), tương phản S mềm, nét nhẹ, tối góc nhẹ → look sang trọng cho video quay camera thường. Chỉnh: `--skin` (mịn 0–1, mặc định 0.6), `--white` (trắng da 0–1, mặc định 0.6 — cân bằng tự nhiên; 1.0 trắng quá, chủ kênh chốt), `--target` (độ sáng, 0.47). Engine tự dò mặt trên bản chưa grade (`reframe.mp4`, hoặc plan `"face_src"`). |

Tỉ lệ trong mẫu (15.1s, 6 cụm): 3 cụm sau đầu (NỖ LỰC, TẠI SAO?, CON ĐƯỜNG) · 2 cụm serif ngực (câu chốt, câu kết) · 1 vạch gạch ngực · 1 flash · 2 lần zoom.

## MẪU CHUẨN 1 (2026-10-07) — vẫn áp phần không mâu thuẫn MẪU CHUẨN 2
`Short Hook Demo_editorial_vang.mp4` (bản demo nội bộ, không kèm gói) · plan: `plan_vang.json` cùng thư mục.

| # | Điều | Cụ thể |
|---|---|---|
| M1 | **Mỗi lúc chỉ 1 điểm nhấn** | 1 cụm cho mỗi câu nói. Câu không có ý đắt → để trống (không sub), không cố nhấn. |
| M2 | **Chữ khóa to, giữa khung, trên đầu** | y ~0.18–0.28, **giữa khung theo chiều ngang**, ngay trên đỉnh đầu hoặc chìm một phần sau đầu (đầu che ≤ 1/2 một chữ cái, ≤ 2 chữ cái). Engine ưu tiên **dời lên**, giữ cỡ ≥ ×0.8, không dạt ngang. Mép trên an toàn 0.15 (chừa thanh TikTok). |
| M3 | **Ít kiểu chữ, một tông vàng** | Chỉ dùng: `thin_silver` · `caps_title` / `caps_big` · `serif_hook` · `serif_top_pair` · `serif_pair` (ngực) · `strike_chest` / `strike` · `neon` · `pills` · `flash`. Không chữ trắng mảnh ở tầng trên, không serif vàng nhạt trên nền tối, không đổi kiểu liên tục. |
| M4–M6 | **Sub nhỏ (chỉ khi `"subs": true`)** | Inter Light 70 trắng, 2–4 từ, ở ngực (y 0.52), viết thường; bỏ từ đang nhấn khỏi sub; cụm ngực / `neon` / `strike` / `pills` → ẩn sub. |

## Luật kỹ thuật (giữ nguyên, áp trong khuôn khổ MẪU CHUẨN)
| # | Luật |
|---|---|
| 1 | **Không viền, không hộp nền.** Bóng gọn (lệch chéo ~4% em, nhòe ít, đen ~55%) + **quầng tối mềm `"halo": "dark"`** cho chữ vàng. Engine đặt sẵn — plan chỉ cần `style` + `lines`. |
| 2 | **Màu**: chữ khóa + dòng ngữ cảnh VÀNG SÁNG (`gold` #FFD60A), dòng 1 cụm serif ngực trắng, đỏ chỉ cho vạch gạch. Bộ tím (`"theme": "tim"`) chỉ khi người dùng nói "chữ tím". Màu khác cho riêng 1 video → ghi đè `"palette"`/`"color"`. Nền tối/áo tối → `gold` phẳng (vân chảy `liquid` bị xám, chìm). |
| 3 | **Từng từ hiện đúng lúc nói** (blur-in 0.18s, engine dò mốc trong `words.json`), giữ bằng drift 2–6%, ra blur-out 0.2s. Không bay, không nảy. Chữ câu trước tắt hẳn rồi chữ câu sau mới vào. |
| 4 | **Chữ sau người** (`behind`, cần mask): mỗi chữ cái bị che ≤ 1/2, ≤ 2 chữ cái chạm; chữ lơ lửng được hạ tới khi đầu che 25–50% ở 1–2 chữ cái. Không có người → `"behind": false`. Engine tự dời, in kết quả khi `check`. |
| 5 | **Không che mặt — mọi khuôn mặt**: chữ phía trước người chạm mặt ≤ 3% (`FACE_MAX`); engine gộp khung mặt từ mask + mặt dò thật bằng OpenCV (`cv_faces`). Sau `render --preview` chạy `face_qa.py` — dòng báo < 1% ở chữ CHÌM SAU ĐẦU là mép chữ sau tóc (đúng thiết kế); chữ phía trước chạm mặt thì phải sửa. Báo ở khung mặt không trùng chữ → mở ảnh khung đó xác nhận báo nhầm. |
| 6 | **Vùng an toàn** (khung dọc): mọi chữ trong x 8–92%, **y 15–75%**. `check` in "VÙNG 3:4 → …"; báo KHÔNG ĐẠT → đổi khuôn câu đó. Tắt riêng 1 video: `"safe": false`. |
| 7 | **Selfie cận, cằm thấp (y > 0.58)**: phóng khung 125% neo trên → `reframe.mp4` (`crop=iw*0.8:ih*0.8:iw*0.08:ih*0.184,scale=<gốc>`), cắt y hệt mask → `mask_reframe.mp4`; chữ khóa `"behind": false` dưới cằm (y ~0.66). Báo người dùng video này không có chữ chìm sau đầu. |
| 8 | **Selfie 2 người / mặt chiếm giữa khung**: cụm ngực đặt `"y": 0.68–0.72`; dấu dòng dưới (Ế, Ỷ) đâm dòng trên → nới `"gap"` 0.12–0.26. |
| 9 | **Ngắt sub theo từ ghép** (khi bật sub, `scripts/vi_tu_ghep.txt`): không tách "thương hiệu", "bất động sản"; không bỏ lửng "của/tại/những" cuối cụm. |
| 10 | **Sub viết thường** (khi bật sub) — chỉ tên riêng/thương hiệu viết hoa (`"proper_nouns"`). |
| 11 | **Footage quay màn hình / B-roll đầy chữ**: không chữ nhấn đè lên; khi bật sub → `"sub_zones": [{"start","end","hide": true}]`. |
| 12 | **Bản ngang 16:9**: cụm nhấn vẫn theo N2–N4; khi bật sub: 1 dòng 8–12 từ ở đáy (y 0.86), Inter SemiBold 54 + quầng tối. |
| 13 | **SFX rất nhẹ, không nhạc** (master −9 dB): boom trầm hook đầu, whoosh nhẹ chữ trên đầu, swipe vạch gạch, "bloop" badge, riser + hit cho flash. Tự chuẩn −14 LUFS / đỉnh −1.5 dBTP. |
| 14 | Tiếng Việt: Playfair và Inter đủ dấu; chữ in hoa có dấu cao hơn nên engine tự nới dòng. Vạch gạch đè dòng ngữ cảnh → nới `"gap"` 0.3+. |

## Kiểu chữ (chi tiết: [references/kieu-chu.md](references/kieu-chu.md))
- **Dùng thường xuyên (MẪU CHUẨN 2):** `thin_silver` (cụm ngữ cảnh + chữ khóa, sau đầu) · `serif_pair` (câu chốt/kết, ngực) · `strike_chest` (phủ định, ngực) · `flash`. Thêm khi hợp: `caps_title` · `caps_big` · `serif_hook` · `serif_top_pair` · `neon` · `strike` · `pills`.
- **Chỉ khi người dùng yêu cầu riêng:** `serif_dark` · `thin_caps` · `thin_bold` (+`swap`) · `gradient_serif` · `serif_italic` · `caps_italic` · `serif_color` · `caps_invert` · `scatter` · `image` (logo) · `bubble` (CTA).

## Quy trình
1. **Thư mục làm việc** `<tên video>__editorial/` đặt cạnh video.
2. **Nhận giọng nói** `--model large-v3` (GPU): `transcribe` → `words.json` + `words.txt`. **Sửa chính tả** (chỉ sửa `w`, giữ thời gian), gộp mảnh tách (`1` + `%`). Whisper hay bịa câu cuối ("Hãy subscribe…") → xóa.
3. **Tách người**: `matte.py` → `mask.mp4`. Thiếu mô hình ONNX → xin phép người dùng rồi mới tải.
4. **Lên bảng theo câu** (mốc câu · loại ý · khuôn · cụm): mở đầu → `thin_silver` hook (ngữ cảnh + chữ khóa) chọn theo [references/100-tieu-de-thu-hut.txt](references/100-tieu-de-thu-hut.txt); ~3 ý mạnh nhất / 15s → `thin_silver` sau đầu; câu chốt + câu kết → `serif_pair` ngực; phủ định → `strike_chest`; bước ngoặt → `flash`; câu thường → để trống.
5. **Viết `plan.json`** theo [references/plan-schema.md](references/plan-schema.md), `"mask": "mask_reframe.mp4"`; plan mẫu: [examples/plan-mau-chuan-2.json](examples/plan-mau-chuan-2.json).
6. **Dựng khung — LUÔN chạy (mặc định)**: `reframe.py --plan` → tự căn giữa + tự zoom → `reframe.mp4` + `mask_reframe.mp4`. Đổi plan (thêm/bớt cụm serif, đổi mốc) → chạy lại `reframe.py` (+ `grade.py` nếu đang làm đẹp). Mặc định check/render chạy trên `reframe.mp4`.
6b. **Làm đẹp hình — CHỈ KHI NGƯỜI DÙNG YÊU CẦU**: `grade.py` → `reframe_grade.mp4`, rồi check/render chạy trên `reframe_grade.mp4` thay cho `reframe.mp4`. So ảnh mặt trước/sau: da mịn nhưng còn vân, sáng hơn gốc một chút, hồng hào tự nhiên — KHÔNG vàng/cam, KHÔNG trắng bệch, trời không cháy. Người dùng chê "trắng quá" → hạ `--white`; "vàng" → tăng `--white`; "tối" → tăng `--target`.
7. `check` → sửa hết cảnh báo (đọc CHỮ SAU NGƯỜI, VÙNG 3:4, LẠM DỤNG CHỮ TO SAU ĐẦU).
8. `render --preview` → trích khung giữa mỗi cụm bằng ffmpeg từ preview (đúng hơn `snap` cho chữ sau người) → **mở ảnh xem thật**: cụm đọc rõ, giữ đủ lâu, nhân vật ở giữa, cụm ngực không bị thu quá nhỏ → `face_qa.py` → `render` bản cuối (1080p mặc định, `--res 2k|4k` khi được yêu cầu).
9. Góp ý: sửa `plan.json` / `words.json` (chữ, chỗ zoom qua `"zoom"`) rồi chạy lại `reframe.py` + render. Góp ý kiểu MỚI → cập nhật luôn vào skill (xem QUY TẮC CHUNG).

```
S="<skill>/scripts"
python "$S/ed_overlay.py" transcribe "<video>" -o "<work>/words.json" --lang vi --model large-v3
python "$S/text3d/matte.py" "<video>" -o "<work>/mask.mp4"
# (viết plan.json trước) — tự căn giữa + tự zoom theo plan
python "$S/reframe.py" "<video>" --mask "<work>/mask.mp4" -o "<work>" --plan "<work>/plan.json"
# CHỈ KHI người dùng yêu cầu làm đẹp: grade rồi thay <base> = reframe_grade.mp4 (mặc định <base> = reframe.mp4)
python "$S/grade.py" "<work>/reframe.mp4" --mask "<work>/mask_reframe.mp4" -o "<work>/reframe_grade.mp4"
python "$S/ed_overlay.py" check  "<work>/<base>" "<work>/plan.json"
python "$S/ed_overlay.py" render "<work>/<base>" "<work>/plan.json" -o "<work>/preview.mp4" --preview
python "$S/face_qa.py" "<work>/reframe.mp4" "<work>/preview.mp4"
python "$S/ed_overlay.py" render "<work>/<base>" "<work>/plan.json" -o "<work>/<tên>_editorial.mp4"
# đổi bản nhận giọng sau khi đã có plan (VD small → large-v3): dời mọi mốc trong moments
python "$S/remap_plan.py" "<work>/plan.json" "<work>/words_cũ.json" "<work>/words.json"
```
Windows: đặt `PYTHONIOENCODING=utf-8` trước khi chạy (in tiếng Việt ra console cp1252 bị lỗi).
Chữ nhấn khớp nhầm từ (từ lặp gần nhau) → ghi `"at"` mốc từng từ cho dòng đó.

## Tham chiếu
- [references/phan-tich-video-mau.md](references/phan-tich-video-mau.md): phân tích video mẫu tiếng Anh gốc (font, chuyển động, SFX).
- [references/kieu-chu.md](references/kieu-chu.md): thông số từng kiểu chữ.
- [references/plan-schema.md](references/plan-schema.md): cấu trúc `plan.json`.
- [references/sfx.md](references/sfx.md): bảng SFX, thay bằng file WAV riêng.
- [references/checklist-qa.md](references/checklist-qa.md): kiểm tra trước khi giao.

Yêu cầu máy: Python 3.10+, ffmpeg/ffprobe có libass trên PATH,
`pip install numpy faster-whisper onnxruntime "opencv-python<5"` (OpenCV 5 bỏ bộ dò mặt Haar mà engine + `face_qa.py` dùng).
Engine tự xử lý: PyAV mới lỗi đọc âm thanh → giải mã bằng ffmpeg; nvenc có nhưng driver cũ → tự về libx264.
