# Theme — phong cách hình ảnh chọn theo NỘI DUNG

Theme không phải chuẩn cố định. Mỗi video chọn phong cách theo **chủ đề, cảm xúc, người xem và nơi đăng**. Khai báo trong `script.json`:

```json
"theme": "thuy-mac"
```

Không khai báo (hoặc `"mac-dinh"`) = phong cách mặc định của engine (nền giấy sáng, chữ khối đen/cam/xanh, thẻ viền đen).

## Cách chọn

1. Đọc kịch bản, trả lời 3 câu: *Nội dung thuộc thế giới nào?* (công nghệ, cổ văn, y tế, tài chính, trẻ em…) · *Người xem nên cảm thấy gì?* (hào hứng, tĩnh lặng, tin cậy, xúc động…) · *Nhịp nhanh hay chậm?*
2. Đối chiếu bảng dưới. Hợp thì dùng, nêu lựa chọn trong một câu khi báo người dùng.
3. **Không theme nào hợp → thiết kế theme mới cho nội dung đó**, đừng ép theme sẵn có (ví dụ chủ đề y khoa, tang lễ, thiếu nhi, hội nghị doanh nghiệp, Tết…). Có thể dùng lại cách tổ chức của `thuy-mac` làm mẫu.
4. Người dùng chỉ định phong cách → theo người dùng.

| Theme | Hợp với | Cảm giác | Không hợp |
|---|---|---|---|
| `mac-dinh` | Công nghệ, AI, phần mềm, repo GitHub, mẹo nhanh, sản phẩm số | Năng động, rõ ràng, nhịp nhanh | Chủ đề trang nghiêm, cảm xúc sâu, cổ điển |
| `thuy-mac` | Triết học phương Đông (Lão, Trang, Khổng, Phật), cổ văn, thơ, lịch sử Trung Hoa/Việt cổ, thiền, văn hoá truyền thống | Tĩnh, thâm trầm, nhiều khoảng trống | Tin công nghệ, số liệu dày đặc, nhịp nhanh, chủ đề hiện đại phương Tây |

Kèm theo theme nên chỉnh cho đồng bộ trong `script.json`: `music` (bpm, hợp âm; chủ đề tĩnh dùng bpm 66–80, `dm-bb-f-c`), `ticker`, và độ dày SFX trong `scenes.js` (chủ đề tĩnh: ít SFX, âm lượng nhỏ).

## Cấu trúc một theme

```
engine/themes/<ten-theme>/
  theme.css   ghi đè giao diện chung (nền, logo, thanh tiến trình, ticker, phụ đề, chuyển cảnh, .card, .chip) + class riêng
  theme.js    hàm vẽ riêng của theme (nạp sau lib-head.js, trước scenes.js) — dùng được trong mọi cảnh
  assets/     phông/ảnh của theme → được chép vào dist/theme/ (tham chiếu bằng url('theme/<file>'))
```

Quy tắc khi tạo theme mới:
- Tên hàm/hằng trong `theme.js` không trùng helper của engine (`head, pop, slide, type, count, check, burst, cursor, moveTo, ripple, frame, ring, stamp, outro, A, $, T, sfx, tl, rnd`, màu `O B R K G Y`).
- Phông phải có giấy phép cho phép dùng (OFL, Apache…); để file giấy phép trong `assets/`. Kiểm hiển thị đủ dấu tiếng Việt.
- Giữ vùng an toàn của engine (nội dung y 230–1590, phụ đề ≈1618–1738).
- Theme chỉ dùng lại khi hợp nội dung: ghi vào bảng trên phần "Hợp với / Không hợp".

## Theme `thuy-mac` — hàm có sẵn

`ttl` tiêu đề (nhãn son + serif, từ có `_` ở đầu tô son nghiêng) · `line` dòng chữ serif · `han` chữ Hán mực loang · `hanCol` cột chữ Hán theo lời đọc · `seal` triện son · `brush` nét cọ vẽ dần · `enso` vòng tròn thiền · `paint` tranh/ảnh chuyển động chậm (ảnh ở `images/<tên>.jpg`) · `mist` sương trôi · `slip` mảnh giấy dán · `outroInk` cảnh kết. Màu: `INK SON VANG GIAY MO`. Không dùng `head()` (chữ khối) với theme này.

Ảnh/tranh cho `paint`: ưu tiên tranh cổ public domain (Wikimedia Commons qua skill `video-footage-tu-tim`), xem từng ảnh trước khi dùng, ghi nguồn + giấy phép vào `SOURCES.md`.

Mẫu dùng đầy đủ: `VIDEO-XUAT/tao-video-giai-thich-noi-bat/dao-duc-kinh-chuong-1-v2/scenes.js` (video đó tự nhúng bộ hàm nên không khai báo `theme`; video mới chỉ cần `"theme": "thuy-mac"` và viết các hàm cảnh).
