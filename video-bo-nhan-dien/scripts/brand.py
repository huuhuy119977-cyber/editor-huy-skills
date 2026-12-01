#!/usr/bin/env python
"""Bộ nhận diện thương hiệu: dùng đúng tên, màu, font, logo cho mọi video.
  brand.py show [--brand mac-dinh]                  in thông tin thương hiệu
  brand.py logo [--brand mac-dinh] [--force]        tạo logo chữ (vòng tròn + chữ viết tắt) nếu chưa có file logo
  brand.py watermark in out [--pos br] [--opacity 0.7] [--size 0.12]    logo chìm góc video
  brand.py outro in out [--dur 3.5] [--text "..."]   nối thẻ kết (logo + tên + lời kêu gọi theo màu thương hiệu)
  brand.py intro in out [--dur 1.6]                 nối thẻ mở logo ngắn
  brand.py items [--name "Tên|Chức danh"]           xuất items.json (lower third đúng màu thương hiệu) cho video-minh-hoa-bo-cuc
Thương hiệu lưu ở brand\\<tên>.json (sửa file để đổi màu/font/tên). Chỉ dùng tên/logo do người dùng cung cấp.
"""
import argparse, json, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.environ.get("SKILLS_AI") or os.path.dirname(HERE)

def load(name):
    return json.load(open(os.path.join(HERE, "brand", name + ".json"), encoding="utf-8-sig"))

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def abspath(rel): return rel if os.path.isabs(rel) else os.path.join(SK, rel.replace("/", os.sep))

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def probe(v):
    j = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", v]).stdout)
    s = next(x for x in j["streams"] if x["codec_type"] == "video"); n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), float(j["format"]["duration"]), any(x["codec_type"] == "audio" for x in j["streams"])

def font(b, key, size):
    from PIL import ImageFont
    p = abspath(b["fonts"][key])
    return ImageFont.truetype(p if os.path.exists(p) else r"C:\Windows\Fonts\arialbd.ttf", size)

def make_logo(b, path, force=False):
    from PIL import Image, ImageDraw
    if os.path.exists(path) and not force: return path
    S = 512; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([8, 8, S - 8, S - 8], fill=rgb(b["colors"]["primary"]) + (255,))
    d.text((S // 2, S // 2 + 6), b["short"], font=font(b, "bold", 230), fill=rgb(b["colors"]["light"]) + (255,), anchor="mm")
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path); return path

def card(b, W, H, text, path, big=True):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), rgb(b["colors"]["dark"])); d = ImageDraw.Draw(im)
    lg = Image.open(make_logo(b, abspath(b["logo"]))).convert("RGBA"); ls = int(min(W, H) * 0.26); lg = lg.resize((ls, ls))
    im.paste(lg, ((W - ls) // 2, int(H * 0.28)), lg)
    f1 = font(b, "bold", int(W * 0.075)); name = b["name"]; words = name.split(); lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f1) <= W * 0.86 or not cur: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); y = int(H * 0.28) + ls + int(H * 0.03)
    for ln in lines: d.text((W // 2, y), ln, font=f1, fill=rgb(b["colors"]["accent"]), anchor="ma"); y += int(W * 0.09)
    if text:
        f2 = font(b, "regular", int(W * 0.04)); cur, lines = "", []
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f2) <= W * 0.8 or not cur: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur); y += int(H * 0.015)
        for ln in lines: d.text((W // 2, y), ln, font=f2, fill=rgb(b["colors"]["light"]), anchor="ma"); y += int(W * 0.055)
    im.save(path)

def cmd_watermark(b, a):
    W, H, fps, d, hasA = probe(a.src); wm = b.get("watermark", {}); pos = a.pos or wm.get("pos", "br"); op = a.opacity if a.opacity is not None else wm.get("opacity", 0.7)
    sz = int(W * (a.size or wm.get("size", 0.12))); m = int(W * 0.04)
    xy = {"tr": (f"W-w-{m}", f"{m}"), "tl": (f"{m}", f"{m}"), "br": (f"W-w-{m}", f"H-h-{int(H * 0.2) if H > W else m}"), "bl": (f"{m}", f"H-h-{int(H * 0.2) if H > W else m}")}[pos]
    logo = make_logo(b, abspath(b["logo"]))
    fc = f"[1:v]scale={sz}:-1,format=rgba,colorchannelmixer=aa={op}[l];[0:v][l]overlay=x={xy[0]}:y={xy[1]}:shortest=1,format=yuv420p[V]"
    r = run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-loop", "1", "-i", logo, "-filter_complex", fc, "-map", "[V]", "-map", "0:a?", "-c:v", "libx264", "-crf", "18",
             "-c:a", "copy", a.out])
    if r.returncode: sys.exit(r.stderr[-800:])
    print("Xong ->", a.out)

def concat_card(b, a, text, dur, where):
    W, H, fps, d, hasA = probe(a.src); wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True)
    png = os.path.join(wt, "brand_card.png"); card(b, W, H, text, png); fp = round(fps)
    cardv = f"[1:v]fps={fp},scale={W}:{H},setsar=1,format=yuv420p,fade=t=in:st=0:d=0.4,fade=t=out:st={dur - 0.4}:d=0.4[c]"
    mainv = f"[0:v]fps={fp},scale={W}:{H},setsar=1,format=yuv420p[m]"
    if hasA:
        ac = f"anullsrc=r=48000:cl=stereo,atrim=duration={dur}[ca];[0:a]aresample=48000,aformat=channel_layouts=stereo[ma]"
        order = "[c][ca][m][ma]" if where == "intro" else "[m][ma][c][ca]"
        fc = f"{mainv};{cardv};{ac};{order}concat=n=2:v=1:a=1[V][A]"; maps = ["-map", "[V]", "-map", "[A]"]
    else:
        fc = f"{mainv};{cardv};{'[c][m]' if where == 'intro' else '[m][c]'}concat=n=2:v=1:a=0[V]"; maps = ["-map", "[V]"]
    r = run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-loop", "1", "-framerate", str(fp), "-t", str(dur), "-i", png, "-filter_complex", fc] + maps +
            ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", a.out])
    os.remove(png)
    if r.returncode: sys.exit(r.stderr[-800:])
    print(f"Xong -> {a.out} (+{dur}s {where})")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--brand", default="mac-dinh"); sp = ap.add_subparsers(dest="c", required=True)
    sp.add_parser("show"); p = sp.add_parser("logo"); p.add_argument("--force", action="store_true")
    p = sp.add_parser("watermark"); p.add_argument("src"); p.add_argument("out"); p.add_argument("--pos", choices=["tr", "tl", "br", "bl"]); p.add_argument("--opacity", type=float); p.add_argument("--size", type=float)
    p = sp.add_parser("outro"); p.add_argument("src"); p.add_argument("out"); p.add_argument("--dur", type=float); p.add_argument("--text")
    p = sp.add_parser("intro"); p.add_argument("src"); p.add_argument("out"); p.add_argument("--dur", type=float, default=1.6)
    p = sp.add_parser("items"); p.add_argument("--name", default="")
    # --brand có thể đứng sau lệnh con: tách thủ công
    argv = sys.argv[1:]; brand = "mac-dinh"
    if "--brand" in argv: i = argv.index("--brand"); brand = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    a = ap.parse_args(argv); b = load(brand)
    if a.c == "show": print(json.dumps(b, ensure_ascii=False, indent=1))
    elif a.c == "logo": print("Logo ->", make_logo(b, abspath(b["logo"]), a.force))
    elif a.c == "watermark": cmd_watermark(b, a)
    elif a.c == "outro": concat_card(b, a, a.text or b.get("cta", ""), a.dur or b.get("outro", {}).get("dur", 3.5), "outro")
    elif a.c == "intro": concat_card(b, a, b.get("tagline", ""), a.dur, "intro")
    else:
        it = [{"type": "lower", "text": a.name, "t0": 1.0, "t1": 5.0, "color": b["lower_third"]["color"]}] if a.name else []
        print(json.dumps({"items": it}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
