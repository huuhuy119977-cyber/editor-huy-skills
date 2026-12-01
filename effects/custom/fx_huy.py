#!/usr/bin/env python3
"""5 hiệu ứng bổ sung cho Editor Huy (viết 17/11/2026), dựng trên engine claude-video-effects (MIT).
Màu theo chuẩn hiển thị Editor Huy: trắng + vàng #FFD400, không chữ đỏ.

  vertigo       : dolly zoom, người giữ nguyên cỡ, hậu cảnh giãn ra (hoặc co lại)
  paper-cut     : người thành sticker viền trắng trên nền giấy kẻ ô, chữ/số ghép từ các mẩu cắt dán
  phone-mockup  : một chiếc điện thoại nổi cạnh người nói, nội dung hiện từng bước
  ui-world      : khung hình thu vào giao diện chat: thả clip vào ô chat rồi gõ lệnh
  pull-back     : lùi máy, lộ cửa sổ dựng video + danh sách bước đang chạy + % hoàn thành

Chạy qua custom\\fx_vi.py (tự nạp file này). Tuỳ chọn (--opt key=value hoặc khoá trong plan.json):
  vertigo      : zoom=1.35  dir=out|in  dim=0.25
  paper-cut    : text="100%"  paper=#F4F0E6  outline=0.014
  phone-mockup : title="Trợ lý"  text="dòng 1|NHÃN::dòng 2|..."  button="Duyệt"  side=auto|left|right
  ui-world     : app="Claude"  cmd="/editor-huy"  tag="CLIP THÔ"  drop="Thả file vào đây"  text="THẢ CLIP|GỌI SKILL"  at=0.4
  pull-back    : text="Tách lời|Chọn take tốt nhất|Cắt cảnh|Thêm phụ đề|Render"  title="Đang làm"  file="video.mp4"  frames=150
"""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'scripts'))
import fx  # noqa: E402
from fx import (effect, clamp, ease_out, ease_inout, ease_back, text_img, font, comp, place, rrect, shadowed, cached, to_np, tick, rgb)  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

YEL, INK, WHITE = (255, 212, 0), (22, 22, 24), (255, 255, 255)
GREY, SOFT = (120, 120, 126), (236, 234, 228)


def _k(c, e, tin=0.45, tout=0.35):
    return ease_inout(min(c.lt / tin, (e.d - c.lt) / tout))


def _lines(s):
    return [x.strip() for x in str(s).replace('\\n', '|').split('|') if x.strip()]


def _wrap(s, kind, size, maxw):
    f = font(kind, size); out, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: out.append(cur); cur = w
    return out + ([cur] if cur else [])


def _txt(d, xy, s, kind, size, fill):
    d.text(xy, s, font=font(kind, size), fill=tuple(fill) + (255,))


def _solid(c, col):
    return np.broadcast_to(np.float32(col) / 255, (c.H, c.W, 3)).copy()


def _inset(c, bg, rect, k, radius, head_at=0.40):
    """Thu khung hình hiện tại vào hình chữ nhật bo góc `rect` trên nền `bg` (k: 0 = toàn khung, 1 = nằm gọn trong rect)."""
    W, H = c.W, c.H; x1, y1, w1, h1 = rect
    w = max(8, int(W + (w1 - W) * k)); h = max(8, int(H + (h1 - H) * k)); x = int(x1 * k); y = int(y1 * k)
    if w / h <= W / H: ch, cw = H, H * w / h
    else: cw, ch = W, W * h / w
    cw, ch = int(cw), int(ch)
    cx = clamp(c.fx, cw / 2, W - cw / 2); cy = clamp(c.fy + ch * (0.5 - head_at), ch / 2, H - ch / 2)
    sx0, sy0 = int(cx - cw / 2), int(cy - ch / 2)
    small = cv2.resize(np.ascontiguousarray(c.img[sy0:sy0 + ch, sx0:sx0 + cw]), (w, h), interpolation=cv2.INTER_AREA)
    out = c.img * (1 - k) + bg * k
    m = to_np(rrect(w, h, radius * k + 1, (255, 255, 255, 255)))[..., 3:4]
    xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    reg = out[ya:yb, xa:xb]; mm = m[ya - y:yb - y, xa - x:xb - x]
    reg[:] = reg * (1 - mm) + small[ya - y:yb - y, xa - x:xb - x] * mm
    s = w / cw
    c.fx, c.fy, c.fw = x + (c.fx - sx0) * s, y + (c.fy - sy0) * s, c.fw * s
    c.img = out; c.m = np.zeros_like(c.m)
    return x, y, w, h


# ---------------------------------------------------------------- vertigo
@effect('vertigo', 'dolly zoom: you stay the same size while the room behind you stretches away (or rushes in)')
def fx_vertigo(c, e):
    Z = float(e.o.get('zoom', 1.35)); W, H = c.W, c.H
    k = ease_inout(clamp(c.lt / max(0.2, e.d - 0.35))) * clamp((e.d - c.lt) / 0.3)
    if k <= 0.001: return
    m = c.m; r = max(3, int(W * 0.02))
    md = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    md = cv2.GaussianBlur(md, (0, 0), r * 0.6); w = 1 - md
    sw, sh = max(8, W // 8), max(8, H // 8)
    a = cv2.GaussianBlur(cv2.resize(c.img * w[..., None], (sw, sh), interpolation=cv2.INTER_AREA), (0, 0), 9)
    b = cv2.GaussianBlur(cv2.resize(w, (sw, sh), interpolation=cv2.INTER_AREA), (0, 0), 9)
    fill = cv2.resize(a / (b[..., None] + 1e-3), (W, H), interpolation=cv2.INTER_LINEAR)
    bg = c.img * w[..., None] + fill * md[..., None]          # phòng nền đã "xoá" người
    z = 1 + (Z - 1) * k
    if str(e.o.get('dir', 'out')) == 'in': z = 1 / z      # hậu cảnh co lại (mép khung được lấp bằng phản chiếu)
    M = np.float32([[z, 0, c.fx * (1 - z)], [0, z, c.fy * (1 - z)]])
    bgz = cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    dim = float(e.o.get('dim', 0.25)) * k
    yy, xx = np.ogrid[0:H, 0:W]
    vig = np.clip(((xx - c.fx) / (W * 0.8)) ** 2 + ((yy - c.fy) / (H * 0.7)) ** 2, 0, 1).astype(np.float32)
    bgz = bgz * (1 - dim * (0.35 + 0.65 * vig))[..., None]
    c.img = bgz * (1 - m[..., None]) + c.img * m[..., None]


# ---------------------------------------------------------------- paper-cut
def _paper(c, col):
    W, H = c.W, c.H; u = W / 1080
    im = Image.new('RGB', (W, H), col); d = ImageDraw.Draw(im)
    line = tuple(max(0, v - 16) for v in col)
    for x in range(0, W, int(54 * u)): d.line([(x, 0), (x, H)], fill=line, width=1)
    for y in range(0, H, int(54 * u)): d.line([(0, y), (W, y)], fill=line, width=1)
    # dải gạch chéo xám (giấy dán) + mảnh vàng
    for (x0, y0, x1, y1, colr, step) in ((0.05, 0.215, 0.95, 0.275, (70, 74, 70), 13), (0.60, 0.30, 0.93, 0.385, (232, 190, 0), 15)):
        X0, Y0, X1, Y1 = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)
        tile = Image.new('RGB', (X1 - X0, Y1 - Y0), (250, 248, 242)); td = ImageDraw.Draw(tile)
        for sx in range(-tile.height, tile.width, int(step * u)):
            td.line([(sx, 0), (sx + tile.height * 0.45, tile.height)], fill=colr, width=max(2, int(4 * u)))
        im.paste(tile, (X0, Y0))
    return np.asarray(im, np.float32) / 255


def _tile(ch, size, i):
    pal = [(INK, WHITE), (WHITE, INK), (YEL, INK), (INK, WHITE)][i % 4]
    s = int(size); im = Image.new('RGBA', (int(s * 0.86), s), tuple(pal[0]) + (255,))
    t = text_img(ch, s * 0.72, 'bold', pal[1]); im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2))
    ImageDraw.Draw(im).rectangle([0, 0, im.width - 1, im.height - 1], outline=(0, 0, 0, 60), width=2)
    return shadowed(im, 6, 4, 90)


@effect('paper-cut', 'you become a white-outlined sticker on grid paper; a number or word is built from cut-out letter tiles')
def fx_paper_cut(c, e):
    k = _k(c, e, 0.3, 0.25)
    if k <= 0.001: return
    W, H = c.W, c.H
    bg = cached(e, 'bg', lambda: _paper(c, rgb(e.o.get('paper'), (244, 240, 230))))
    m = c.m; r = max(3, int(W * float(e.o.get('outline', 0.014))))
    dil = cv2.dilate((m > 0.45).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    dil = cv2.GaussianBlur(dil, (0, 0), 1.4)
    sh = cv2.GaussianBlur(np.roll(dil, int(r * 1.3), axis=0), (0, 0), r * 1.4) * 0.30
    out = bg * (1 - sh[..., None]); out = out * (1 - dil[..., None]) + dil[..., None]
    out = out * (1 - m[..., None]) + c.img * m[..., None]
    c.img = c.img * (1 - k) + out * k
    word = str(e.o.get('text', '100%'))
    if word:
        size = min(W * 0.17, W * 0.9 / max(1, len(word)) / 0.9)
        tiles = cached(e, 't', lambda: [(_tile(ch, size, i) if ch != ' ' else None) for i, ch in enumerate(word)])
        rnd = random.Random(7); x = W * 0.07; j = 0
        for t in tiles:
            if t is None: x += size * 0.38; continue      # khoảng trắng giữa hai từ
            rot = rnd.uniform(-5, 5); p = ease_back((c.lt - 0.25 - j * 0.08) / 0.22) if c.lt > 0.25 + j * 0.08 else 0
            place(c, t, x + t.width / 2, H * 0.115, scale=p, rot=rot, alpha=k)
            x += size * 0.9; j += 1


# ---------------------------------------------------------------- phone-mockup
def _phone(c, e, shown, with_btn):
    u = c.W / 1080; pw, ph = int(c.W * 0.44), int(c.H * 0.50)
    im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], int(pw * 0.13), fill=(16, 16, 18, 250), outline=(92, 92, 98, 255), width=max(3, int(5 * u)))
    d.rounded_rectangle([pw * 0.36, ph * 0.022, pw * 0.64, ph * 0.042], int(ph * 0.012), fill=(0, 0, 0, 255))
    x = int(pw * 0.09); y = int(ph * 0.085); mw = pw - 2 * x
    d.ellipse([x, y + int(8 * u), x + int(18 * u), y + int(26 * u)], fill=(255, 255, 255, 255))
    _txt(d, (x + int(30 * u), y), str(e.o.get('title', 'Trợ lý')), 'uib', 30 * u, WHITE); y += int(64 * u)
    items = _lines(e.o.get('text', 'Đã tìm ra 1 cách sửa.|ĐỀ XUẤT::Tạm dừng mẫu 3, dồn ngân sách sang mẫu 1'))
    for i, it in enumerate(items[:shown]):
        lab, body = (it.split('::', 1) + [''])[:2] if '::' in it else ('', it)
        ls = _wrap(body, 'ui', 27 * u, mw - int(36 * u)); lh = int(38 * u)
        if i == 0 and not lab:     # dòng trạng thái, không khung
            for ln in _wrap(body, 'ui', 26 * u, mw):
                _txt(d, (x, y), ln, 'ui', 26 * u, (205, 205, 210)); y += lh
            y += int(18 * u); continue
        h = int(26 * u) * 2 + lh * len(ls) + (int(34 * u) if lab else 0)
        d.rounded_rectangle([x, y, x + mw, y + h], int(22 * u), fill=(40, 40, 44, 255))
        yy = y + int(22 * u)
        if lab: _txt(d, (x + int(18 * u), yy), lab.upper(), 'uib', 20 * u, YEL); yy += int(34 * u)
        for ln in ls: _txt(d, (x + int(18 * u), yy), ln, 'uib', 27 * u, WHITE); yy += lh
        y += h + int(16 * u)
    btn = str(e.o.get('button', 'Duyệt'))
    if with_btn and btn:
        bh = int(60 * u); d.rounded_rectangle([x, y, x + mw, y + bh], bh // 2, fill=(255, 255, 255, 255))
        f = font('uib', 27 * u); tw = f.getlength(btn); _txt(d, (x + (mw - tw) / 2, y + int(13 * u)), btn, 'uib', 27 * u, INK)
    return shadowed(im, int(26 * u), int(14 * u), 150)


@effect('phone-mockup', 'a phone floats beside you; its screen fills in step by step like a real app')
def fx_phone_mockup(c, e):
    items = _lines(e.o.get('text', 'Đã tìm ra 1 cách sửa.|ĐỀ XUẤT::Tạm dừng mẫu 3, dồn ngân sách sang mẫu 1'))
    n = len(items); span = max(0.3, e.d * 0.55); t0 = 0.45
    shown = int(clamp((c.lt - t0) / span) * n + 0.999) if c.lt > t0 else 0
    with_btn = c.lt > t0 + span + 0.15
    im = cached(e, ('p', shown, with_btn), lambda: _phone(c, e, shown, with_btn))
    side = str(e.o.get('side', 'auto'))

    def spot():   # chốt vị trí một lần (không chạy theo mặt): bên rộng hơn; không đủ chỗ cạnh mặt thì hạ xuống dưới cằm
        right = (c.fx < c.W / 2) if side == 'auto' else side == 'right'
        pw = c.W * 0.44; ph = c.H * 0.50; edge = c.fx + c.fw * 0.75 if right else c.fx - c.fw * 0.75
        cx = edge + pw / 2 if right else edge - pw / 2
        lim = c.W - pw * 0.42 if right else pw * 0.42
        cy = clamp(c.fy + c.H * 0.04, ph / 2 + c.H * 0.03, c.H * 0.60)
        if (right and cx > lim) or (not right and cx < lim):
            cx = c.W * (0.72 if right else 0.28); cy = min(c.H * 0.70, c.fy + c.fw * 1.05 + ph / 2)
        return right, cx, cy
    right, cx_end, cy = cached(e, 'spot', spot)
    cx0 = c.W * (1.35 if right else -0.35)
    kin = ease_back(c.lt / 0.45); kout = clamp((e.d - c.lt) / 0.25)
    cx = cx0 + (cx_end - cx0) * kin
    place(c, im, cx, cy, rot=(-2.5 if right else 2.5) * (1 - kin), alpha=kout)


# ---------------------------------------------------------------- ui-world
def _thumbs(c, n, size):
    r = c.fw * 1.3; x0, y0 = int(max(0, c.fx - r)), int(max(0, c.fy - r * 1.1)); crop = c.img[y0:int(y0 + 2 * r), x0:int(x0 + 2 * r)]
    base = Image.fromarray((np.clip(crop, 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], size // 7, fill=255); base.putalpha(m)
    return [base] * n


@effect('ui-world', 'the frame shrinks into a chat app: your clip drops into the chat box, then a command is typed')
def fx_ui_world(c, e):
    k = _k(c, e, 0.45, 0.35)
    if k <= 0.001: return
    W, H = c.W, c.H; u = W / 1080
    th = cached(e, 'th', lambda: _thumbs(c, 5, int(96 * u)))          # lấy trước khi khung bị thu nhỏ
    bg = cached(e, 'bg', lambda: _solid(c, (245, 243, 238)))
    x, y, w, h = _inset(c, bg, (int(W * 0.05), int(H * 0.27), int(W * 0.90), int(H * 0.70)), k, 40 * u)
    title = cached(e, 'ti', lambda: text_img(str(e.o.get('app', 'Claude')), 44 * u, 'uib', INK))
    comp(c, title, (W - title.width) / 2, H * 0.028, k)
    bx, by, bw, bh = int(W * 0.05), int(H * 0.085), int(W * 0.90), int(H * 0.155)
    at = float(e.o.get('at', 0.4)) * e.d; B = c.lt >= at; lt2 = c.lt - at
    cmd = str(e.o.get('cmd', '/editor-huy')); nch = int(clamp((lt2 - 0.7) / max(0.3, len(cmd) * 0.06)) * len(cmd)) if B else 0
    nth = int(clamp(lt2 / 0.5) * 5 + 0.999) if B else 0

    def box():
        im = rrect(bw, bh, 30 * u, (255, 255, 255, 255), outline=(224, 220, 212, 255), width=max(2, int(2 * u))); d = ImageDraw.Draw(im)
        if not B:
            pad = int(22 * u); col = (190, 184, 172, 255); dash = int(16 * u)
            for xx in range(pad, bw - pad, dash * 2):
                d.line([(xx, pad), (min(xx + dash, bw - pad), pad)], fill=col, width=3); d.line([(xx, bh - pad), (min(xx + dash, bw - pad), bh - pad)], fill=col, width=3)
            for yy in range(pad, bh - pad, dash * 2):
                d.line([(pad, yy), (pad, min(yy + dash, bh - pad))], fill=col, width=3); d.line([(bw - pad, yy), (bw - pad, min(yy + dash, bh - pad))], fill=col, width=3)
            s = str(e.o.get('drop', 'Thả file vào đây')); f = font('ui', 34 * u)
            _txt(d, ((bw - f.getlength(s)) / 2, bh / 2 - 22 * u), s, 'ui', 34 * u, (140, 120, 100))
        else:
            tx = int(28 * u); ty = int(26 * u)
            for i in range(nth):
                im.alpha_composite(th[i], (tx + i * int(108 * u), ty))
            if nth >= 5:
                tag = str(e.o.get('tag', 'CLIP THÔ')); f = font('uib', 24 * u); tw = int(f.getlength(tag)) + int(30 * u); gx = tx + 5 * int(108 * u) + int(8 * u)
                d.rounded_rectangle([gx, ty + int(28 * u), gx + tw, ty + int(70 * u)], int(10 * u), fill=YEL + (255,))
                _txt(d, (gx + int(15 * u), ty + int(34 * u)), tag, 'uib', 24 * u, INK)
            s = cmd[:nch]; _txt(d, (tx, ty + int(126 * u)), s + ('|' if int(c.lt * 2.5) % 2 == 0 else ''), 'ui', 38 * u, INK)
            r = int(34 * u); cx_, cy_ = bw - int(56 * u), bh - int(56 * u)
            d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=(YEL if nch >= len(cmd) else (225, 222, 215)) + (255,))
            d.line([(cx_, cy_ + r * 0.45), (cx_, cy_ - r * 0.45)], fill=INK + (255,), width=max(3, int(5 * u)))
            d.line([(cx_ - r * 0.38, cy_ - r * 0.08), (cx_, cy_ - r * 0.48), (cx_ + r * 0.38, cy_ - r * 0.08)], fill=INK + (255,), width=max(3, int(5 * u)), joint='curve')
        return im
    comp(c, cached(e, ('bx', B, nth, nch, int(c.lt * 2.5) % 2 if B else 0), box), bx, by, k)
    caps = _lines(e.o.get('text', ''))
    if caps:
        s = caps[min(len(caps) - 1, 1 if B else 0)]
        cap = cached(e, ('cap', s), lambda: text_img(s.upper(), 76 * u, 'bold', WHITE, shadow=8))
        comp(c, cap, x + (w - cap.width) / 2, y + h - cap.height - H * 0.035, k)


# ---------------------------------------------------------------- pull-back
def _pb_bg(c, e, win):
    W, H = c.W, c.H; u = W / 1080; wx, wy, ww, bar, vh, foot = win
    im = Image.new('RGBA', (W, H), (240, 239, 234, 255))
    card = rrect(ww, bar + vh + foot, 26 * u, (255, 255, 255, 255)); d = ImageDraw.Draw(card)
    for i in range(3): d.ellipse([int(22 * u) + i * int(26 * u), bar // 2 - int(8 * u), int(38 * u) + i * int(26 * u), bar // 2 + int(8 * u)], fill=(170, 170, 170, 255))
    _txt(d, (int(112 * u), bar // 2 - int(15 * u)), str(e.o.get('file', 'video.mp4')), 'ui', 24 * u, GREY)
    sh = shadowed(card, int(30 * u), int(16 * u), 70); im.alpha_composite(sh, (wx - (sh.width - ww) // 2, wy - (sh.height - (bar + vh + foot)) // 2))
    return np.asarray(im.convert('RGB'), np.float32) / 255


@effect('pull-back', 'the camera pulls back to reveal an editing window around you, a task list ticking off and a % counter')
def fx_pull_back(c, e):
    k = _k(c, e, 0.55, 0.4)
    if k <= 0.001: return
    W, H = c.W, c.H; u = W / 1080
    win = (int(W * 0.33), int(H * 0.215), int(W * 0.62), int(H * 0.034), int(H * 0.54), int(H * 0.062)); wx, wy, ww, bar, vh, foot = win
    bg = cached(e, 'bg', lambda: _pb_bg(c, e, win))
    _inset(c, bg, (wx, wy + bar, ww, vh), k, 2)
    steps = _lines(e.o.get('text', 'Tách lời|Chọn take tốt nhất|Cắt cảnh|Thêm phụ đề|Render'))
    p = clamp((c.lt - 0.5) / max(0.4, e.d * 0.70)); done = int(p * len(steps) + 1e-6)
    total = int(e.o.get('frames', 150))
    # thanh tiến độ dưới video
    by = wy + bar + vh + int(18 * u); bx = wx + int(22 * u); bw = ww - int(44 * u)
    track = cached(e, 'tr', lambda: rrect(bw, 12 * u, 6 * u, (226, 224, 218, 255))); comp(c, track, bx, by, k)
    if p > 0.01: comp(c, rrect(max(12 * u, bw * p), 12 * u, 6 * u, (245, 184, 0, 255)), bx, by, k)
    lab = cached(e, ('fr', int(p * total)), lambda: text_img('rendering %d / %d' % (int(p * total), total), 22 * u, 'ui', GREY))
    comp(c, lab, bx - int(8 * u), by + int(12 * u), k)

    def panel():
        pw = int(W * 0.44); rh = int(50 * u); ph = int(80 * u) + rh * len(steps) + int(18 * u)
        im = rrect(pw, ph, 22 * u, (255, 255, 255, 255)); d = ImageDraw.Draw(im)
        t = str(e.o.get('title', 'Đang làm')); _txt(d, (int(24 * u), int(22 * u)), t, 'ui', 26 * u, GREY)
        tx = int(24 * u) + int(font('ui', 26 * u).getlength(t)) + int(12 * u)
        d.rounded_rectangle([tx, int(20 * u), tx + int(72 * u), int(56 * u)], int(9 * u), fill=INK + (255,)); _txt(d, (tx + int(13 * u), int(23 * u)), 'edit', 'uib', 24 * u, WHITE)
        for i, s in enumerate(steps):
            y = int(76 * u) + i * rh; r = int(15 * u); cx_, cy_ = int(40 * u), y + rh // 2
            if i < done:
                d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=INK + (255,)); tick(d, cx_ - r * 0.55, cy_ - r * 0.5, r * 1.05, (255, 255, 255, 255), max(3, int(4 * u)))
            else:
                d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], outline=(190, 190, 190, 255), width=max(2, int(3 * u)))
            _txt(d, (int(70 * u), y + int(9 * u)), s, 'uib' if i < done else 'ui', 26 * u, INK if i < done else GREY)
        return shadowed(im, int(22 * u), int(10 * u), 80)
    pn = cached(e, ('pn', done), panel)
    comp(c, pn, W * 0.035, H * 0.47, k * clamp((c.lt - 0.3) / 0.25))
    pct = cached(e, ('pc', int(p * 100)), lambda: text_img('%d%%' % int(p * 100), 150 * u, 'bold', INK))
    comp(c, pct, W * 0.045, H * 0.065, k)
