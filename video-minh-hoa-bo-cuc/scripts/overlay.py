#!/usr/bin/env python
"""Minh hoạ (text / icon / ảnh) + tự sắp xếp bố cục (né mặt, né nhau) -> phủ lên video.
  overlay.py render <video> <items.json> <out.mp4> [--faces faces.json]
  overlay.py layout <video> <items.json>           chỉ in vị trí đã xếp (không render)
items.json: {"items":[
  {"type":"text","text":"TỐC ĐỘ x10","t0":3,"t1":6,"slot":"auto","style":"pill|bold|serif","color":"#FFD400"},
  {"type":"icon","name":"rocket" | "emoji":"🚀","t0":3,"t1":6},
  {"type":"image","file":"a.jpg","t0":8,"t1":12,"slot":"card"} ]}
slot: auto (mặc định) | top | upper | chest | lower | left | right | center | full(ảnh)
Ghi chú: video 9:16 hay 16:9 tự đổi vùng an toàn; phần phụ đề đáy được chừa.
"""
import argparse, json, os, subprocess, sys, tempfile
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import cv2
from PIL import Image, ImageDraw, ImageFont

SK = os.path.join(os.path.expanduser("~"), ".claude", "skills", "edit-video-cao-cap", "fonts")
FONT_LIB = os.environ.get("FONT_LIB", r"D:\EDIT VIDEO CLAUDE\TU-LIEU\FONT")  # thư viện font của người dùng (tiếng Việt đủ dấu; xem fonts.json)
# style -> danh sách ưu tiên (tệp trong FONT_LIB, rồi font Inter/Playfair đi kèm skill). Thêm style mới tại đây.
FONTS = {"bold": ["montserrat/Montserrat-Black.otf", "Inter-Black.ttf"], "pill": ["montserrat/Montserrat-ExtraBold.ttf", "montserrat/Montserrat-ExtraBold.otf", "Inter-ExtraBold.ttf"],
         "serif": ["PlayfairDisplay-Italic.ttf"], "impact": ["Anton-Regular.ttf"], "anton": ["Anton-Regular.ttf"], "gilroy": ["montserrat/Montserrat-Black.otf"],
         "gilroy-bold": ["montserrat/Montserrat-ExtraBold.otf"], "poppins": ["DesignerVN-Poppins/DesignerVN-Poppins-ExtraBold.ttf"], "roboto": ["ROBOTO/Roboto-Black.ttf"],
         "regular": ["ROBOTO/Roboto-Medium.ttf", "Inter-SemiBold.ttf"],
         "sf-black": ["ROBOTO/Roboto-Black.ttf"], "sf-bold": ["ROBOTO/Roboto-Bold.ttf"], "sf-semibold": ["ROBOTO/Roboto-Medium.ttf"],
         "sf-medium": ["ROBOTO/Roboto-Medium.ttf"], "sf-regular": ["ROBOTO/Roboto-Regular.ttf"], "sf-light": ["ROBOTO/Roboto-Light.ttf"],
         "sf-bold-italic": ["ROBOTO/Roboto-BoldItalic.ttf"], "sf-rounded": ["montserrat/Montserrat-ExtraBold.otf"],
         "whispers": ["PlayfairDisplay-Italic.ttf"], "sunday": ["PlayfairDisplay-Italic.ttf"]}
ICONS = {"rocket": "🚀", "fire": "🔥", "star": "⭐", "check": "✅", "cross": "❌", "warning": "⚠️", "idea": "💡", "money": "💰",
         "chart": "📈", "down": "📉", "heart": "❤️", "like": "👍", "free": "🆓", "ai": "🤖", "video": "🎬", "gift": "🎁",
         "clock": "⏰", "target": "🎯", "search": "🔍", "lock": "🔒", "mic": "🎤", "phone": "📱", "pc": "💻", "gear": "⚙️",
         "question": "❓", "wow": "😲", "up": "⬆️", "share": "🔗", "bell": "🔔", "book": "📚", "magic": "✨", "time": "⏱️"}

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def probe(v):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
             "-of", "json", v])
    j = json.loads(r.stdout); s = j["streams"][0]; n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), float(j["format"]["duration"])

def font_path(style):
    """Đường dẫn font cho style: thử thư viện font người dùng, rồi font kèm skill, cuối cùng Arial Bold. Style là đường dẫn trực tiếp tới .ttf/.otf cũng được."""
    if style and style.lower().endswith((".ttf", ".otf")) and os.path.exists(style): return style
    for cand in FONTS.get(style, FONTS["bold"]):
        for base in (FONT_LIB, SK):
            p = os.path.join(base, cand.replace("/", os.sep))
            if os.path.exists(p): return p
    return r"C:\Windows\Fonts\arialbd.ttf"

def font(style, size):
    return ImageFont.truetype(font_path(style), size)

def hex_rgb(c):
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

# ---------- vẽ từng mục thành PNG ----------
def render_text(it, W, H):
    style = it.get("style", "pill")
    size = it.get("size") or int(W * (0.075 if W < H else 0.045))
    f = font(style, size)
    maxw = int(W * 0.86)
    words, lines, cur = it["text"].split(), [], ""
    probe_img = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    for w in words:
        t = (cur + " " + w).strip()
        if probe_img.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    lh = int(size * 1.2)
    tw = int(max(probe_img.textlength(l, font=f) for l in lines))
    pad = int(size * 0.35)
    img = Image.new("RGBA", (tw + 2 * pad + 12, lh * len(lines) + 2 * pad + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    color = hex_rgb(it.get("color", "#FFD400" if style != "serif" else "#FFFFFF"))
    if style == "pill":
        d.rounded_rectangle([6, 6, img.width - 6, img.height - 6], radius=int(size * 0.4), fill=(0, 0, 0, 190))
    for i, l in enumerate(lines):
        x = 6 + pad + (tw - d.textlength(l, font=f)) / 2
        y = 6 + pad + i * lh
        if style != "pill":  # bóng đổ cứng cho dễ đọc trên mọi nền
            d.text((x + 4, y + 5), l, font=f, fill=(0, 0, 0, 255))
        d.text((x, y), l, font=f, fill=color + (255,))
    return img

def render_icon(it, W, H):
    emo = it.get("emoji") or ICONS.get(it.get("name", ""), "✨")
    size = it.get("size") or int(min(W, H) * 0.13)
    path = r"C:\Windows\Fonts\seguiemj.ttf"
    f = ImageFont.truetype(path, size)
    img = Image.new("RGBA", (int(size * 1.5), int(size * 1.5)), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((int(size * 0.1), int(size * 0.05)), emo, font=f, embedded_color=True)
    return img.crop(img.getbbox() or (0, 0, 10, 10))

def render_image(it, W, H):
    im = Image.open(it["file"]).convert("RGBA")
    if it.get("slot") == "full":
        tw, th = W, H
        r = max(tw / im.width, th / im.height)
        im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
        l, t = (im.width - tw) // 2, (im.height - th) // 2
        return im.crop((l, t, l + tw, t + th))
    tw = int(W * (0.62 if W < H else 0.36))
    im = im.resize((tw, int(im.height * tw / im.width)))
    if im.height > H * 0.34:
        im = im.crop((0, 0, im.width, int(H * 0.34)))
    bw = 8
    out = Image.new("RGBA", (im.width + 2 * bw, im.height + 2 * bw), (255, 255, 255, 255))
    out.paste(im, (bw, bw))
    mask = Image.new("L", out.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, out.width - 1, out.height - 1], radius=int(tw * 0.05), fill=255)
    out.putalpha(mask)
    return out

def render_lower(it, W, H):
    """Thanh tên + chức danh: text = "Tên|Chức danh"; vạch màu bên trái."""
    name, _, role = it["text"].partition("|")
    accent = hex_rgb(it.get("color", "#FFD400"))
    fs = it.get("size") or int(W * 0.06)
    fn, fr = font("bold", fs), font("pill", int(fs * 0.62))
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    tw = int(max(d0.textlength(name, font=fn), d0.textlength(role, font=fr) if role else 0))
    pad = int(fs * 0.4)
    img = Image.new("RGBA", (tw + 3 * pad + 10, int(fs * 1.2 + (fs * 0.8 if role else 0)) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=int(fs * 0.25), fill=(0, 0, 0, 200))
    d.rectangle([0, 0, 10, img.height - 1], fill=accent + (255,))
    d.text((pad + 10, pad), name, font=fn, fill=(255, 255, 255, 255))
    if role:
        d.text((pad + 10, pad + int(fs * 1.2)), role, font=fr, fill=accent + (255,))
    return img

def render_arrow(it, W, H):
    """Mũi tên chỉ: dir = down|up|left|right (hướng mũi tên chỉ tới)."""
    s = it.get("size") or int(min(W, H) * 0.16)
    col = hex_rgb(it.get("color", "#FF3B30")) + (255,)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    m, t = s * 0.1, s * 0.16
    pts = [(s / 2 - t, m), (s / 2 + t, m), (s / 2 + t, s * 0.5), (s * 0.85, s * 0.5), (s / 2, s - m), (s * 0.15, s * 0.5), (s / 2 - t, s * 0.5)]
    d.polygon(pts, fill=col, outline=(0, 0, 0, 255))
    rot = {"down": 0, "left": -90, "up": 180, "right": 90}[it.get("dir", "down")]
    return img.rotate(rot, expand=True)

# ---------- bố cục ----------
def slots(W, H):
    """Slot = (cx, cy) tâm theo tỉ lệ khung. Chừa đáy 20% cho phụ đề (9:16) / 14% (16:9)."""
    if W < H:
        return {"top": (0.5, 0.17), "upper": (0.5, 0.27), "chest": (0.5, 0.64), "lower": (0.5, 0.74), "center": (0.5, 0.45),
                "left": (0.27, 0.40), "right": (0.73, 0.40), "tr": (0.84, 0.07), "tl": (0.16, 0.07)}
    return {"top": (0.5, 0.12), "upper": (0.5, 0.25), "chest": (0.5, 0.62), "lower": (0.5, 0.74), "center": (0.5, 0.45),
            "left": (0.22, 0.42), "right": (0.78, 0.42), "tr": (0.9, 0.1), "tl": (0.1, 0.1)}

PREF = {"text": ["top", "upper", "lower", "chest"], "icon": ["tr", "tl", "right", "left", "upper"], "image": ["upper", "center", "lower"],
        "lower": ["lower", "chest"], "arrow": ["right", "left", "center"]}

def detect_faces(video, times):
    """Hộp mặt lớn nhất (tỉ lệ 0-1) tại mỗi thời điểm; None nếu không thấy."""
    cap = cv2.VideoCapture(video)
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    out = {}
    for t in times:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        if not ok:
            out[t] = None; continue
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        fs = cas.detectMultiScale(g, 1.1, 5, minSize=(g.shape[1] // 10, g.shape[1] // 10))
        if len(fs) == 0:
            out[t] = None; continue
        x, y, w, h = max(fs, key=lambda r: r[2] * r[3])
        hh, ww = g.shape
        out[t] = (x / ww, y / hh, (x + w) / ww, (y + h) / hh)
    cap.release()
    return out

def overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

def layout(items, imgs, W, H, faces):
    S = slots(W, H)
    placed = []  # (t0,t1,box)
    for it, im in zip(items, imgs):
        w, h = im.width / W, im.height / H
        if it.get("slot") == "full":
            it["_xy"] = (0, 0); placed.append((it["t0"], it["t1"], (0, 0, 1, 1))); continue
        mid = round((it["t0"] + it["t1"]) / 2, 1)
        face = faces.get(mid)
        if face:  # nới hộp mặt cho dễ tránh (cả đầu + tóc)
            fw, fh = face[2] - face[0], face[3] - face[1]
            face = (face[0] - fw * 0.3, face[1] - fh * 0.5, face[2] + fw * 0.3, face[3] + fh * 0.2)
        order = [it["slot"]] if it.get("slot") not in (None, "auto") else PREF[it["type"]]
        order = order + [s for s in S if s not in order]  # dự phòng: thử mọi slot
        best = None
        for sn in order:
            cx, cy = S[sn]
            box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
            box = (max(0.02, min(box[0], 0.98 - w)), max(0.03, min(box[1], 0.80 - h)), 0, 0)
            box = (box[0], box[1], box[0] + w, box[1] + h)
            if face and overlap(box, face) and not it.get("force"):  # "force": true = giữ đúng slot dù đè mặt (khi người nói đứng cao trong khung)
                continue
            if any(overlap(box, p[2]) and not (p[1] <= it["t0"] or it["t1"] <= p[0]) for p in placed):
                continue
            best = (sn, box); break
        if not best:  # không chỗ nào sạch -> chọn slot đầu, báo cảnh báo
            sn = order[0]; cx, cy = S[sn]
            best = (sn, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
            print(f"  ⚠ '{it.get('text') or it.get('name') or it.get('file')}' không có chỗ sạch, đặt tạm ở {sn}")
        it["_slot"] = best[0]; it["_xy"] = (int(best[1][0] * W), int(best[1][1] * H))
        placed.append((it["t0"], it["t1"], best[1]))

def prepare(video, items_json, faces_json):
    W, H, fps, dur = probe(video)
    items = json.load(open(items_json, encoding="utf-8-sig"))
    items = items.get("items", items)
    imgs = []
    for it in items:
        it["t1"] = min(it["t1"], dur)
        imgs.append({"text": render_text, "icon": render_icon, "image": render_image, "lower": render_lower, "arrow": render_arrow}[it["type"]](it, W, H))
    faces = {}
    if faces_json and os.path.exists(faces_json):
        faces = {float(k): v for k, v in json.load(open(faces_json)).items()}
    else:
        faces = detect_faces(video, sorted({round((i["t0"] + i["t1"]) / 2, 1) for i in items}))
    layout(items, imgs, W, H, faces)
    return W, H, fps, items, imgs

def cmd_render(video, items_json, out, faces_json=None):
    W, H, fps, items, imgs = prepare(video, items_json, faces_json)
    wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True)  # file tạm nằm trên ổ D, không dùng ổ C
    tmp = tempfile.mkdtemp(prefix="ovl_", dir=wt)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", video]
    fc, last = [], "[0:v]"
    for k, (it, im) in enumerate(zip(items, imgs), 1):
        p = os.path.join(tmp, f"o{k}.png"); im.save(p)
        d = round(it["t1"] - it["t0"], 3)
        cmd += ["-loop", "1", "-framerate", str(round(fps)), "-t", str(d), "-i", p]
        fade = min(0.25, d / 3)
        fc.append(f"[{k}:v]format=rgba,fade=t=in:st=0:d={fade}:alpha=1,fade=t=out:st={round(d - fade, 3)}:d={fade}:alpha=1,"
                  f"setpts=PTS-STARTPTS+{it['t0']}/TB[p{k}]")
        x, y = it["_xy"]
        slide = 0 if it.get("slot") == "full" else int(H * 0.025)
        fc.append(f"{last}[p{k}]overlay=x={x}:y='{y}+{slide}*(1-clip((t-{it['t0']})/0.25,0,1))':"
                  f"enable='between(t,{it['t0']},{it['t1']})':eof_action=pass[o{k}]")
        last = f"[o{k}]"
    cmd += ["-filter_complex", ";".join(fc), "-map", last, "-map", "0:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "copy", out]
    r = run(cmd)
    import shutil; shutil.rmtree(tmp, ignore_errors=True)  # dọn PNG tạm
    if r.returncode:
        sys.exit("ffmpeg lỗi:\n" + r.stderr[-1800:])
    print("Xong ->", out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("render"); p.add_argument("video"); p.add_argument("items"); p.add_argument("out"); p.add_argument("--faces")
    p = sp.add_parser("layout"); p.add_argument("video"); p.add_argument("items"); p.add_argument("--faces")
    a = ap.parse_args()
    if a.c == "render":
        cmd_render(a.video, a.items, a.out, a.faces)
    else:
        _, _, _, items, _ = prepare(a.video, a.items, a.faces)
        for it in items:
            print(f"{it['t0']:6.2f}-{it['t1']:6.2f} {it['type']:5s} -> {it.get('_slot', 'full'):7s} {it['_xy']}  {it.get('text') or it.get('name') or it.get('file', '')}")

if __name__ == "__main__":
    main()
