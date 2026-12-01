"""ĐẶT THƯƠNG HIỆU CỦA BẠN cho cả bộ skill (thay chữ giữ chỗ "TÊN THƯƠNG HIỆU", logo tạm, hồ sơ thương hiệu).
Gọi qua dat-thuong-hieu.ps1, hoặc:
  python -I dat_thuong_hieu.py --ten "An Nhiên Studio" [--viet-tat AN] [--logo D:\\logo.png] [--slogan "..."] [--cta "..."] [--kenh "@annhien"]
Chạy lại bao nhiêu lần cũng được: lần sau đổi từ thương hiệu đang đặt sang thương hiệu mới (lưu ở thuong-hieu-hien-tai.json).
"""
import argparse, json, os, re, shutil, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(HERE); ROOT = os.path.dirname(S)
ap = argparse.ArgumentParser()
ap.add_argument("--ten", required=True); ap.add_argument("--viet-tat"); ap.add_argument("--logo")
ap.add_argument("--slogan"); ap.add_argument("--cta"); ap.add_argument("--kenh")
a = ap.parse_args()

def bo_dau(s):
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
def tach2(s):  # chia tên thành 2 dòng cho cảnh kết (dòng 2 = từ cuối)
    w = s.split(); return (" ".join(w[:-1]), w[-1]) if len(w) > 1 else (s, "")
ten = a.ten.strip(); vt = (a.viet_tat or "".join(w[0] for w in bo_dau(ten).split())[:3]).upper()
kenh = a.kenh or "@" + re.sub(r"[^a-z0-9]", "", bo_dau(ten).lower())
STATE = os.path.join(HERE, "thuong-hieu-hien-tai.json")
if not os.path.exists(os.path.join(S, "video-bo-nhan-dien", "brand", "mac-dinh.json")) and not os.path.exists(STATE):
    sys.exit("Bộ skill này chưa được làm sạch (chưa có chữ giữ chỗ). Chỉ dùng trên bản gói gửi bạn (dong-goi.ps1 -ChoBan).")
cur =json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {
    "upper": "TÊN THƯƠNG HIỆU", "title": "Tên Thương Hiệu", "lower": "tên_thương_hiệu", "ascii": "TEN THUONG HIEU",
    "ascii_title": "Ten Thuong Hieu", "slug": "tenthuonghieu", "u1": "TÊN THƯƠNG", "u2": "HIỆU", "t1": "Tên Thương", "t2": "Hiệu", "kenh": "@ten-kenh"}
u1, u2 = tach2(ten.upper()); t1, t2 = tach2(ten)
new = {"upper": ten.upper(), "title": ten, "lower": ten.lower(), "ascii": bo_dau(ten).upper(), "ascii_title": bo_dau(ten),
       "slug": re.sub(r"[^a-z0-9]", "", bo_dau(ten).lower()), "u1": u1, "u2": u2, "t1": t1, "t2": t2, "kenh": kenh}
PAIRS = [(f"head(sc,'{cur['u1']}','{cur['u2']}'", f"head(sc,'{new['u1']}','{new['u2']}'"),
         (f"o.name1||'{cur['t1']}'", f"o.name1||'{new['t1']}'"), (f"o.name2||'{cur['t2']}'", f"o.name2||'{new['t2']}'")]
cur.setdefault("cta_cap", "Xem thêm video mới"); cur.setdefault("cta_low", "xem thêm video mới")
cta = (a.cta or cur["cta_cap"]).strip().rstrip(".")
new["cta_cap"] = cta[:1].upper() + cta[1:]; new["cta_low"] = cta[:1].lower() + cta[1:]
new["cta_low"] = cur["cta_low"]   # câu đọc cuối "Theo dõi <tên> để xem thêm video mới" giữ tự nhiên; -Cta chỉ đổi nhãn nút + hồ sơ
PAIRS += [(cur[k], new[k]) for k in ("upper", "title", "lower", "ascii", "ascii_title", "slug", "kenh", "cta_cap") if cur.get(k)]
TEXT = (".md", ".txt", ".py", ".js", ".mjs", ".cjs", ".ts", ".json", ".css", ".html", ".ps1", ".sh", ".yaml", ".yml")
SKIP = {"node_modules", ".venv", "__pycache__", ".git", "site-packages", "vendor"}
n = 0
for base in (S, os.path.join(ROOT, "TOOLS", "skill-repos"), ROOT):
    for dp, dn, fs in os.walk(base):
        dn[:] = [d for d in dn if d not in SKIP] if base != ROOT else []
        for f in fs:
            p = os.path.join(dp, f)
            if not f.lower().endswith(TEXT) or f in ("dat_thuong_hieu.py", "thuong-hieu-hien-tai.json", "package-lock.json") or os.path.getsize(p) > 3_000_000: continue
            try: t0 = open(p, encoding="utf-8").read()
            except UnicodeDecodeError: continue
            t = t0
            for o, r in PAIRS:
                if o and o != r: t = t.replace(o, r)
            if t != t0: open(p, "w", encoding="utf-8", newline="").write(t); n += 1

# hồ sơ thương hiệu của video-bo-nhan-dien
bd = os.path.join(S, "video-bo-nhan-dien", "brand"); bj = os.path.join(bd, "mac-dinh.json")
if os.path.exists(bj):
    j = json.load(open(bj, encoding="utf-8")); j["name"] = ten.upper(); j["short"] = vt
    if a.slogan: j["tagline"] = a.slogan
    if a.cta: j["cta"] = a.cta
    json.dump(j, open(bj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# logo + ảnh đại diện
from PIL import Image, ImageDraw, ImageFont
av = os.path.join(S, "tao-video-giai-thich-noi-bat", "assets", "tiktok-avatar.jpg"); lg = os.path.join(bd, "logo.png")
if a.logo:
    src = Image.open(a.logo).convert("RGBA"); src.save(lg)
    os.makedirs(os.path.join(ROOT, "TU-LIEU", "LOGO"), exist_ok=True); shutil.copy(a.logo, os.path.join(ROOT, "TU-LIEU", "LOGO", os.path.basename(a.logo)))
    w, h = src.size; m = min(w, h); sq = src.crop(((w - m) // 2, (h - m) // 2, (w - m) // 2 + m, (h - m) // 2 + m)).resize((400, 400))
    bg = Image.new("RGB", (400, 400), "white"); bg.paste(sq, (0, 0), sq); bg.save(av, quality=92)
else:
    for p in (av, lg):
        if not os.path.exists(os.path.dirname(p)): continue
        size = 400; im = Image.new("RGB", (size, size), (40, 40, 44)); d = ImageDraw.Draw(im)
        d.ellipse((24, 24, size - 24, size - 24), fill=(255, 74, 28))
        fp = next((x for x in (r"C:\Windows\Fonts\arialbd.ttf", os.path.join(S, "effects", "fonts", "Inter.ttf")) if os.path.exists(x)), None)
        fnt = ImageFont.truetype(fp, int(size * (.38 if len(vt) <= 2 else .28))) if fp else ImageFont.load_default()
        d.text((size / 2, size / 2), vt, font=fnt, fill="white", anchor="mm")
        if p.endswith(".png"):
            al = Image.new("L", (size, size), 0); ImageDraw.Draw(al).ellipse((24, 24, size - 24, size - 24), fill=255); im.putalpha(al)
        im.save(p)
json.dump(new, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"Đã đặt thương hiệu: {ten}  (viết tắt {vt}, kênh {kenh})  — sửa {n} tệp, logo: {'của bạn' if a.logo else 'chữ ' + vt}.")
print("Mở phiên mới của Claude Code để skill dùng thương hiệu mới.")
