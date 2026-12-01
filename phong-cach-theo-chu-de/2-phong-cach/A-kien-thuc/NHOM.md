# Nhóm A. KIẾN THỨC

Phong cách trong nhóm: `chia-se-kien-thuc`, `meo-top-list`

## Nhà sáng tạo đã học (TikTok, 24/11/2026)
| Kênh | Lĩnh vực | Quy mô | Ảnh khung |
|---|---|---|---|
| Davo's Lingo (@davoslingo) | giáo dục, tiếng Anh, AI | 4,2 triệu follow; video 538,8K view | `mau\davoslingo_…` |
| Dr. Thông Thái (@dr.thongthai) | sức khoẻ | (không đo) | `mau\dr.thongthai_…` |
| Bunni Makeup (@bunni_hoshichan) | làm đẹp | video 141,9K tim | `mau\bunni_hoshichan_…` |
| Cứu Hộ Đồ Vật (@cuuhodovat.review) | gia dụng, bóc phốt | video 4,9K tim | `mau\cuuhodovat_…` |
| Mike Like Design (Facebook) | công nghệ, AI | reel 21–54K view | `..\..\mau\03_…`, `05_…`, `06_…` |

## Kỹ thuật nhận ra
1. **Tiêu đề chủ đề cố định suốt video** ở vùng trên: Davo's Lingo dùng hộp trắng chữ đen in hoa ("VIỆT NAM VƯƠN TẦM QUỐC TẾ!"), Bunni dùng chữ trắng "TOP5 món makeup rẻ nhưng không phế". Người xem vào giữa video vẫn biết đang nói gì.
2. **Danh sách cộng dồn**: Bunni hiện "1. …", rồi "1. … 2. …" tới 5 mục, chữ nghiêng trắng ở 1/3 dưới, mỗi mục hiện đúng lúc cầm sản phẩm lên. Dễ làm, rất hợp `meo-top-list`.
3. **Chia khung minh hoạ trên, người nói dưới** (Davo's Lingo): ảnh/clip nhắc tới đặt nửa trên, người nói giữ nửa dưới; clip phản ứng chiếu toàn khung xen kẽ.
4. **Một người, một góc máy, phông nhận diện** (đèn neon logo kênh, mic cầm tay): nhận ra kênh ngay khung đầu.
5. **Video vẽ tay minh hoạ** (Dr. Thông Thái, gắn nhãn "do AI tạo"): bảng trắng, tay vẽ biểu tượng + chữ đỏ gạch chân. Cách làm kiến thức không cần quay người.
6. Bóc phốt (Cứu Hộ Đồ Vật) dùng lại clip Douyin còn chữ Trung + lồng tiếng Việt: **không học cách dùng lại clip người khác** (rủi ro bản quyền); chỉ học cấu trúc "sự thật đằng sau…".

## Công thức áp dụng với công cụ của mình
- Tiêu đề cố định: thêm 1 lớp PNG như thanh tiêu đề dầu gội (`thanh_tieu_de.py`) nhưng chữ là chủ đề video.
- Danh sách cộng dồn: `hien_thi.py` bảng danh sách hiện dần (`"at"`), đặt ở 1/3 dưới khi không có phụ đề chạy, hoặc vùng trên khi có phụ đề.
- Chia khung: `papercut` `presenter: split` hoặc `effects` không cần tách người.
- Vẽ tay: `explainer-studio` (kiểu bảng trắng) khi không có người nói.

## Kiến thức edit từ web (11/2026)
- **Một video một ý**; chủ đề dài thì chia series nhiều tập.
- Thuật ngữ, con số hiện trên màn hình **đúng lúc nói**; biểu đồ, bảng hiện như lớp phủ đúng khoảnh khắc nhắc tới.
- Màn hình nên chứa **thứ kiểm chứng được** (biểu đồ, bảng, bước làm, nguồn) thay vì footage chung chung.
- Giữ **nhất quán** nền, kiểu phụ đề, cách dựng giữa các video để người xem nhận ra kênh.
- Người nói là **điểm neo tin cậy**: trám không che quá ~8 giây liền; cắt lặng trước, trang trí sau.
- Kiến thức sức khoẻ, tài chính: nhịp bình tĩnh, không nhạc dồn dập, không cắt quá nhanh, không phóng đại; dễ hiểu nhưng không được đơn giản hoá sai.

Nguyên tắc chung cho mọi video: `kien-thuc-chung.md` ở thư mục gốc skill.
