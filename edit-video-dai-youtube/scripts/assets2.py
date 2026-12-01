"""Assets v2 for the long-form workflow: cursor (350%), portrait talking-head frame, CTA card, sketch highlight,
explanatory slide templates, Like+Subscribe motion. Everything via Pillow (no external downloads)."""
import os, math, subprocess, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import assets as A

W, H = 1920, 1080
OUT = A.A
os.makedirs(os.path.join(OUT, "spr"), exist_ok=True)
YEL = (255, 215, 0)
YEL2 = A.YELLOW
BG = (20, 20, 20)
CARD = (34, 34, 34)
f = A.font


# ------------------------------------------------------------------ cursor (Windows-like arrow, scaled 350%)
def cursor_sprite(scale=3.5, path=None):
    """Windows-style arrow (black fill, white outline, soft shadow). Tip hotspot = (pad,pad) inside the sprite."""
    base = [(0, 0), (0, 16), (4, 12.2), (6.8, 18.6), (9.2, 17.6), (6.4, 11.4), (11.4, 11.4)]
    SS = 4
    ow = max(2, int(0.55 * scale * SS))            # outline radius
    pad = int(ow / SS) + 8
    w = int(12 * scale) + pad * 2
    h = int(19 * scale) + pad * 2
    mask = Image.new("L", (w * SS, h * SS), 0)
    pts = [((x * scale + pad) * SS, (y * scale + pad) * SS) for x, y in base]
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    k = 2 * ow + 1
    outline = mask.filter(ImageFilter.MaxFilter(k if k % 2 else k + 1))
    img = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    img.paste((255, 255, 255, 255), (0, 0), outline)
    img.paste((0, 0, 0, 255), (0, 0), mask)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 110), (int(1.5 * SS), int(2.5 * SS)), outline)
    sh = sh.filter(ImageFilter.GaussianBlur(2.5 * SS))
    out = Image.alpha_composite(sh, img).resize((w, h), Image.LANCZOS)
    path = path or os.path.join(OUT, "cursor.png")
    out.save(path)
    return path, pad


# ------------------------------------------------------------------ portrait talking-head frame
CAM_W, CAM_H = 270, 360
CAM_MARGIN = 28
CAM_X, CAM_Y = W - CAM_MARGIN - CAM_W, H - CAM_MARGIN - CAM_H


def portrait_assets():
    r = 22
    m = A.rounded_mask(CAM_W, CAM_H, r)
    m.save(os.path.join(OUT, "mask_cam_portrait.png"))
    pad = 24
    S = (CAM_W + 2 * pad, CAM_H + 2 * pad)
    shadow = Image.new("L", S, 0)
    shadow.paste(m.point(lambda v: int(v * 0.6)), (pad, pad + 6))
    shadow = shadow.filter(ImageFilter.GaussianBlur(9))
    fr = Image.new("RGBA", S, (0, 0, 0, 0))
    fr = Image.composite(Image.new("RGBA", S, (0, 0, 0, 255)), fr, shadow)
    # border (2px, lavender) drawn as ring around the rounded rect
    ring = Image.new("L", S, 0)
    big = A.rounded_mask(CAM_W + 6, CAM_H + 6, r + 3)
    ring.paste(big, (pad - 3, pad - 3))
    inner = Image.new("L", S, 0)
    inner.paste(m, (pad, pad))
    from PIL import ImageChops
    ring = ImageChops.subtract(ring, inner)
    fr.paste(Image.new("RGBA", S, (180, 138, 253, 255)), (0, 0), ring)
    fr.save(os.path.join(OUT, "frame_cam_portrait.png"))
    return pad


# ------------------------------------------------------------------ CTA card (bouncing arrow) + generic pill-style
def cta_card(text, path, size=38):
    fnt = f(size, "ExtraBold")
    parts = A.parse_markup(text, (18, 18, 18))
    parts = [(t, (18, 18, 18)) for t, _ in parts]
    tw = int(A.text_width(parts, fnt))
    ih = int(size * 1.3)
    w, h = tw + 44 + ih + 22, ih + 30
    S = 2
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], 22 * S, fill=YEL2 + (255,))
    # down arrow in a dark circle
    cx, cy, rr = (22 + ih / 2) * S, h * S / 2, ih / 2 * S
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(24, 24, 24, 255))
    a = ih * 0.22 * S
    d.polygon([(cx - a * 1.2, cy - a * 0.5), (cx + a * 1.2, cy - a * 0.5), (cx, cy + a * 1.1)], fill=YEL2 + (255,))
    d.rectangle([cx - a * 0.35, cy - a * 1.3, cx + a * 0.35, cy - a * 0.4], fill=YEL2 + (255,))
    img = img.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    asc = fnt.getmetrics()[0]
    A.draw_parts(d, (22 + ih + 18, (h - asc) // 2 - 5), parts, fnt)
    # soft shadow
    sh = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 150), (20, 26), img.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    sh.alpha_composite(img, (20, 20))
    sh.save(path)
    return sh.size


# ------------------------------------------------------------------ sketch highlight (hand-drawn box + optional label)
def sketch_box(w, h, label=None, path=None, seed=1):
    rnd = random.Random(seed)
    pad = 26
    lab_h = 0
    fnt = f(26, "ExtraBold")
    lw = 0
    if label:
        lw = int(fnt.getlength(label)) + 28
        lab_h = 44
    W2, H2 = max(w, lw) + pad * 2, h + pad * 2 + lab_h
    S = 3
    img = Image.new("RGBA", (W2 * S, H2 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = pad * S, (pad + lab_h) * S, (pad + w) * S, (pad + lab_h + h) * S
    d.rounded_rectangle([x0, y0, x1, y1], 10 * S, fill=(255, 230, 120, 70))

    def wob(p):
        return (p[0] + rnd.uniform(-2.5, 2.5) * S, p[1] + rnd.uniform(-2.5, 2.5) * S)

    def edge(a_, b_, n=14):
        return [wob((a_[0] + (b_[0] - a_[0]) * i / n, a_[1] + (b_[1] - a_[1]) * i / n)) for i in range(n + 1)]
    for rep in range(2):          # two overlapping strokes = hand drawn feel
        o = rep * 3 * S
        pts = (edge((x0 - o / 2, y0 + o), (x1 + o, y0 - o / 2)) + edge((x1 + o, y0 - o / 2), (x1 - o / 2, y1 + o))
               + edge((x1 - o / 2, y1 + o), (x0 - o, y1 - o / 2)) + edge((x0 - o, y1 - o / 2), (x0 - o / 2, y0 + o + 8 * S)))
        d.line(pts, fill=YEL + (255,), width=int((5 - rep) * S), joint="curve")
    if label:
        lx0, ly0 = x1 - lw * S, (pad - 4) * S
        d.rounded_rectangle([lx0, ly0, x1, ly0 + lab_h * S - 6 * S], 10 * S, fill=YEL + (255,))
        d.text(((lx0 + x1) / 2, ly0 + (lab_h * S - 6 * S) / 2), label, font=A.font(26 * S, "ExtraBold"), fill=(20, 20, 20, 255), anchor="mm")
    img = img.resize((W2, H2), Image.LANCZOS)
    path = path or os.path.join(OUT, "spr", f"sketch_{w}x{h}_{abs(hash(label)) % 9999}.png")
    img.save(path)
    return path, (W2, H2), pad, lab_h


# ------------------------------------------------------------------ slide templates (full 1920x1080)
def _title(d, text_markup, y=44, size=68):
    parts = A.parse_markup(text_markup)
    fnt = f(size, "ExtraBold")
    tw = A.text_width(parts, fnt)
    A.draw_parts(d, ((W - tw) / 2, y), parts, fnt)


def _footer(d):
    d.rounded_rectangle([28, 1038, 64, 1064], 6, fill=(200, 30, 30))
    d.polygon([(41, 1044), (41, 1058), (53, 1051)], fill=(255, 255, 255))
    d.text((74, 1051), "EDITOR HUY", font=f(22, "Bold"), fill=(120, 120, 120), anchor="lm")


def _card(d, box, text, sub=None, accent=False, size=34):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 22, fill=CARD, outline=YEL if accent else None, width=3 if accent else 0)
    fnt = f(size, "ExtraBold")
    d.text(((x0 + x1) / 2, (y0 + y1) / 2 - (14 if sub else 0)), text, font=fnt, fill=(244, 240, 232), anchor="mm")
    if sub:
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 26), sub, font=f(22, "Medium"), fill=(150, 150, 150), anchor="mm")


def _dash_curve(d, p0, p1, color=YEL, width=4, dash=14, gap=12, bend=0.0):
    pts = []
    n = 60
    for i in range(n + 1):
        t = i / n
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t + bend * 4 * t * (1 - t)
        pts.append((x, y))
    acc = 0.0
    draw = True
    prev = pts[0]
    for p in pts[1:]:
        seg = math.dist(prev, p)
        acc += seg
        if draw:
            d.line([prev, p], fill=color, width=width)
        if acc >= (dash if draw else gap):
            acc = 0
            draw = not draw
        prev = p


def slide_hub(path, title, left_label, left_items, center, center_sub, right_label, right_items):
    """Hub-and-spoke diagram (like the OpenRouter slide)."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    _title(d, title)
    d.text((154, 156), left_label.upper(), font=f(28, "Bold"), fill=(130, 130, 130))
    d.text((W - 154, 156), right_label.upper(), font=f(28, "Bold"), fill=(130, 130, 130), anchor="ra")
    n = len(left_items)
    top, hh, gp = 240, 100, 18
    cy_c = 512
    hub = (790, 345, 1130, 685)
    ys = []
    for i, t in enumerate(left_items):
        y0 = top + i * (hh + gp)
        _card(d, (154, y0, 572, y0 + hh), t)
        ys.append(y0 + hh / 2)
    for y in ys:
        _dash_curve(d, (578, y), (hub[0] - 6, cy_c), bend=0)
    # hub
    d.rounded_rectangle((hub[0] - 14, hub[1] - 14, hub[2] + 14, hub[3] + 14), 44, fill=(58, 50, 10))
    d.rounded_rectangle(hub, 34, fill=YEL)
    d.text(((hub[0] + hub[2]) / 2, 520), center, font=f(44, "ExtraBold"), fill=(18, 18, 18), anchor="mm")
    d.text(((hub[0] + hub[2]) / 2, 600), center_sub, font=f(26, "Medium"), fill=(40, 40, 40), anchor="mm")
    m = len(right_items)
    rt = 340 if m == 2 else 260
    for i, t in enumerate(right_items):
        y0 = rt + i * 230
        _card(d, (1408, y0, 1834, y0 + 132), t, accent=True)
        _dash_curve(d, (hub[2] + 6, cy_c), (1402, y0 + 66), bend=0)
    _footer(d)
    img.save(path)
    return path


def slide_compare(path, title, left_head, left_items, right_head, right_items):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    _title(d, title)
    for col, (head, items, acc) in enumerate(((left_head, left_items, False), (right_head, right_items, True))):
        x0 = 140 + col * 840
        d.rounded_rectangle((x0, 190, x0 + 800, 960), 30, fill=CARD, outline=YEL if acc else None, width=3 if acc else 0)
        d.text((x0 + 400, 262), head, font=f(48, "ExtraBold"), fill=YEL if acc else (244, 240, 232), anchor="mm")
        for i, t in enumerate(items):
            y = 360 + i * 120
            d.ellipse((x0 + 50, y - 16, x0 + 82, y + 16), fill=YEL if acc else (150, 150, 150))
            d.text((x0 + 110, y), t, font=f(38, "SemiBold"), fill=(244, 240, 232), anchor="lm")
    _footer(d)
    img.save(path)
    return path


def slide_steps(path, title, steps):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    _title(d, title)
    n = len(steps)
    gap = 36
    cw = (W - 200 - gap * (n - 1)) / n
    for i, (head, sub) in enumerate(steps):
        x0 = 100 + i * (cw + gap)
        d.rounded_rectangle((x0, 300, x0 + cw, 760), 28, fill=CARD, outline=YEL if i == n - 1 else None, width=3)
        d.ellipse((x0 + cw / 2 - 42, 340, x0 + cw / 2 + 42, 424), fill=YEL)
        d.text((x0 + cw / 2, 382), str(i + 1), font=f(48, "ExtraBold"), fill=(18, 18, 18), anchor="mm")
        d.text((x0 + cw / 2, 500), head, font=f(36, "ExtraBold"), fill=(244, 240, 232), anchor="mm")
        # wrap sub
        words, line, ly = sub.split(), "", 570
        for wd in words:
            if f(26, "Medium").getlength(line + " " + wd) > cw - 50:
                d.text((x0 + cw / 2, ly), line, font=f(26, "Medium"), fill=(160, 160, 160), anchor="mm")
                line, ly = wd, ly + 36
            else:
                line = (line + " " + wd).strip()
        d.text((x0 + cw / 2, ly), line, font=f(26, "Medium"), fill=(160, 160, 160), anchor="mm")
        if i < n - 1:
            ax = x0 + cw + gap / 2
            d.polygon([(ax - 10, 520), (ax + 10, 540), (ax - 10, 560)], fill=YEL)
    _footer(d)
    img.save(path)
    return path


# ------------------------------------------------------------------ Like + Subscribe motion (RGBA frames -> .mov with alpha)
def _thumb(d, cx, cy, s, color, flip=False):
    # simple thumbs-up glyph: cuff + hand
    k = -1 if flip else 1
    d.rectangle([cx - s * .95, cy - k * s * .1, cx - s * .45, cy + k * s * .9] if not flip else [cx - s * .95, cy - s * .9, cx - s * .45, cy + s * .1], fill=color)
    pts = [(cx - s * .35, cy - k * s * .05), (cx + s * .05, cy - k * s * .95), (cx + s * .45, cy - k * s * .85), (cx + s * .3, cy - k * s * .2),
           (cx + s * 1.0, cy - k * s * .2), (cx + s * 1.05, cy + k * s * .15), (cx + s * .85, cy + k * s * .85), (cx - s * .35, cy + k * s * .85)]
    d.polygon(pts, fill=color)


def _bell(d, cx, cy, s, color, angle=0):
    d.pieslice([cx - s, cy - s * 1.1, cx + s, cy + s * .9], 180, 360, fill=color)
    d.polygon([(cx - s, cy - s * .1), (cx + s, cy - s * .1), (cx + s * 1.25, cy + s * .75), (cx - s * 1.25, cy + s * .75)], fill=color)
    d.ellipse([cx - s * .28, cy + s * .8, cx + s * .28, cy + s * 1.36], fill=color)


def like_sub_frames(outdir, channel="Editor Huy", fps=30, dur=5.2):
    os.makedirs(outdir, exist_ok=True)
    PW, PH = 560, 300
    n = int(dur * fps)
    ease = lambda x: x * x * (3 - 2 * x)
    cur_spr, tip = cursor_sprite(1.7, os.path.join(OUT, "cursor_small.png"))
    cur_img = Image.open(cur_spr)
    like_c = (150, 170)
    sub_c = (385, 170)
    for i in range(n):
        t = i / fps
        S = 2
        img = Image.new("RGBA", (PW * S, PH * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # entrance / exit
        if t < 0.4:
            sc = ease(t / 0.4)
        elif t > dur - 0.45:
            sc = ease(max(0, (dur - t) / 0.45))
        else:
            sc = 1.0
        d.rounded_rectangle([0, 0, PW * S - 1, PH * S - 1], 36 * S, fill=(244, 244, 244, 255))
        # channel row
        d.ellipse([34 * S, 26 * S, 74 * S, 66 * S], fill=(200, 30, 30, 255))
        d.polygon([(48 * S, 36 * S), (48 * S, 56 * S), (64 * S, 46 * S)], fill=(255, 255, 255, 255))
        d.text((90 * S, 46 * S), channel, font=A.font(30 * S, "ExtraBold"), fill=(30, 30, 30, 255), anchor="lm")
        liked = t > 1.35
        subbed = t > 2.55
        # like button
        lp = 0.0
        if liked:
            lp = max(0, 1 - (t - 1.35) / 0.35)
        s_like = 34 * (1 + 0.28 * math.sin(lp * math.pi)) if liked else 34
        _thumb(d, like_c[0] * S, like_c[1] * S, s_like * S, (22, 108, 235, 255) if liked else (40, 40, 40, 255))
        _thumb(d, (like_c[0] + 80) * S, (like_c[1]) * S, 34 * S, (50, 50, 50, 255), flip=True)
        d.rectangle([like_c[0] * S - 62 * S, (like_c[1] + 62) * S, (like_c[0] + 112) * S, (like_c[1] + 68) * S], fill=(22, 108, 235, 255) if liked else (205, 205, 205, 255))
        # subscribe button
        bx0, by0, bx1, by1 = 262 * S, 134 * S, 470 * S, 206 * S
        if not subbed:
            d.rounded_rectangle([bx0, by0, bx1, by1], 14 * S, fill=(230, 40, 50, 255))
            d.text(((bx0 + bx1) / 2, (by0 + by1) / 2), "Subscribe", font=A.font(30 * S, "ExtraBold"), fill=(255, 255, 255, 255), anchor="mm")
        else:
            d.rounded_rectangle([bx0, by0, bx1, by1], 14 * S, fill=(215, 215, 215, 255))
            d.text(((bx0 + bx1) / 2, (by0 + by1) / 2), "Subscribed", font=A.font(27 * S, "ExtraBold"), fill=(60, 60, 60, 255), anchor="mm")
        # bell
        shake = math.sin((t - 2.55) * 28) * 0.25 * max(0, 1 - (t - 2.55) / 0.9) if subbed else 0
        bcx, bcy = 520 * S, 170 * S
        _bell(d, bcx + shake * 30 * S, bcy, 20 * S, (60, 60, 60, 255) if subbed else (130, 130, 130, 255))
        img = img.resize((PW, PH), Image.LANCZOS)
        # cursor path: enter -> like -> subscribe -> exit
        def lerp(a, b, u):
            u = ease(min(1, max(0, u)))
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        start = (PW - 30, PH + 10)
        p = start
        if t < 1.3:
            p = lerp(start, (like_c[0] + 8, like_c[1] + 6), (t - 0.5) / 0.8)
        elif t < 2.5:
            p = lerp((like_c[0] + 8, like_c[1] + 6), (sub_c[0] + 8, sub_c[1] + 4), (t - 1.55) / 0.9)
        else:
            p = lerp((sub_c[0] + 8, sub_c[1] + 4), (PW - 10, PH + 30), (t - 3.4) / 0.9)
        img.alpha_composite(cur_img, (int(p[0] - tip), int(p[1] - tip)))
        # scale in/out about centre on a transparent canvas with margin
        CW, CH = PW + 80, PH + 80
        canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        sh = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 130), (40, 50), Image.new("L", (PW, PH), 255))
        sh = sh.filter(ImageFilter.GaussianBlur(12))
        canvas = Image.alpha_composite(canvas, sh)
        canvas.alpha_composite(img, (40, 40))
        if sc < 0.999:
            nw, nh = max(2, int(CW * sc)), max(2, int(CH * sc))
            canvas = canvas.resize((nw, nh), Image.LANCZOS)
            c2 = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            c2.alpha_composite(canvas, ((CW - nw) // 2, (CH - nh) // 2))
            canvas = c2
        canvas.save(os.path.join(outdir, f"f{i:04d}.png"))
    return n, (CW, CH)


def build_like_sub_mov(path=None):
    path = path or os.path.join(OUT, "likesub.mov")
    d = os.path.join(OUT, "likesub_frames")
    n, size = like_sub_frames(d)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(d, "f%04d.png"), "-c:v", "qtrle", "-pix_fmt", "argb", path], check=True)
    return path, size, n / 30


if __name__ == "__main__":
    print(cursor_sprite())
    print(portrait_assets())
    print(cta_card("Link ở **phần mô tả**", os.path.join(OUT, "spr", "cta_test.png")))
    print(sketch_box(420, 90, "ô đầu tiên: tên + 1–2 câu", os.path.join(OUT, "spr", "sketch_test.png")))
    slide_hub(os.path.join(OUT, "spr", "slide_hub_test.png"), "**OpenRouter** làm trung gian kết nối", "Nhà phát hành AI",
              ["OpenAI", "Anthropic", "Google", "Meta", "Mistral"], "OpenRouter", "một API chung", "App hoặc AI Agent", ["App", "AI Agent"])
    slide_compare(os.path.join(OUT, "spr", "slide_cmp_test.png"), "Chạy trên **máy cá nhân** hay **VPS**?", "Máy cá nhân", ["Cần cấu hình cao", "Dữ liệu kém an toàn", "Không chạy 24/7"], "VPS", ["Không cần máy mạnh", "Dữ liệu tách biệt", "Chạy 24/7"])
    slide_steps(os.path.join(OUT, "spr", "slide_steps_test.png"), "**3 bước** cài đặt", [("Mua VPS", "Chọn gói KVM 2 trên Hostinger"), ("Cài Hermes", "One Click Deploy"), ("Kết nối", "Telegram + Desktop")])
    print(build_like_sub_mov())
