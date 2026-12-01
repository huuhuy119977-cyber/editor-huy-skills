# Viết hoạt cảnh (`videos/<slug>/scenes.js`)

`scenes.js` chỉ chứa các hàm cảnh. Engine (`engine/lib-head.js` + `engine/lib-tail.js`) bọc quanh: tạo timeline GSAP `tl`, nền, logo, tiến trình, ticker, phụ đề, chuyển cảnh, và gọi từng cảnh theo `scene-plan.json`.

```js
B_['id-canh']=(sc,t0,d,i)=>{ ... };   // sc: lớp chứa cảnh 1080×1920 · t0: giây bắt đầu · d: thời lượng cảnh · i: chỉ số cảnh
```
Mọi thời điểm là **giây tuyệt đối** trên timeline chung (`t0+.5` = 0,5 giây sau khi cảnh bắt đầu).

## Khung hình & vùng an toàn (1080×1920)

| Vùng | y (px) | Ghi chú |
|---|---|---|
| Logo + thanh tiến trình | 80–182 | Engine vẽ sẵn, đừng đặt chữ ở đây |
| Tiêu đề `head()` | từ 250 | 2 dòng, cao ≈ 2,1 × cỡ chữ |
| **Nội dung chính** | 540–1590 | Dùng 2/3 chiều cao này cho hình chính |
| Phụ đề | ≈1618–1738 | Luôn hiện; không đặt nội dung quan trọng ở đây |
| Ticker | ≈1766–1802 | |

Lề trái/phải 60–90px. Camera zoom nhẹ 1,035× suốt cảnh, nên đừng đặt chữ sát mép. Tiêu đề: mỗi dòng ≲ **1550 ÷ cỡ chữ** ký tự in hoa (cỡ 118 → 13 ký tự, cỡ 92 → 16 ký tự). Nếu dòng dài thì giảm `size`.

Màu có sẵn: `O` cam #ff4a1c · `B` xanh #2a3cff · `R` đỏ #e0202a · `K` đen #0d0d0d · `G` lục #1fa855 · `Y` vàng #ffb400. Chữ `font:900 Npx Inter`. Thẻ: class `card` (nền trắng, viền đen 4px, đổ bóng cứng); `chip`, `mono` (chữ máy), `bar` (thanh cửa sổ), `dots`.

## Hàm có sẵn

| Hàm | Việc làm |
|---|---|
| `A(parent,css,html,cls)` | Tạo div `position:absolute` |
| `$(parent,cls,css,html)` | Tạo div thường (flow) |
| `head(sc,dòng1,dòng2,màuDòng2,t,{y,size})` | Tiêu đề 2 dòng chữ chạy từng từ + SFX `hit` |
| `pop(el,t,{s,r,d})` | Phóng to bật ra (scale/opacity) |
| `slide(el,t,x,y,d)` | Trượt từ lệch (x,y) về vị trí |
| `type(node,text,t,dur,every)` | Gõ chữ + tiếng phím |
| `count(node,to,t,dur,fmt,tick)` | Số đếm tăng, `fmt=v=>Math.round(v)+'K+'` |
| `check(parent,css,size,màu,t)` | Dấu tick vẽ nét |
| `burst(sc,cx,cy,t,n,màu[],r)` | Pháo mảnh giấy + SFX `sparkle` |
| `cursor(sc,x,y)` + `moveTo(c,t,x,y,d)` | Con trỏ chuột di chuyển |
| `ripple(sc,cx,cy,t,màu)` | Vòng sóng khi bấm + SFX `click` |
| `frame(sc,css,w,h,ảnh,ix,iy,iw)` | Cửa sổ trình duyệt chứa ảnh chụp (trả `{f,s}`) |
| `ring(parent,css,t,màu,w,h)` | Khung khoanh vùng trên ảnh + SFX `tick` |
| `stamp(sc,css,chữ,màu,t,độXoay,size)` | Con dấu đóng + SFX `stamp` |
| `outro(sc,t0,d,{cta})` | Cảnh kết chuẩn (avatar, tên kênh, nút Theo dõi) |
| `T(i,/regex/,n,dựPhòng)` | Thời điểm từ thứ n khớp regex trong lời cảnh `i` (theo chữ phụ đề, viết thường, bỏ dấu câu) |
| `sfx(tên,t,âmLượng)` | Đặt SFX: `whoosh riser hit tick key pop click stamp chime buzz sparkle` |
| `rnd()` | Ngẫu nhiên có hạt giống (xác định) |
| `tl` | Timeline GSAP: `tl.fromTo(el,{từ},{đến,duration,ease},t)`, `tl.set`, `tl.to` |

Dùng GSAP trực tiếp cho thứ khác (`tl.fromTo`, `strokeDashoffset` vẽ nét SVG, stagger...). Mọi phần tử tạo ra phải có chuyển động vào bằng `tl` (nếu không nó hiện ngay từ giây 0 của cảnh vì cảnh mở sẵn); phần tử cần ẩn trước thì `tl.fromTo(el,{opacity:0},{opacity:1,...},t)`.

## Đồng bộ với lời đọc

```js
const tt=T(i,/vibe/,0,4.4);   // thời điểm từ "vibe" đầu tiên; 4.4 = giây dự phòng tính từ đầu cảnh
pop(stampEl,tt,{s:1.6});sfx('stamp',tt+.2);
```
`T` đọc từ `captions.html`, nên regex phải khớp chữ **hiển thị** (sau `captionMap`, viết thường, không dấu câu): `AI` → `/^ai$/`. Khi chạy `sfx`/`check`, mọi `T` không khớp được in ra dưới dạng cảnh báo.

## Danh mục kiểu cảnh (mã mẫu: `references/example-scenes.js`)

| Ý cần diễn đạt | Kiểu hoạt cảnh | Cảnh mẫu (id) |
|---|---|---|
| Con số/uy tín | Số đếm lớn + hình nổ tia/pháo | `intro-stars` |
| "Dành cho ai" | Ảnh chụp trong `frame` + `ring` khoanh vùng + 3 thẻ bay vào + con trỏ | `intro-audience` |
| Trước/sau, đối lập | Chat gõ chữ → checklist 3 dòng → con dấu gạch bỏ vs xác nhận | `intro-position` |
| Số liệu cộng đồng | Hai thẻ số đếm + biểu đồ cột tăng dần | `intro-social` |
| Quy trình nhiều bước | Trục dọc/ngang các bước hiện lần lượt gắn với từng từ | `intro-scope` |
| Khái niệm module/ghép | 3 khối bay vào ghép lại | `modular` |
| Lọc/phễu yêu cầu | Phễu SVG + dấu hỏi rơi vào | `clarify` |
| Soi kỹ một đoạn nguồn | Ảnh chụp + vệt highlight vàng | `grill` |
| Tài liệu/ghi chú | Thẻ giấy có nhãn bay vào | `docs` |
| Vòng lặp/chu trình | Vòng tròn 3 cung vẽ dần | `tdd` |
| Thất bại / thành công | Terminal đen: lỗi đỏ → dòng xanh `chime` | `red`, `green` |
| Trước/sau cấu trúc | Đồ thị rối biến thành gọn (morph vị trí) | `refactor` |
| Kiến trúc/phụ thuộc | Sơ đồ nút + đường vẽ nét + thanh quét | `architecture` |
| Lựa chọn | 3 thẻ A/B/C trượt vào | `control` |
| Cài đặt/bắt đầu | Ảnh README + khoanh lệnh + chip | `setup` |
| Câu hỏi bình luận | Dấu `?` lớn + chip lựa chọn + con trỏ chọn | `question` |
| Kết | `outro()` | `outro` |

Với nội dung mới, **thiết kế hoạt cảnh theo ý của câu**: hỏi "người xem nên *thấy* gì khi nghe câu này?" (dòng lệnh chạy, dữ liệu đi qua các hộp, hộp thoại, danh sách tích dần, thanh tiến độ, so sánh hai cột, dòng thời gian...). Tái sử dụng kỹ thuật, không sao chép nguyên cảnh cho ý khác.

## Danh sách kiểm tra mỗi cảnh

- Có chữ tiêu đề (`head`) trừ cảnh `outro`; chuyển động đầu tiên xuất hiện ≤ 0,5 giây sau `t0`; có gì đó chuyển động ít nhất mỗi ~1,5 giây.
- Nội dung xuất hiện **đúng lúc từ tương ứng được nói** (dùng `T`), kết thúc trước khi cảnh hết (`t0+d`).
- Chữ không tràn, không đè phụ đề/logo, đủ tương phản; chữ nhỏ nhất ≥ 24px.
- Ảnh chụp thật khớp ý, không bị banner che, mỗi ảnh một lần.
- SFX chỉ ở hành động thật; không phát SFX liên tục làm át giọng.
