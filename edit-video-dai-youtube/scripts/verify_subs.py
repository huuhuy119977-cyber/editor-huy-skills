"""ĐỐI CHIẾU phụ đề với KHUNG HÌNH (OCR): các từ Latin/số/tên riêng trong phụ đề phải xuất hiện trên màn hình hoặc là tên người dùng đã xác nhận.
In cảnh báo cho từ KHÔNG thấy trên màn hình (±6s) để người dựng kiểm tra bằng mắt (vd 'Orbit 5' sai, màn hình ghi 'Claude Opus 5')."""
import json, os, re, unicodedata
BASE = os.path.dirname(os.path.abspath(__file__)); WK = os.path.join(BASE, "..", "work")
subs = json.load(open(os.path.join(WK, "subs.json"), encoding="utf-8")); ocr = json.load(open(os.path.join(WK, "ocr.json"), encoding="utf-8"))
def norm(x): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", x.lower()).encode("ascii", "ignore").decode())
KNOWN = {"editorhuy", "topview", "topviewai", "youtube", "claudecode", "chatgptcodex", "plugintopview", "like", "ai"}   # tên người dùng/kênh/sản phẩm đã xác nhận
bad = 0
for sb in subs:
    near = [v for k, v in ocr.items() if sb["s"] - 6 <= float(k) <= sb["e"] + 6]
    blob = norm(" ".join(it[4] for v in near for it in v["items"]))
    for m in re.finditer(r"\*\*(.+?)\*\*", sb["text"]):
        grp = m.group(1)
        if not re.search(r"[A-Za-z0-9]", grp): continue
        parts = [p for p in re.split(r"[:,]", grp) if re.search(r"[A-Za-z0-9]", p)]
        for part in parts:
            toks = [t for t in part.split() if re.fullmatch(r"[A-Za-z0-9.\-+$%]+", t) and (re.search(r"[A-Z0-9]", t))]   # chỉ tên riêng/số (ASCII)
            if not toks: continue
            n = norm("".join(toks))
            if n in KNOWN or n in blob: continue
            # thử từng từ
            miss = [t for t in toks if norm(t) not in blob and norm(t) not in KNOWN]
            if miss:
                bad += 1; print(f"⚠ {int(sb['s']//60)}:{sb['s']%60:04.1f}  '{part.strip()}' — không thấy trên màn hình: {miss}   [{sb['text']}]")
print("xong;", bad, "cảnh báo")
