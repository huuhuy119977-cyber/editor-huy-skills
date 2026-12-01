"""PHỤ ĐỀ CHỌN LỌC (tay): chỉ những câu quan trọng, hiển thị ĐỦ cụm từ khóa. -> work/subs.json [{s,e,text}] (text có **từ vàng**).
Mỗi mục: (mốc gần đúng, "từ bắt đầu", "từ kết thúc", "nội dung hiển thị") hoặc dict(s=,e=,text=) khi đặt tay.
Thời gian lấy từ transcript đã rà tay (work/words_fixed.json); KHÔNG sub đoạn nghe không rõ; không đè đoạn bảo vệ/thẻ minh họa."""
import json, os, re, unicodedata
BASE = os.path.dirname(os.path.abspath(__file__)); WK = os.path.join(BASE, "..", "work")
words = json.load(open(os.path.join(WK, "words_fixed.json"), encoding="utf-8"))
PROT = [(a, b) for a, b, *_ in json.load(open(os.path.join(BASE, "..", "protected.json"), encoding="utf-8"))]
EV = json.load(open(os.path.join(WK, "events.json"), encoding="utf-8"))
def norm(w): return re.sub(r"[^\w]", "", unicodedata.normalize("NFC", w.lower()))
TOK = [norm(w["w"]) for w in words]
def find(a, b, near):
    A = [norm(x) for x in a.split()]; B = [norm(x) for x in b.split()]
    cand = [i for i in range(len(TOK) - len(A)) if TOK[i:i + len(A)] == A and near - 5 <= words[i]["s"] <= near + 9]
    if not cand: return None
    i = min(cand, key=lambda i: abs(words[i]["s"] - near))
    for j in range(i, min(len(TOK) - len(B), i + 60)):
        if TOK[j:j + len(B)] == B: return words[i]["s"], words[j + len(B) - 1]["e"]
    return None

S = [  # (near, a, b, text)
 (0.5, "một bản", "bằng ai", "Bản **nâng cấp** mới cho người thích **dựng phim bằng AI**"),
 dict(s=18.7, e=23.3, text="Tiết kiệm nhiều **thời gian**, **công sức** và **credit**"),
 (29.5, "về chi phí", "không giới hạn", "Cuối video: **chi phí** và gói **Seedance 2.5 không giới hạn**"),
 (56, "3d builder", "riêng của các bạn", "**3D Builder**: xây dựng cả **thế giới 3D** riêng của bạn"),
 # (bỏ bớt) (63.5, "mục đích", "chuẩn hơn", "**Kiểm soát** cảnh quay và **camera** chuẩn hơn"),
 (87, "tức là các bạn", "rất là rẻ", "Tạo **video nháp** với **chi phí rất rẻ**"),
 (117, "cứ lên youtube", "topview ai", "Tìm **Editor Huy Topview AI** trên YouTube"),
 (726, "xem lại", "editor huy", "Xem lại video trên kênh YouTube **Editor Huy**"),
 (129.5, "tiếp theo", "phim của các bạn", "Mô tả ý tưởng về **thế giới 3D** cho bộ phim"),
 # (bỏ bớt) (140, "tái tạo", "3d của bạn", "**Tải hình lên** để tái tạo thành **thế giới 3D**"),
 # (bỏ bớt) (177, "về cái việc", "của các bạn", "Chọn **model** AI để xây dựng thế giới 3D"),
 (182, "ví dụ", "opus 5", "Model hàng đầu: **GPT-6 Astra**, **Claude Fable 5**, **Claude Opus 5**"),
 # (bỏ: thẻ so sánh model đã nêu Qwen 3.8 Flash — không sub thêm) (205, "cái model là", "rất là nhiều", "**Qwen 3.8 Flash**: rẻ hơn rất nhiều"),
 (241, "rồi các bạn hoàn toàn", "3d này", "Chỉnh sửa **bất kỳ thứ gì** trong thế giới 3D"),
 dict(s=265.5, e=272.0, text="Thêm **nhân vật**, **vật thể**, **nhà**, **cửa**, **xe**, **camera**"),
 # (bỏ bớt) (286, "và cũng như là những cái phần motion", "hành động", "Có sẵn **motion**, **pose**, **hành động**"),
 (299, "chúng ta sẽ cần", "cảnh 3d", "**Trích xuất cảnh 3D** để tạo ảnh hoặc video"),
 (317, "để chúng ta có thể tạo", "3d như thế này", "Tạo **hình ảnh**, **video** hoặc **storyboard** từ mô hình 3D"),
 dict(s=373.3, e=380.5, text="**Click to Edit**: bấm đúng chỗ cần chỉnh sửa"),
 (409, "một thành phần", "tuyệt vời luôn", "Các phần khác **giữ nguyên** hoàn toàn"),
 (422, "cái tính năng click", "chỉnh sửa video", "Click to Edit cũng **chỉnh sửa được video**"),
 (473, "phần style", "làm phim cho các bạn", "**Style**: nhiều phong cách làm phim có sẵn"),
 # (bỏ bớt) (491, "phần camera", "làm sẵn", "**Camera**: chuyển động **preset** làm sẵn"),
 (548.5, "bản nháp 480", "cực kỳ thấp", "**Bản nháp 480p**: độ phân giải thấp, chi phí **cực thấp**"),
 (563, "mình sẽ tốn", "45 cái credit", "Video 30 giây: **45 credit**"),
 (575, "chế độ nháp", "một nửa", "Bật **Draft 480p**: giảm **hơn một nửa** chi phí"),
 (598, "nếu các bạn xài", "credit nha", "Gói **không giới hạn**: **không tốn credit**"),
 (689, "clip edit", "hình ảnh luôn", "**Clip Edit**: chỉnh sửa video như chỉnh sửa ảnh"),
 (699, "chỉ cần bôi", "chỉnh sửa những", "**Bôi** vùng cần sửa, rồi **nhập yêu cầu** chỉnh sửa"),
 (760, "core skill", "như thế này", "**Core Skill** dành riêng cho **làm phim**"),
 dict(s=785.5, e=790.8, text="**Plugin Topview** gắn vào **Claude Code** hoặc **ChatGPT Codex**"),
 (806, "cứ lên kênh", "topview ai", "Tìm **Editor Huy Topview AI** trên YouTube"),
 # (bỏ bớt) (815, "chi phí và cũng như cái gói", "không giới hạn nha", "**Chi phí** và gói **tạo video không giới hạn**"),
 (836, "số một ngày nay", "credit nha", "**Seedance 2.5**: tạo video **không giới hạn**, **không tốn credit**"),
 (841, "với những model trên", "30 ngày", "Model khác: **365 ngày**, **Seedance 2.5: 30 ngày**"),
 (852, "các bạn lưu ý", "hơi lâu", "Video **không giới hạn** sẽ **chạy lâu hơn**"),
 (870, "thích hợp", "thành quả", "Hợp để **test thử** hoặc **chạy qua đêm**"),
 (886, "cần mua", "theo", "Cần mua gói **Ultra** theo **năm**"),
 (890, "đang giảm lên đến", "2 phần 3", "Giảm đến **67%**: từ **150$** còn **50$**"),
 # (bỏ bớt) (898, "thì cái chương trình này", "xem xét kỹ", "Chương trình **có giới hạn**, cân nhắc kỹ"),
 (915, "nếu các bạn thấy video", "đăng ký", "Thấy hữu ích? **Like** và **Đăng ký** kênh"),
]
cards = [(e["t0"], e["t0"] + e["dur"]) for e in EV if e["kind"] == "card"]
out = []
for it in S:
    if isinstance(it, dict): s, e, text = it["s"], it["e"], it["text"]
    else:
        r = find(it[1], it[2], it[0])
        if not r: print("KHÔNG TÌM THẤY:", it[3]); continue
        s, e, text = r[0], r[1], it[3]
    s = max(0.05, s - 0.15); e += 0.9
    e = max(e, s + 2.4)
    for a, b in PROT:                      # không đè đoạn bảo vệ
        if s < b and e > a:
            if s < a: e = min(e, a - 0.1)
            else: s = max(s, b + 0.1)
    for a, b in cards:                     # không đè thẻ minh họa toàn màn hình
        if s < b and e > a:
            if s < a: e = min(e, a - 0.1)
            else: s = max(s, b + 0.1)
    if e - s < 1.8: print("BỎ (quá ngắn sau khi tránh đoạn bảo vệ/thẻ):", text); continue
    out.append(dict(s=round(s, 2), e=round(e, 2), text=text))
out.sort(key=lambda x: x["s"])
for i in range(len(out) - 1):          # không chồng nhau
    if out[i]["e"] > out[i + 1]["s"] - 0.1: out[i]["e"] = max(out[i]["s"] + 1.8, out[i + 1]["s"] - 0.1)
json.dump(out, open(os.path.join(WK, "subs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "phụ đề,", round(sum(o["e"] - o["s"] for o in out)), "s")
for o in out: print(f"{int(o['s']//60)}:{o['s']%60:04.1f}-{o['e']:.1f}  {o['text']}")
