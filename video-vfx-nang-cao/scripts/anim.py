#!/usr/bin/env python
"""Đồ hoạ chuyển động phủ lên video (một lượt, từng khung): chữ động, kinetic theo từng từ, số đếm, biểu đồ cột, thanh tiến trình, keyframe tuỳ ý, mặt nạ hình, tách người nền trong suốt + bóng.
  anim.py textanim in out --text "..." --t0 1 --t1 4 [--anim pop|slide|typewriter|wave|bounce] [--slot upper] [--style bold]
  anim.py kinetic  in out --words words.json [--group 3] [--style bold] [--slot lower]
  anim.py counter  in out --from 0 --to 1500 --t0 1 --t1 4 [--fmt "{:,.0f}"] [--suffix "+"] [--label "khách hàng"] [--slot center]
  anim.py bars     in out --data "Trước:30,Sau:85" --t0 1 --t1 5 [--title "Doanh thu"] [--slot center]
  anim.py progress in out [--pos bottom|top] [--color "#FFD400"] [--h 10]
  anim.py keyframe in out --layer layer.json --keys keys.json
      layer: {"type":"text","text":"HELLO","style":"bold"} | {"type":"image","file":"a.png","width":0.3}
      keys : [{"t":1,"x":0.5,"y":0.9,"scale":0.4,"rot":0,"alpha":0},{"t":1.5,"x":0.5,"y":0.5,"scale":1,"rot":0,"alpha":1,"ease":"back"}, ...]   (x,y: tỉ lệ khung)
  anim.py mask     base reveal out --shape circle|diamond|wipe --t0 1 --t1 2   cảnh `reveal` lộ ra qua hình mở rộng
  anim.py isolate  in out.webm|out.mov [--shadow] [--mask mask.mp4]   tách người nền trong suốt (RVM): .webm VP9 alpha nhẹ (khuyên dùng), .mov qtrle rất nặng; bóng đổ nếu --shadow
Dùng chữ/font của overlay.py. Tiếng giữ nguyên. Làm việc trên ổ D (TMP/TEMP -> D).
"""
import argparse, json, math, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import cv2, numpy as np
from PIL import Image, ImageDraw
SK = os.environ.get("SKILLS_AI") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(SK, "video-minh-hoa-bo-cuc", "scripts"))
import overlay as ov

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
def probe(v):
    j = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", v]).stdout)
    s = j["streams"][0]; n, d = s["r_frame_rate"].split("/"); return s["width"], s["height"], float(n) / float(d), float(j["format"]["duration"])

# ---------- easing ----------
def clip01(x): return max(0.0, min(1.0, x))
EASE = {"linear": lambda x: x, "out": lambda x: 1 - (1 - x) ** 3, "in": lambda x: x ** 3, "inout": lambda x: 3 * x * x - 2 * x ** 3,
        "back": lambda x: 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2}

# ---------- vẽ lớp RGBA lên khung ----------
def blit(frame, rgba, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if alpha <= 0.003 or scale <= 0.003: return
    h, w = rgba.shape[:2]; sw, sh = max(2, int(w * scale)), max(2, int(h * scale))
    img = cv2.resize(rgba, (sw, sh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    if abs(rot) > 0.01:
        M = cv2.getRotationMatrix2D((sw / 2, sh / 2), rot, 1.0); c, s = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(sh * s + sw * c), int(sh * c + sw * s)
        M[0, 2] += nw / 2 - sw / 2; M[1, 2] += nh / 2 - sh / 2; img = cv2.warpAffine(img, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0)); sw, sh = nw, nh
    x0, y0 = int(cx - sw / 2), int(cy - sh / 2); H, W = frame.shape[:2]
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + sw, W), min(y0 + sh, H)
    if X1 <= X0 or Y1 <= Y0: return
    crop = img[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; a = (crop[:, :, 3:4].astype(np.float32) / 255.0) * alpha
    frame[Y0:Y1, X0:X1] = (crop[:, :, :3] * a + frame[Y0:Y1, X0:X1] * (1 - a)).astype(np.uint8)

def pil_to_bgra(im): return cv2.cvtColor(np.array(im.convert("RGBA")), cv2.COLOR_RGBA2BGRA)

class Layer:
    """Một lớp: render(t) -> (bgra, cx, cy, scale, rot, alpha) hoặc None"""
    def render(self, t, W, H): return None

class TextLayer(Layer):
    def __init__(s, text, t0, t1, anim, slot, style, color=None, size=None):
        s.text, s.t0, s.t1, s.anim, s.slot, s.style, s.color, s.size = text, t0, t1, anim, slot, style, color, size; s.cache = {}
    def img(s, text, W, H):
        k = (text, W)
        if k not in s.cache:
            it = {"type": "text", "text": text, "style": s.style}
            if s.color: it["color"] = s.color
            if s.size: it["size"] = s.size
            s.cache[k] = pil_to_bgra(ov.render_text(it, W, H))
        return s.cache[k]
    def render(s, t, W, H):
        if t < s.t0 or t > s.t1: return None
        cx, cy = ov.slots(W, H)[s.slot]; cx, cy = cx * W, cy * H; u = t - s.t0; out = clip01((s.t1 - t) / 0.25); a = min(1.0, u / 0.12) * out
        text = s.text
        if s.anim == "typewriter":
            n = max(1, int(len(text) * clip01(u / max(0.3, min(1.4, (s.t1 - s.t0) * 0.6))))); text = text[:n]
            return (s.img(text, W, H), cx, cy, 1.0, 0, out) if text.strip() else None
        im = s.img(text, W, H)
        if s.anim == "pop": return (im, cx, cy, EASE["back"](clip01(u / 0.35)), 0, out)
        if s.anim == "slide": return (im, cx, cy + (1 - EASE["out"](clip01(u / 0.3))) * H * 0.06, 1.0, 0, a)
        if s.anim == "bounce": return (im, cx, cy - abs(math.sin(u * 6)) * H * 0.02 * math.exp(-u * 2.5), EASE["back"](clip01(u / 0.3)), 0, out)
        return (im, cx, cy, 1.0, 0, a)

def render_video(src, out, layers_fn, extra_after=None):
    W, H, fps, dur = probe(src); wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True); tmpv = os.path.join(wt, "anim_noaudio.mp4")
    layers = layers_fn(W, H, fps, dur); cap = cv2.VideoCapture(src)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", f"{fps}", "-i", "-", "-c:v", "libx264", "-crf", "17",
                            "-preset", "fast", "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE); i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        t = i / fps
        for L in layers:
            if callable(L): L(fr, t, W, H)
            else:
                r = L.render(t, W, H)
                if r: blit(fr, *r)
        enc.stdin.write(fr.tobytes()); i += 1
    cap.release(); enc.stdin.close(); enc.wait()
    r = run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "copy", "-c:a", "copy", out]); os.remove(tmpv)
    if r.returncode: sys.exit(r.stderr[-500:])
    print("Xong ->", out)

# ---------- các lệnh ----------
def c_textanim(a):
    if a.anim == "wave":
        def lf(W, H, fps, d):
            words = a.text.split(); L = []
            for i, w in enumerate(words): L.append(TextLayer(w, a.t0 + i * 0.09, a.t1, "bounce", "center", a.style))
            # đặt các từ thành hàng ngang: dùng offset theo độ rộng ước lượng
            return [WordRow(words, a.t0, a.t1, a.style, a.slot)]
        render_video(a.src, a.out, lf)
    else:
        render_video(a.src, a.out, lambda W, H, fps, d: [TextLayer(a.text, a.t0, a.t1, a.anim, a.slot, a.style)])

class WordRow(Layer):
    def __init__(s, words, t0, t1, style, slot): s.words, s.t0, s.t1, s.style, s.slot, s.c = words, t0, t1, style, slot, {}
    def render(s, t, W, H): return None
    def __call__(s, frame, t, W, H):
        if t < s.t0 or t > s.t1: return
        ims = []
        for w in s.words:
            if (w, W) not in s.c: s.c[(w, W)] = pil_to_bgra(ov.render_text({"type": "text", "text": w, "style": s.style}, W, H))
            ims.append(s.c[(w, W)])
        gap = int(W * 0.02); tot = sum(i.shape[1] for i in ims) + gap * (len(ims) - 1); scale = min(1.0, W * 0.92 / tot); x = (W - tot * scale) / 2; cy = ov.slots(W, H)[s.slot][1] * H
        out = clip01((s.t1 - t) / 0.25)
        for k, im in enumerate(ims):
            u = t - s.t0 - k * 0.09; w = im.shape[1] * scale
            if u > 0: blit(frame, im, x + w / 2, cy - abs(math.sin(u * 7)) * H * 0.018 * math.exp(-u * 2.2), scale * EASE["back"](clip01(u / 0.3)), 0, out)
            x += w + gap * scale

def c_kinetic(a):
    ws = json.load(open(a.words, encoding="utf-8-sig")); groups, cur = [], []
    for w in ws:
        if cur and (len(cur) >= a.group or w["start"] - cur[-1]["end"] > 0.5 or cur[-1]["text"][-1:] in ".?!,"): groups.append(cur); cur = []
        cur.append(w)
    if cur: groups.append(cur)
    render_video(a.src, a.out, lambda W, H, fps, d: [TextLayer(" ".join(x["text"] for x in g).upper(), g[0]["start"], g[-1]["end"] + 0.15, "pop", a.slot, a.style) for g in groups])

def c_counter(a):
    class Counter(Layer):
        def __init__(s): s.c = {}
        def render(s, t, W, H):
            if t < a.t0 or t > a.t1 + 1.2: return None
            u = clip01((t - a.t0) / max(0.1, a.t1 - a.t0)); v = a.fr + (a.to - a.fr) * EASE["out"](u); txt = a.fmt.format(v) + a.suffix
            k = (txt, W)
            if k not in s.c: s.c[k] = pil_to_bgra(ov.render_text({"type": "text", "text": txt, "style": "bold", "size": int(W * 0.16)}, W, H))
            cx, cy = ov.slots(W, H)[a.slot]; fade = clip01((a.t1 + 1.2 - t) / 0.3); pulse = 1 + 0.08 * math.sin(clip01((t - a.t1) / 0.4) * math.pi) if t > a.t1 else 1.0
            lay = [(s.c[k], cx * W, cy * H, pulse, 0, fade * min(1, (t - a.t0) / 0.2))]
            if a.label:
                lk = (a.label, W)
                if lk not in s.c: s.c[lk] = pil_to_bgra(ov.render_text({"type": "text", "text": a.label, "style": "pill", "size": int(W * 0.05)}, W, H))
                lay.append((s.c[lk], cx * W, cy * H + W * 0.13, 1.0, 0, fade * min(1, (t - a.t0) / 0.2)))
            s.last = lay; return lay[0]
        def extra(s): return getattr(s, "last", [])[1:]
    C = Counter()
    def lf(W, H, fps, d):
        def drawer(fr, t, W2, H2):
            r = C.render(t, W2, H2)
            if r:
                blit(fr, *r)
                for e in C.extra(): blit(fr, *e)
        return [drawer]
    render_video(a.src, a.out, lf)

def c_bars(a):
    items = [(p.split(":")[0], float(p.split(":")[1])) for p in a.data.split(",")]; mx = max(v for _, v in items) or 1
    def lf(W, H, fps, d):
        pw, ph = int(W * 0.8), int(H * 0.28); cache = {}
        def drawer(fr, t, W2, H2):
            if t < a.t0 or t > a.t1 + 0.6: return
            u = clip01((t - a.t0) / 1.0); fade = clip01((a.t1 + 0.6 - t) / 0.4) * clip01((t - a.t0) / 0.2)
            im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=24, fill=(0, 0, 0, 190))
            n = len(items); bw = int(pw / (n * 1.6 + 0.6)); gap = int(bw * 0.6); x = gap; top = int(ph * 0.22 if a.title else ph * 0.1); base = int(ph * 0.82)
            if a.title: d.text((pw // 2, int(ph * 0.1)), a.title, font=ov.font("pill", int(ph * 0.11)), fill=(255, 255, 255), anchor="mm")
            for k, (lab, v) in enumerate(items):
                hh = int((base - top) * (v / mx) * EASE["out"](clip01((u - k * 0.12) / 0.8))); col = (255, 214, 0) if k == len(items) - 1 else (255, 122, 0)
                d.rounded_rectangle([x, base - hh, x + bw, base], radius=10, fill=col)
                d.text((x + bw // 2, base + int(ph * 0.08)), lab, font=ov.font("pill", int(ph * 0.075)), fill=(255, 255, 255), anchor="mm")
                if hh > 8: d.text((x + bw // 2, base - hh - int(ph * 0.05)), f"{v * EASE['out'](clip01((u - k * 0.12) / 0.8)):.0f}", font=ov.font("bold", int(ph * 0.08)), fill=(255, 255, 255), anchor="mm")
                x += bw + gap
            cx, cy = ov.slots(W2, H2)[a.slot]; blit(fr, pil_to_bgra(im), cx * W2, cy * H2, 1.0, 0, fade)
        return [drawer]
    render_video(a.src, a.out, lf)

def c_progress(a):
    col = ov.hex_rgb(a.color)[::-1]
    def lf(W, H, fps, d):
        def drawer(fr, t, W2, H2):
            y = H2 - a.h - int(H2 * 0.012) if a.pos == "bottom" else int(H2 * 0.012)
            cv2.rectangle(fr, (0, y), (int(W2 * clip01(t / d)), y + a.h), col, -1)
        return [drawer]
    render_video(a.src, a.out, lf)

def c_keyframe(a):
    lay = json.load(open(a.layer, encoding="utf-8-sig")); keys = sorted(json.load(open(a.keys, encoding="utf-8-sig")), key=lambda k: k["t"])
    def lf(W, H, fps, d):
        if lay["type"] == "text": im = pil_to_bgra(ov.render_text(lay, W, H))
        else:
            p = Image.open(lay["file"]).convert("RGBA"); w = int(W * lay.get("width", 0.3)); im = pil_to_bgra(p.resize((w, int(p.height * w / p.width))))
        def drawer(fr, t, W2, H2):
            if t < keys[0]["t"] or t > keys[-1]["t"]: return
            for k0, k1 in zip(keys, keys[1:]):
                if k0["t"] <= t <= k1["t"]:
                    u = EASE[k1.get("ease", "inout")](clip01((t - k0["t"]) / max(1e-6, k1["t"] - k0["t"])))
                    g = lambda n, dflt: k0.get(n, dflt) + (k1.get(n, dflt) - k0.get(n, dflt)) * u
                    blit(fr, im, g("x", 0.5) * W2, g("y", 0.5) * H2, g("scale", 1.0), g("rot", 0.0), g("alpha", 1.0)); return
        return [drawer]
    render_video(a.src, a.out, lf)

class CaptionLayer(Layer):
    """Phụ đề karaoke: nhóm vài từ, từ đang nói tô màu nhấn, viền đen cho dễ đọc."""
    def __init__(s, words, style, group, hl, slot, color="#FFFFFF"):
        s.style, s.hl, s.slot, s.color, s.cache, s.groups = style, hl, slot, color, {}, []; cur = []
        for w in words:
            if cur and (len(cur) >= group or w["start"] - cur[-1]["end"] > 0.6 or cur[-1]["text"][-1:] in ".?!"): s.groups.append(cur); cur = []
            cur.append(w)
        if cur: s.groups.append(cur)
    def img(s, gi, ai, W, H):
        k = (gi, ai, W)
        if k in s.cache: return s.cache[k]
        g = s.groups[gi]; size = int(W * 0.062); f = ov.font(s.style, size); d0 = ImageDraw.Draw(Image.new("RGB", (4, 4))); maxw = int(W * 0.88); sw = max(2, int(size * 0.1))
        lines, cur, cw = [], [], 0
        for i, w in enumerate(g):
            t = w["text"].upper() if s.style in ("impact", "anton") else w["text"]; wd = d0.textlength(t + " ", font=f)
            if cur and cw + wd > maxw: lines.append(cur); cur, cw = [], 0
            cur.append((i, t, wd)); cw += wd
        lines.append(cur); lh = int(size * 1.3); im = Image.new("RGBA", (maxw + 2 * sw + 8, lh * len(lines) + 2 * sw + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for r, ln in enumerate(lines):
            x = (im.width - sum(w for _, _, w in ln)) / 2
            for i, t, wd in ln:
                col = ov.hex_rgb(s.hl) if i == ai else ov.hex_rgb(s.color)
                d.text((x, sw + 4 + r * lh), t, font=f, fill=col + (255,), stroke_width=sw, stroke_fill=(0, 0, 0, 255)); x += wd
        s.cache[k] = pil_to_bgra(im); return s.cache[k]
    def render(s, t, W, H):
        for gi, g in enumerate(s.groups):
            if g[0]["start"] - 0.05 <= t <= g[-1]["end"] + 0.12:
                ai = 0
                for i, w in enumerate(g):
                    if w["start"] <= t: ai = i
                cx, cy = ov.slots(W, H)[s.slot]; return (s.img(gi, ai, W, H), cx * W, cy * H, 1.0, 0, 1.0)
        return None

def c_caption(a):
    ws = json.load(open(a.words, encoding="utf-8-sig"))
    render_video(a.src, a.out, lambda W, H, fps, d: [CaptionLayer(ws, a.style, a.group, a.hl, a.slot)])

def c_mask(a):
    W, H, fps, d = probe(a.base); t0, t1 = a.t0, a.t1; R = f"min(1,max(0,(T-{t0})/{t1 - t0}))"
    if a.shape == "circle": ge = f"if(lt(hypot(X-{W}/2,Y-{H}/2),{R}*hypot({W},{H})/2),255,0)"
    elif a.shape == "diamond": ge = f"if(lt(abs(X-{W}/2)/{W}+abs(Y-{H}/2)/{H},{R}*0.5*1.02),255,0)"
    else: ge = f"if(lt(X,{R}*{W}),255,0)"
    fc = (f"color=c=black:s={W}x{H}:r={fps:.3f}:d={d},geq=lum='{ge}',format=gray[m];[1:v]scale={W}:{H},fps={fps:.3f},format=rgba[r];[r][m]alphamerge[ra];"
          f"[0:v]fps={fps:.3f},format=rgba[b];[b][ra]overlay=shortest=1,format=yuv420p[V]")
    r = run(["ffmpeg", "-v", "error", "-y", "-i", a.base, "-i", a.reveal, "-filter_complex", fc, "-map", "[V]", "-map", "0:a?", "-c:v", "libx264", "-crf", "18", "-c:a", "copy", a.out])
    if r.returncode: sys.exit(r.stderr[-800:])
    print("Xong ->", a.out)

def c_isolate(a):
    W, H, fps, d = probe(a.src); wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True); mask = a.mask
    if not mask:
        mask = os.path.join(wt, "isolate_mask.mp4"); m = os.path.join(SK, "edit-video-toan-dien", "scripts", "text3d", "matte.py"); print("Tách người (RVM, CPU, chậm)...", flush=True)
        subprocess.run([sys.executable, "-I", m, a.src, "-o", mask], capture_output=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if not os.path.exists(mask) or os.path.getsize(mask) == 0: sys.exit("matte lỗi")
    if a.shadow:
        fc = (f"[1:v]scale={W}:{H},format=gray,split=2[m1][m2];[0:v]format=rgba[c];[c][m1]alphamerge[p];"
              f"[m2]gblur=sigma=14,lut=y='val*0.55',pad={W}:{H}:{int(W * 0.015)}:{int(H * 0.012)}:black,crop={W}:{H}:0:0,format=gray[sm];"
              f"color=c=black:s={W}x{H}:r={fps:.3f},format=rgba[blk];[blk][sm]alphamerge[sh];"
              f"color=c=black@0:s={W}x{H}:r={fps:.3f},format=rgba[cv];[cv][sh]overlay=shortest=1[a1];[a1][p]overlay=shortest=1,format=rgba[V]")
    else:
        fc = f"[1:v]scale={W}:{H},format=gray[m];[0:v]format=rgba[c];[c][m]alphamerge,format=rgba[V]"
    webm = a.out.lower().endswith(".webm")  # .webm: VP9 có alpha, nhẹ hơn nhiều (.mov qtrle ~30 MB/giây)
    codec = ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "2M", "-auto-alt-ref", "0", "-c:a", "libopus"] if webm else ["-c:v", "qtrle", "-c:a", "aac"]
    r = run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-i", mask, "-filter_complex", fc, "-map", "[V]", "-map", "0:a?"] + codec + [a.out])
    if r.returncode: sys.exit(r.stderr[-800:])
    print("Xong ->", a.out, "(mov có kênh alpha: dùng chồng lên nền bằng overlay/CapCut/Premiere)")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
    def P(n, args, kw):
        p = sp.add_parser(n)
        for x in args: p.add_argument(x)
        for k, v in kw.items(): p.add_argument("--" + k.replace("_", "-"), **v)
    slot = {"slot": dict(default="upper")}
    P("textanim", ["src", "out"], {"text": dict(required=True), "t0": dict(type=float, required=True), "t1": dict(type=float, required=True), "anim": dict(default="pop", choices=["pop", "slide", "typewriter", "wave", "bounce"]), "slot": dict(default="upper"), "style": dict(default="bold")})
    P("kinetic", ["src", "out"], {"words": dict(required=True), "group": dict(type=int, default=3), "style": dict(default="bold"), "slot": dict(default="lower")})
    P("counter", ["src", "out"], {"fr": dict(type=float, default=0, dest="fr"), "to": dict(type=float, required=True), "t0": dict(type=float, required=True), "t1": dict(type=float, required=True), "fmt": dict(default="{:,.0f}"), "suffix": dict(default=""), "label": dict(default=""), "slot": dict(default="center")})
    P("bars", ["src", "out"], {"data": dict(required=True), "t0": dict(type=float, required=True), "t1": dict(type=float, required=True), "title": dict(default=""), "slot": dict(default="center")})
    P("caption", ["src", "out"], {"words": dict(required=True), "group": dict(type=int, default=4), "style": dict(default="bold"), "hl": dict(default="#FFD400"), "slot": dict(default="lower")})
    P("progress", ["src", "out"], {"pos": dict(default="bottom", choices=["bottom", "top"]), "color": dict(default="#FFD400"), "h": dict(type=int, default=10)})
    P("keyframe", ["src", "out"], {"layer": dict(required=True), "keys": dict(required=True)})
    P("mask", ["base", "reveal", "out"], {"shape": dict(default="circle", choices=["circle", "diamond", "wipe"]), "t0": dict(type=float, default=1), "t1": dict(type=float, default=2)})
    P("isolate", ["src", "out"], {"shadow": dict(action="store_true"), "mask": dict()})
    argv = sys.argv[1:]
    if "--from" in argv: argv[argv.index("--from")] = "--fr"   # 'from' là từ khoá Python
    a = ap.parse_args(argv); globals()["c_" + a.c](a)

if __name__ == "__main__":
    main()
