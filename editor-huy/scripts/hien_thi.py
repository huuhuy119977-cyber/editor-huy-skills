"""Lớp hiển thị chuẩn Editor Huy (đã duyệt 16/11/2026): phụ đề một dòng cố định + bảng chữ vùng trên + thẻ câu chốt.
KHÔNG icon, KHÔNG sticker. Cùng lúc tối đa: phụ đề + 1 bảng trên.

  python -I hien_thi.py render <video> <out.mp4> --words words.json [--panels panels.json] [--keywords "rụng tóc,1 lít"]
  python -I hien_thi.py check  --words words.json [--panels panels.json]      # chỉ kiểm, không render

words.json : [{"text","start","end"}]  hoặc  {"words":[{"w","s","e"}]}
panels.json: {"keywords":["..."], "panels":[
   {"type":"panel","t0":2.6,"t1":6.0,"lines":[{"text":"KÊNH 1 TRIỆU VIEW"},{"text":"MÀ VẪN RA KHÁCH","color":"yellow"}]},
   {"type":"panel","t0":40,"t1":49,"lines":[{"text":"3 QUYẾT ĐỊNH","color":"yellow"},{"text":"1. Ai trả tiền?","at":41.5},{"text":"2. Ai dùng kênh?","at":44}]},
   {"type":"card","t0":20,"t1":23,"top":"VIEW CAO THÌ CÓ HỨNG","bottom":"VIEW THẤP MAI NẢN"},
   {"type":"note","t0":14,"t1":17,"text":"Nguồn: ...","pos":"tl"}]}
Dòng có "at" = hiện dần tại mốc đó và giữ đến hết bảng.
"""
import argparse, json, os, re, subprocess, sys, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FONT_DIR = r"D:\EDIT VIDEO CLAUDE\TU-LIEU\FONT"
FONT_CANDS = [os.path.join(FONT_DIR, "montserrat", "Montserrat-ExtraBold.otf"),
              os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "edit-video-cao-cap", "fonts", "Inter-Black.ttf"),
              r"C:\Windows\Fonts\arialbd.ttf"]
WHITE, YELLOW, BLACK = (255, 255, 255), (255, 212, 0), (0, 0, 0)
CFG = dict(sub_y=0.72, sub_size=0.031, sub_max_w=0.80, sub_max_words=6, sub_max_chars=24,
           panel_top=0.09, panel_size=0.026, panel_max_w=0.84, panel_alpha=170,
           card_size=0.040, card_dim=0.72, note_size=0.016,
           panel_min_dur=2.5, panel_min_gap=6.0)


def font(px):
    for p in FONT_CANDS:
        if os.path.exists(p):
            return ImageFont.truetype(p, int(px))
    return ImageFont.load_default()


def norm(s):
    s = unicodedata.normalize("NFC", s).lower()
    return re.sub(r"[^\w%]+", "", s, flags=re.UNICODE)


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def load_words(path):
    j = load(path)
    j = j.get("words", j) if isinstance(j, dict) else j
    out = []
    for w in j:
        t = (w.get("text") or w.get("w") or "").strip()
        if t:
            out.append(dict(t=t, s=float(w.get("start", w.get("s", 0))), e=float(w.get("end", w.get("e", 0)))))
    return out


def mark_keywords(words, keywords):
    keys = [[norm(x) for x in k.split()] for k in keywords if k.strip()]
    toks = [norm(w["t"]) for w in words]
    for k in keys:
        n = len(k)
        for i in range(len(toks) - n + 1):
            if toks[i:i + n] == k:
                for w in words[i:i + n]:
                    w["hl"] = True


# Từ ghép tiếng Việt không được ngắt dòng ở giữa (02/12/2026: video 2 HTOP bị "SẢN | PHẨM", "CHIẾT | KHẤU", "HỢP | TÁC").
# Thêm vào đây khi gặp; các cụm trong "keywords" của panels.json cũng được giữ liền (xem set_compounds).
COMPOUNDS = {tuple(x.split()) for x in """sản phẩm|chiết khấu|hợp tác|đại lý|phân phối|nhà phân phối|doanh số|hệ sinh thái|truyền thông|hình ảnh|quy định
|giấy tờ|hóa đơn|hoá đơn|chính sách|bảng giá|lợi nhuận|quay vòng|nguồn vốn|khách hàng|kinh doanh|toàn quốc|thông tin|đối tác|tư liệu
|chính ngạch|làm đẹp|bài bản|cuối năm|tối đa|hấp dẫn|quyền lợi|cộng tác viên|bán hàng|quy trình|hỗ trợ|liên hệ|biên độ|dầu gội|bùn khoáng
|ngũ cốc|cơm cháy|có thể|tất cả|đi đường|xuất hóa đơn|táo đỏ|thời trang|bộ sưu tập|người nổi tiếng|tin dùng|mở rộng|chính thức|cực kỳ|bứt phá|thiết thực|hộ kinh doanh""".replace("\n", "").split("|") if x.strip()}


COMPOUNDS = {tuple(norm(w) for w in c) for c in COMPOUNDS}


def set_compounds(keywords):
    for k in keywords or []:
        t = tuple(norm(x) for x in k.split())
        if len(t) >= 2:
            COMPOUNDS.add(t)


def _breaks_compound(cur, nxt_words):
    """True nếu ngắt giữa cur[-1] và từ kế tiếp sẽ cắt đôi một từ ghép."""
    if not nxt_words:
        return False
    tail = [norm(x["t"]) for x in cur[-3:]]
    head = [norm(x["t"]) for x in nxt_words[:3]]
    for c in COMPOUNDS:
        n = len(c)
        for k in range(1, n):            # k chữ đầu của từ ghép nằm cuối dòng này
            if k <= len(tail) and n - k <= len(head) and tuple(tail[-k:]) == c[:k] and tuple(head[:n - k]) == c[k:]:
                return True
    return False


def group_lines(words):
    lines, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        chars = sum(len(x["t"]) for x in cur) + len(cur) - 1
        end_punct = w["t"][-1] in ",.?!:;…"
        gap = (nxt["s"] - w["e"]) if nxt else 9
        full = len(cur) >= CFG["sub_max_words"] or (nxt and chars + 1 + len(nxt["t"]) > CFG["sub_max_chars"])
        # câu mới (phiên âm thiếu dấu chấm): từ kế tiếp viết hoa chữ đầu, chữ sau thường (Với, Tất, Liên…); bỏ qua HTOP, KOL
        new_sent = bool(nxt) and ((len(nxt["t"]) > 1 and nxt["t"][0].isupper() and nxt["t"][1:].islower())
                                  or nxt["t"] in ("Ở", "À", "Ừ", "Ồ", "Ờ", "Ơ"))
        if not nxt or full or (len(cur) >= 2 and (end_punct or gap > 0.35 or new_sent)):
            if nxt and not end_punct and gap <= 0.35 and _breaks_compound(cur, words[i + 1:]):
                # lùi điểm ngắt về trước từ ghép (đẩy phần đầu từ ghép xuống dòng sau), nếu dòng còn ≥2 chữ
                k = 1
                while k < len(cur) - 1 and _breaks_compound(cur[:-k], cur[-k:] + words[i + 1:]):
                    k += 1
                if len(cur) - k >= 2 and not _breaks_compound(cur[:-k], cur[-k:] + words[i + 1:]):
                    lines.append(cur[:-k]); cur = cur[-k:]
                    continue
            lines.append(cur); cur = []
    out = []
    for i, ln in enumerate(lines):
        t0 = max(0.0, ln[0]["s"] - 0.03)
        nx = lines[i + 1][0]["s"] - 0.03 if i + 1 < len(lines) else None
        t1 = nx if nx is not None and nx - ln[-1]["e"] < 0.6 else ln[-1]["e"] + 0.25
        out.append(dict(t0=t0, t1=t1, words=ln))
    return out


def text_w(d, s, f, sw=0):
    return d.textlength(s, font=f) + 2 * sw


def render_sub(line, W, H):
    fs = H * CFG["sub_size"]
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    toks = [(re.sub(r"[,.;:…]+$", "", w["t"]).upper(), w.get("hl")) for w in line["words"]]
    while True:
        f = font(fs); sw = max(3, round(fs * 0.09)); sp = d0.textlength(" ", font=f)
        tot = sum(d0.textlength(t, font=f) for t, _ in toks) + sp * (len(toks) - 1)
        if tot <= W * CFG["sub_max_w"] or fs < H * 0.02:
            break
        fs *= 0.94
    pad = sw + 6
    img = Image.new("RGBA", (int(tot + 2 * pad), int(fs * 1.35 + 2 * pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img); x = pad
    for t, hl in toks:
        d.text((x, pad), t, font=f, fill=(YELLOW if hl else WHITE) + (255,), stroke_width=sw, stroke_fill=BLACK + (255,))
        x += d0.textlength(t, font=f) + sp
    return img, (W - img.width) // 2, int(H * CFG["sub_y"] - img.height / 2)


def col(c):
    return YELLOW if (c or "white").lower() in ("yellow", "vang", "vàng") else WHITE


def render_panel(lines, shown, W, H, p=None):
    p = p or {}
    fs = H * CFG["panel_size"] * float(p.get("scale", 1.0))
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    texts = [l["text"].upper() for l in lines]
    while True:
        f = font(fs)
        mw = max(d0.textlength(t, font=f) for t in texts)
        if mw <= W * CFG["panel_max_w"] - 2 * fs or fs < H * 0.016:
            break
        fs *= 0.94
    px, py, lh = int(fs * 0.9), int(fs * 0.65), int(fs * 1.32)
    w, h = int(mw + 2 * px), int(lh * len(lines) + 2 * py - (lh - fs) * 0.4)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(fs * 0.45), fill=(0, 0, 0, CFG["panel_alpha"]))
    for i, l in enumerate(lines[:shown]):
        t = texts[i]
        d.text(((w - d0.textlength(t, font=f)) / 2, py + i * lh), t, font=f, fill=col(l.get("color")) + (255,))
    x = (W - w) // 2 if p.get("x") is None else int(W * float(p["x"]) - w / 2)  # "x": tâm ngang 0–1 (kéo trên trang Editor Huy)
    return img, max(0, min(W - w, x)), int(H * float(p.get("y", CFG["panel_top"])))


def wrap(d0, s, f, maxw):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if d0.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            out.append(cur); cur = w
    return out + [cur] if cur else out


def render_card(p, W, H):
    cs = CFG["card_size"] * float(p.get("scale", 1.0))
    f = font(H * cs); lh = int(H * cs * 1.3)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    top = wrap(d0, p.get("top", "").upper(), f, W * 0.82); bot = wrap(d0, p.get("bottom", "").upper(), f, W * 0.82)
    gap = int(lh * 0.9) if top and bot else 0
    h = lh * (len(top) + len(bot)) + gap + 8
    img = Image.new("RGBA", (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img); y = 0
    for t in top:
        d.text(((W - d0.textlength(t, font=f)) / 2, y), t, font=f, fill=YELLOW + (255,), stroke_width=3, stroke_fill=BLACK + (255,)); y += lh
    if gap:
        d.rectangle([W * 0.2, y + gap // 2 - 1, W * 0.8, y + gap // 2 + 1], fill=WHITE + (200,)); y += gap
    for t in bot:
        d.text(((W - d0.textlength(t, font=f)) / 2, y), t, font=f, fill=WHITE + (255,), stroke_width=3, stroke_fill=BLACK + (255,)); y += lh
    return img, 0, int(H * float(p.get("y", 0.45)) - h / 2)


def render_note(p, W, H):
    f = font(H * CFG["note_size"]); d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    t = p["text"]; w = int(d0.textlength(t, font=f)) + 12
    img = Image.new("RGBA", (w, int(H * CFG["note_size"] * 1.5) + 8), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((6, 4), t, font=f, fill=WHITE + (235,), stroke_width=2, stroke_fill=BLACK + (200,))
    x = int(W * 0.05) if p.get("pos", "tl") == "tl" else W - w - int(W * 0.05)
    return img, x, int(H * 0.055)


def build_layers(words, panels, W, H):
    L = []
    for ln in group_lines(words):
        img, x, y = render_sub(ln, W, H)
        L.append(dict(t0=ln["t0"], t1=ln["t1"], img=img, x=x, y=y, fi=0.05, fo=0.04, slide=0))
    for p in panels:
        ty = p.get("type", "panel")
        if ty == "panel":
            lines = p["lines"]; ats = sorted({float(l.get("at", p["t0"])) for l in lines})
            for k, at in enumerate(ats):
                shown = sum(1 for l in lines if float(l.get("at", p["t0"])) <= at)
                img, x, y = render_panel(lines, shown, W, H, p)
                end = ats[k + 1] if k + 1 < len(ats) else p["t1"]
                L.append(dict(t0=at, t1=end, img=img, x=x, y=y, fi=0.14 if k == 0 else 0.0, fo=0.14 if k + 1 == len(ats) else 0.0, slide=14 if k == 0 else 0))
        elif ty == "card":
            img, x, y = render_card(p, W, H)
            L.append(dict(t0=p["t0"], t1=p["t1"], img=img, x=x, y=y, fi=0.18, fo=0.18, slide=0, dim=CFG["card_dim"]))
        elif ty == "note":
            img, x, y = render_note(p, W, H)
            L.append(dict(t0=p["t0"], t1=p["t1"], img=img, x=x, y=y, fi=0.12, fo=0.12, slide=0))
    for l in L:
        a = np.asarray(l.pop("img"), dtype=np.float32)
        l["rgb"], l["a"] = a[..., :3], a[..., 3:4] / 255.0
    return L


def check(words, panels):
    bad = []
    ps = sorted([p for p in panels if p.get("type", "panel") in ("panel", "card")], key=lambda p: p["t0"])
    for i, p in enumerate(ps):
        name = (p.get("lines") or [{}])[0].get("text") or p.get("top", "")
        mind = 1.5 if p.get("type") == "card" else CFG["panel_min_dur"]
        if p["t1"] - p["t0"] < mind:
            bad.append("'%s' chỉ hiện %.1fs (tối thiểu %.1fs)" % (name, p["t1"] - p["t0"], mind))
        if i and p["t0"] < ps[i - 1]["t1"]:
            bad.append("'%s' chồng thời gian với bảng trước (cùng lúc chỉ 1 bảng)" % name)
        if i and p["t0"] - ps[i - 1]["t0"] < CFG["panel_min_gap"]:
            bad.append("'%s' cách bảng trước %.1fs (tối thiểu %.0fs một bảng)" % (name, p["t0"] - ps[i - 1]["t0"], CFG["panel_min_gap"]))
        if p.get("type", "panel") == "panel" and len(p["lines"]) > 4:
            bad.append("'%s' có %d dòng (tối đa 4)" % (name, len(p["lines"])))
    for p in panels:
        if p.get("type") in ("icon", "sticker", "emoji"):
            bad.append("có mục %s: chuẩn hiển thị không dùng icon/sticker" % p["type"])
    lines = group_lines(words) if words else []
    long_ = [l for l in lines if len(l["words"]) > CFG["sub_max_words"]]
    print("Phụ đề: %d dòng, dài nhất %d từ. Bảng/thẻ: %d." % (len(lines), max([len(l["words"]) for l in lines] or [0]), len(ps)))
    for b in bad:
        print("  [CHƯA] " + b)
    print("KẾT QUẢ hiển thị: " + ("đạt" if not bad and not long_ else "%d lỗi, sửa panels.json" % len(bad)))
    return 1 if bad else 0


def probe(v):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", v],
                       capture_output=True, text=True)
    s = json.loads(r.stdout)["streams"][0]; n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), s["r_frame_rate"]


def compose(fr_, layers, t, full=False):
    """Vẽ các lớp đang hiện tại thời điểm t lên khung hình float32 (H,W,3). full=True: bỏ mờ dần (dùng cho storyboard)."""
    H, W = fr_.shape[:2]
    act = [l for l in layers if l["t0"] <= t < l["t1"]]
    for l in sorted(act, key=lambda q: 0 if q.get("dim") else 1):
        op = 1.0
        if not full:
            if l["fi"] and t - l["t0"] < l["fi"]: op = (t - l["t0"]) / l["fi"]
            if l["fo"] and l["t1"] - t < l["fo"]: op = min(op, (l["t1"] - t) / l["fo"])
        if l.get("dim"):
            fr_ *= (1 - l["dim"] * op)
        y = l["y"] + int(l["slide"] * (1 - op)); x = l["x"]; h, w = l["a"].shape[:2]
        y0, x0 = max(0, y), max(0, x); y1, x1 = min(H, y + h), min(W, x + w)
        if y1 <= y0 or x1 <= x0: continue
        al = l["a"][y0 - y:y1 - y, x0 - x:x1 - x] * op
        reg = fr_[y0:y1, x0:x1]
        reg *= (1 - al); reg += l["rgb"][y0 - y:y1 - y, x0 - x:x1 - x] * al
    return fr_


def render(a, words, panels):
    W, H, fps, fr = probe(a.video)
    L = build_layers(words, panels, W, H)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.video, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fr, "-i", "-", "-i", a.video,
                            "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", a.out],
                           stdin=subprocess.PIPE)
    size = W * H * 3; n = 0
    while True:
        buf = dec.stdout.read(size)
        if len(buf) < size:
            break
        t = n / fps; n += 1
        act = [l for l in L if l["t0"] <= t < l["t1"]]
        if not act:
            enc.stdin.write(buf); continue
        fr_ = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3).astype(np.float32)
        compose(fr_, act, t)
        enc.stdin.write(np.clip(fr_, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()
    if enc.returncode:
        sys.exit("ffmpeg lỗi khi ghi video")
    print("Xong -> %s (%d khung)" % (a.out, n))


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="c", required=True)
    for name in ("render", "check"):
        p = sp.add_parser(name)
        if name == "render":
            p.add_argument("video"); p.add_argument("out")
        p.add_argument("--words"); p.add_argument("--panels"); p.add_argument("--keywords", default="")
    a = ap.parse_args()
    words = load_words(a.words) if a.words else []
    pj = load(a.panels) if a.panels else {}
    panels = pj.get("panels", pj) if isinstance(pj, dict) else pj
    if isinstance(pj, dict) and isinstance(pj.get("style"), dict):  # chỉnh từ trang Editor Huy: vị trí/cỡ phụ đề, bảng
        for k in ("sub_y", "sub_size", "panel_top", "panel_size"):
            if k in pj["style"]:
                CFG[k] = float(pj["style"][k])
    keys = [k for k in a.keywords.split(",") if k.strip()] + (pj.get("keywords", []) if isinstance(pj, dict) else [])
    mark_keywords(words, keys)
    set_compounds(keys)
    rc = check(words, panels or [])
    if a.c == "render":
        render(a, words, panels or [])
    sys.exit(rc if a.c == "check" else 0)


if __name__ == "__main__":
    main()
