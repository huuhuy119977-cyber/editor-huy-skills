"""Storyboard CÓ HÌNH cho người dùng duyệt trước khi dựng cả video (bắt buộc trong skill editor-huy).

  python -I storyboard.py make <video> shots.json <out.jpg> [--words words.json --panels panels.json] [--title "..."] [--cols 4]

- Mỗi cảnh = 1 khung hình THẬT lấy từ <video> tại mốc "t" + chú thích bên dưới. Không lấy được hình thì dừng, không xuất storyboard thiếu hình.
- Có --words/--panels: phụ đề và bảng chữ được vẽ thẳng lên khung hình bằng đúng engine hien_thi.py (không cần render video).
  Vì vậy <video> nên là bản đã cắt + trám + zoom (hoặc bản đã cắt nếu chưa làm zoom): hình trong storyboard = hình sẽ ra.
- Đã có video dựng xong lớp chữ thì bỏ --words/--panels để lấy khung y nguyên.

shots.json: {"title":"...", "subtitle":"...", "shots":[
  {"t":1.0, "title":"0–2,5s · HOOK", "loi":"Em 38 tuổi…", "hinh":"đẩy chậm vào 1.14", "bang":"tiêu đề 2 dòng", "phu_de":"“38 TUỔI” vàng", "am":"pop mềm",
   "tram":"(nguồn cảnh trám nếu có)", "ghi_chu":"…"}]}
Trường nào bỏ trống thì không in. Tối đa 16 cảnh mỗi ảnh; nhiều hơn thì chia nhiều ảnh (--part).
"""
import argparse, io, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hien_thi as HT  # noqa: E402

FIELDS = [("loi", "Lời"), ("hinh", "Hình"), ("tram", "Trám"), ("bang", "Bảng trên"), ("phu_de", "Phụ đề"), ("am", "Âm"), ("ghi_chu", "Ghi chú")]
FW, FH, PAD = 405, 720, 24


def fnt(bold, px):
    for p in ((r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"), HT.FONT_CANDS[0]):
        if os.path.exists(p):
            return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def grab(video, t):
    d = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    if not d:
        return None
    return Image.open(io.BytesIO(d)).convert("RGB")


def wrap(d, s, f, maxw):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            out.append(cur); cur = w
    return out + ([cur] if cur else [])


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("make"); p.add_argument("video"); p.add_argument("shots"); p.add_argument("out")
    p.add_argument("--words"); p.add_argument("--panels"); p.add_argument("--title"); p.add_argument("--cols", type=int, default=4)
    a = ap.parse_args()
    sj = HT.load(a.shots); shots = sj.get("shots", sj) if isinstance(sj, dict) else sj
    if not shots:
        sys.exit("shots.json không có cảnh nào")
    if len(shots) > 16:
        sys.exit("Quá 16 cảnh trong một ảnh: chia shots.json thành nhiều phần")
    title = a.title or (sj.get("title") if isinstance(sj, dict) else None) or "Storyboard"
    sub = (sj.get("subtitle") if isinstance(sj, dict) else None) or ""
    layers = None
    if a.words or a.panels:
        W, H, _, _ = HT.probe(a.video)
        words = HT.load_words(a.words) if a.words else []
        pj = HT.load(a.panels) if a.panels else {}
        panels = pj.get("panels", pj) if isinstance(pj, dict) else pj
        HT.mark_keywords(words, pj.get("keywords", []) if isinstance(pj, dict) else [])
        layers = HT.build_layers(words, panels or [], W, H)
    B, R, T, S = fnt(True, 26), fnt(False, 22), fnt(True, 40), fnt(False, 24)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    cells, missing = [], []
    for i, s in enumerate(shots, 1):
        im = grab(a.video, float(s["t"]))
        if im is None:
            missing.append("cảnh %d (t=%s)" % (i, s["t"])); continue
        if layers is not None:
            fr = np.asarray(im, dtype=np.float32).copy()
            HT.compose(fr, layers, float(s["t"]), full=True)
            im = Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8))
        lines = []
        for k, lab in FIELDS:
            if s.get(k):
                lines += wrap(d0, "%s: %s" % (lab, s[k]), R, FW)
        cells.append((im.resize((FW, FH), Image.LANCZOS), "%d. %s" % (i, s.get("title", "t=%ss" % s["t"])), lines))
    if missing:
        sys.exit("KHÔNG xuất storyboard vì thiếu hình: " + ", ".join(missing) + ". Kiểm tra mốc thời gian và file video.")
    cols = min(a.cols, len(cells)); rows = (len(cells) + cols - 1) // cols
    row_txt = []
    for r in range(rows):
        row = cells[r * cols:(r + 1) * cols]
        row_txt.append(52 + 31 * max(len(c[2]) for c in row) + 14 + 28 * (max(len(wrap(d0, c[1], B, FW)) for c in row) - 1))
    head = 150 if sub else 110
    Wd = PAD + cols * (FW + PAD); Hd = head + sum(FH + t + PAD for t in row_txt) + 20
    im = Image.new("RGB", (Wd, Hd), (250, 249, 245)); d = ImageDraw.Draw(im)
    d.text((PAD, 26), title, font=T, fill=(20, 20, 20))
    if sub:
        for k, ln in enumerate(wrap(d0, sub, S, Wd - 2 * PAD)[:2]):
            d.text((PAD, 86 + k * 30), ln, font=S, fill=(90, 90, 90))
    y = head
    for r in range(rows):
        for c, (fr, ttl, lines) in enumerate(cells[r * cols:(r + 1) * cols]):
            x = PAD + c * (FW + PAD)
            im.paste(fr, (x, y)); d.rectangle([x, y, x + FW - 1, y + FH - 1], outline=(200, 200, 200))
            ty = y + FH + 12
            for ln in wrap(d0, ttl, B, FW):
                d.text((x, ty), ln, font=B, fill=(20, 20, 20)); ty += 30
            ty += 8
            for ln in lines:
                d.text((x, ty), ln, font=R, fill=(60, 60, 60)); ty += 31
        y += FH + row_txt[r] + PAD
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    im.save(a.out, quality=90)
    print("Storyboard %d cảnh, đủ %d hình -> %s (%dx%d)" % (len(cells), len(cells), a.out, Wd, Hd))


if __name__ == "__main__":
    main()
