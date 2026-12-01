"""Đạo cụ ẢNH THẬT cho kiểu giấy nhăn: tìm ảnh giấy phép tự do trên Wikimedia Commons → tách nền → PNG trong suốt.

  python props.py search WORK/props_raw "laptop computer open" "pile of books" "hourglass sand"
      → mỗi từ khóa 6 ảnh, tải ảnh nhỏ + tờ duyệt WORK/props_raw/_sheet.jpg (nhãn từ-khóa_số). Mở tờ duyệt, chọn ảnh:
        vật rõ, một mình, nền gọn, chụp thật (bỏ SVG icon/ảnh đen trắng/ảnh có người nếu không cần).
  python props.py fetch WORK/props laptop=laptop_0 money="File:1000 United States two-dollar bills in shrink wrap.jpg"
      → tải ~1100px, tách nền (rembg isnet-general-use, SVG/PNG đã trong suốt thì bỏ qua), dọn vụn (giữ khối lớn nhất),
        cắt sát → WORK/props/<tên>.png + ghi nguồn/giấy phép vào WORK/props/CREDITS.txt.
        Giá trị là nhãn từ tờ duyệt (đọc WORK/props_raw/_index.json, tìm cạnh thư mục đích) hoặc tên "File:…" trên Commons.
      --no-clean: giữ mọi mảnh (vật gồm nhiều phần rời).  --keep-bg: không tách nền.
  python props.py sheet WORK/props   → tờ xem các PNG đã tách trên nền giấy (WORK/props/_cut.jpg)

Cần: pip install rembg pillow opencv-python numpy (rembg tự tải model ~180MB lần đầu).
Ảnh CC BY / CC BY-SA bắt buộc ghi tác giả khi đăng → nhắc người dùng dùng CREDITS.txt.
Ảnh có thông tin riêng (email, SĐT, tên người trên màn hình điện thoại…) → vẽ đè trước khi dùng."""
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "MotionGraphicsPropFinder/1.0 (personal video project)"}
API = "https://commons.wikimedia.org/w/api.php?"


def get(url, tries=4):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and k < tries - 1:
                time.sleep(5 * (k + 1)); continue
            raise


def api(**q):
    return json.loads(get(API + urllib.parse.urlencode({"action": "query", "format": "json", **q})))


def lic_of(ii):
    m = ii.get("extmetadata", {})
    artist = re.sub(r"<[^>]+>", "", m.get("Artist", {}).get("value", "")).strip()[:120]
    return m.get("LicenseShortName", {}).get("value", ""), artist


def cmd_search(out, queries):
    import cv2
    import numpy as np
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    idx_f = out / "_index.json"
    idx = json.loads(idx_f.read_text(encoding="utf-8")) if idx_f.exists() else {}
    for q in queries:
        time.sleep(1.5)
        try:
            d = api(generator="search", gsrnamespace=6, gsrsearch=q, gsrlimit=6, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=500)
        except Exception as e:
            print("LỖI", q, e); continue
        pages = sorted((d.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 0))
        key = re.sub(r"\W+", "", q.split()[0].lower()) or "q"
        for k, p in enumerate(pages):
            ii = p["imageinfo"][0]; lic, artist = lic_of(ii)
            tag = f"{key}_{k}"
            idx[tag] = {"title": p["title"], "lic": lic, "thumb": ii["thumburl"]}
            print(f"{tag:14s} | {p['title'][:80]} | {lic}")
    idx_f.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    tiles = []
    for tag, v in idx.items():
        fn = out / f"t_{tag}.jpg"
        if not fn.exists():
            time.sleep(0.5)
            try: fn.write_bytes(get(v["thumb"]))
            except Exception as e: print("LỖI tải", tag, e); continue
        im = cv2.imread(str(fn))
        if im is None: im = np.full((200, 200, 3), 128, np.uint8)
        im = cv2.resize(im, (200, max(1, int(200 * im.shape[0] / im.shape[1]))))
        im = im[:200] if im.shape[0] >= 200 else cv2.copyMakeBorder(im, 0, 200 - im.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(60, 60, 60))
        cv2.putText(im, tag, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)
        tiles.append(im)
    if tiles:
        while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(str(out / "_sheet.jpg"), np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]))
        print("Tờ duyệt →", out / "_sheet.jpg")


def clean_alpha(im):
    import cv2
    import numpy as np
    a = np.array(im); al = a[:, :, 3]
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 140).astype(np.uint8))
    if n > 1:
        keep = cv2.dilate((lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8), np.ones((3, 3), np.uint8))
        a[:, :, 3] = np.where(keep > 0, al, 0)
    from PIL import Image
    return Image.fromarray(a)


def cmd_fetch(out, pairs, clean=True, keep_bg=False):
    from PIL import Image
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    idx = {}
    for f in (out.parent / "props_raw" / "_index.json", out / "_index.json"):
        if f.exists(): idx.update(json.loads(f.read_text(encoding="utf-8")))
    want = {}
    for p in pairs:
        name, _, src = p.partition("=")
        want[name] = idx[src]["title"] if src in idx else (src if src.startswith("File:") else "File:" + src)
    d = api(titles="|".join(want.values()), prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=1100)
    info = {p["title"]: p["imageinfo"][0] for p in d["query"]["pages"].values() if "imageinfo" in p}
    sess = None
    cred = out / "CREDITS.txt"
    lines = cred.read_text(encoding="utf-8").splitlines() if cred.exists() else []
    for name, title in want.items():
        ii = info.get(title.replace("_", " ")) or info.get(title)
        if not ii: print("KHÔNG THẤY", title); continue
        time.sleep(0.8)
        im = Image.open(io.BytesIO(get(ii.get("thumburl") or ii["url"]))).convert("RGBA")
        already = im.getchannel("A").getextrema()[0] < 250
        if not keep_bg and not already:
            from rembg import new_session, remove
            sess = sess or new_session("isnet-general-use")
            im = remove(im, session=sess)
            if clean: im = clean_alpha(im)
        bb = im.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
        if bb: im = im.crop(bb)
        im.save(out / f"{name}.png")
        lic, artist = lic_of(ii)
        lines = [l for l in lines if not l.startswith(f"{name}.png ")]
        lines.append(f"{name}.png — {title} — {artist} — {lic} — {ii.get('descriptionurl', '')}")
        print(f"{name}.png {im.size} · {lic}")
    cred.write_text("\n".join(lines) + "\n", encoding="utf-8")
    cmd_sheet(out)


def cmd_sheet(out):
    from PIL import Image
    out = Path(out); fs = sorted(f for f in out.glob("*.png"))
    if not fs: return
    S = Image.new("RGB", (320 * min(5, len(fs)), 320 * ((len(fs) + 4) // 5)), (0, 0, 0))
    for i, f in enumerate(fs):
        im = Image.open(f).convert("RGBA"); im.thumbnail((300, 300))
        bg = Image.new("RGBA", (320, 320), (232, 232, 230, 255)); bg.alpha_composite(im, ((320 - im.width) // 2, (320 - im.height) // 2))
        S.paste(bg.convert("RGB"), ((i % 5) * 320, (i // 5) * 320))
    S.save(out / "_cut.jpg"); print("Tờ xem →", out / "_cut.jpg", "·", ", ".join(f.stem for f in fs))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("search", "fetch", "sheet"):
        print(__doc__); sys.exit(1)
    if a[0] == "search": cmd_search(a[1], a[2:])
    elif a[0] == "sheet": cmd_sheet(a[1])
    else:
        rest = [x for x in a[2:] if not x.startswith("--")]
        cmd_fetch(a[1], rest, clean="--no-clean" not in a, keep_bg="--keep-bg" in a)
