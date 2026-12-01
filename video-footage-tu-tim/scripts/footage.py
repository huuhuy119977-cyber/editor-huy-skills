#!/usr/bin/env python
"""Footage: lập thư viện, tự tìm, khớp với cảnh, chèn vào video.
  index  <thư_mục>                         -> <thư_mục>/library.json (ảnh/video có sẵn)
  search "<từ khoá EN>" --out DIR [--kind image|video] [--n 3]
  fetch  needs.json --out DIR              -> tải hàng loạt theo danh sách cần (xem SKILL.md)
  match  scenes.json library.json [--out inserts.json]   (khớp theo từ khoá)
  insert <video> inserts.json <out.mp4>    -> chèn B-roll đè hình, giữ nguyên tiếng gốc
Nguồn tự tìm: Wikimedia Commons (giấy phép tự do, không cần khoá); Pexels/Pixabay nếu có biến môi trường
PEXELS_API_KEY / PIXABAY_API_KEY. Mỗi file tải về có <tên>.json ghi nguồn + giấy phép.
"""
import argparse, json, os, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "VideoFootageSkill/1.0 (local tool)"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
VID_EXT = {".mp4", ".mov", ".mkv", ".webm"}

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

def http_json(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def download(url, path, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", norm(s))[:40].strip("-") or "x"

# ---------- tìm kiếm ----------
def search_commons(q, kind, n):
    ftype = "bitmap" if kind == "image" else "video"
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6"
           f"&gsrlimit={n * 4}&gsrsearch={urllib.parse.quote(q + ' filetype:' + ftype)}"
           "&prop=imageinfo&iiprop=url|size|mime|extmetadata&iiurlwidth=1920")
    pages = (http_json(url).get("query") or {}).get("pages", {})
    res = []
    for p in sorted(pages.values(), key=lambda x: x.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = (meta.get("LicenseShortName") or {}).get("value", "")
        if not ii.get("url") or not lic:
            continue
        if kind == "image" and (ii.get("width", 0) < 1000):
            continue
        res.append({"url": ii.get("thumburl") if kind == "image" and ii.get("thumburl") else ii["url"],
                    "source": "Wikimedia Commons", "page": ii.get("descriptionurl"), "license": lic,
                    "credit": re.sub("<[^>]+>", "", (meta.get("Artist") or {}).get("value", ""))[:80]})
    return res[:n]

def search_pexels(q, kind, n):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return []
    if kind == "image":
        j = http_json(f"https://api.pexels.com/v1/search?query={urllib.parse.quote(q)}&per_page={n}", {"Authorization": key})
        return [{"url": x["src"]["large2x"], "source": "Pexels", "page": x["url"], "license": "Pexels License",
                 "credit": x.get("photographer", "")} for x in j.get("photos", [])]
    j = http_json(f"https://api.pexels.com/videos/search?query={urllib.parse.quote(q)}&per_page={n}", {"Authorization": key})
    out = []
    for x in j.get("videos", []):
        files = sorted([f for f in x["video_files"] if f.get("file_type") == "video/mp4"], key=lambda f: -(f.get("width") or 0))
        pick = next((f for f in files if (f.get("width") or 0) <= 1920), files[0] if files else None)
        if pick:
            out.append({"url": pick["link"], "source": "Pexels", "page": x["url"], "license": "Pexels License",
                        "credit": (x.get("user") or {}).get("name", "")})
    return out

def search_pixabay(q, kind, n):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return []
    if kind == "image":
        j = http_json(f"https://pixabay.com/api/?key={key}&q={urllib.parse.quote(q)}&per_page={max(n, 3)}&image_type=photo")
        return [{"url": x["largeImageURL"], "source": "Pixabay", "page": x["pageURL"], "license": "Pixabay License",
                 "credit": x.get("user", "")} for x in j.get("hits", [])][:n]
    j = http_json(f"https://pixabay.com/api/videos/?key={key}&q={urllib.parse.quote(q)}&per_page={max(n, 3)}")
    return [{"url": (x["videos"].get("large") or x["videos"]["medium"])["url"], "source": "Pixabay",
             "page": x["pageURL"], "license": "Pixabay License", "credit": x.get("user", "")} for x in j.get("hits", [])][:n]

def search_and_download(q, out, kind="image", n=3, tag=None):
    os.makedirs(out, exist_ok=True)
    cands = []
    for fn in (search_pexels, search_pixabay, search_commons):  # ưu tiên nguồn có video chất lượng, Commons dự phòng
        try:
            cands += fn(q, kind, n)
        except Exception as e:
            print(f"  ({fn.__name__} lỗi: {e})")
        if len(cands) >= n:
            break
        time.sleep(1)
    saved = []
    for i, c in enumerate(cands[:n]):
        ext = os.path.splitext(urllib.parse.urlparse(c["url"]).path)[1].lower() or (".jpg" if kind == "image" else ".mp4")
        if ext not in IMG_EXT | VID_EXT:
            ext = ".jpg" if kind == "image" else ".mp4"
        path = os.path.join(out, f"{tag or slug(q)}_{i + 1}{ext}")
        try:
            download(c["url"], path)
        except Exception as e:
            print(f"  tải lỗi {c['url']}: {e}"); continue
        meta = {**c, "query": q, "kind": kind, "tags": norm(q).split()}
        with open(path + ".json", "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
        saved.append(path)
        print(f"  + {os.path.basename(path)}  [{c['source']} · {c['license']}]")
        time.sleep(1.5)
    if not saved:
        print(f"  Không tìm được '{q}' (thử từ khoá khác/rộng hơn)")
    return saved

# ---------- thư viện ----------
def probe_media(p):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height", "-of", "json", p])
    try:
        j = json.loads(r.stdout)
        st = (j.get("streams") or [{}])[0]
        return float(j.get("format", {}).get("duration", 0) or 0), st.get("width"), st.get("height")
    except Exception:
        return 0, None, None

def cmd_index(folder):
    lib = []
    for root, _, files in os.walk(folder):
        for fn in sorted(files):
            ext = os.path.splitext(fn)[1].lower()
            if ext not in IMG_EXT | VID_EXT:
                continue
            p = os.path.join(root, fn)
            dur, w, h = probe_media(p)
            tags = set(norm(os.path.splitext(fn)[0]).split()) | set(norm(os.path.basename(root)).split())
            side = p + ".json"
            if os.path.exists(side):
                try:
                    tags |= set(json.load(open(side, encoding="utf-8-sig")).get("tags", []))
                except Exception:
                    pass
            lib.append({"path": os.path.abspath(p), "kind": "video" if ext in VID_EXT else "image",
                        "duration": round(dur, 2), "width": w, "height": h, "tags": sorted(t for t in tags if len(t) > 1)})
    out = os.path.join(folder, "library.json")
    json.dump(lib, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(lib)} file -> {out}")

def cmd_match(scenes_json, lib_json, out):
    sc = json.load(open(scenes_json, encoding="utf-8-sig"))["scenes"]
    lib = json.load(open(lib_json, encoding="utf-8-sig"))
    used, ins, miss = set(), [], []
    for s in sc:
        words = set(norm(" ".join(s.get("keywords", [])) + " " + s.get("text", "")).split())
        best, bs = None, 0
        for it in lib:
            if it["path"] in used:
                continue
            score = len(words & set(it["tags"]))
            if score > bs:
                best, bs = it, score
        if best and bs > 0:
            used.add(best["path"])
            t0 = round(s["start"] + 0.3, 2)
            t1 = round(min(s["end"], t0 + (best["duration"] if best["kind"] == "video" else 3.5), t0 + 6), 2)
            ins.append({"scene": s["id"], "file": best["path"], "kind": best["kind"], "t0": t0, "t1": t1, "score": bs})
        else:
            miss.append({"scene": s["id"], "text": s["text"], "query_en": "", "kind": "image"})
    json.dump({"inserts": ins, "needs": miss}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Khớp {len(ins)}/{len(sc)} cảnh; {len(miss)} cảnh chưa có footage -> {out} (mục needs: điền query_en rồi chạy fetch)")

def cmd_fetch(needs_json, out):
    needs = json.load(open(needs_json, encoding="utf-8-sig"))
    needs = needs.get("needs", needs) if isinstance(needs, dict) else needs
    for n in needs:
        if not n.get("query_en"):
            continue
        print(f"Cảnh {n['scene']}: {n['query_en']}")
        n["files"] = search_and_download(n["query_en"], out, n.get("kind", "image"), n.get("n", 2), tag=f"s{n['scene']:02d}")
    json.dump(needs, open(needs_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- chèn ----------
def cmd_insert(video, ins_json, out):
    info = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", video])
    st = json.loads(info.stdout)["streams"][0]
    W, H = st["width"], st["height"]
    num, den = st["r_frame_rate"].split("/"); fps = round(float(num) / float(den))
    ins = json.load(open(ins_json, encoding="utf-8-sig"))
    ins = ins.get("inserts", ins) if isinstance(ins, dict) else ins
    ins = [i for i in ins if i.get("file") and os.path.exists(i["file"])]
    if not ins:
        sys.exit("Không có footage hợp lệ để chèn")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", video]
    fc, last = [], "[0:v]"
    for k, it in enumerate(ins, 1):
        d = round(it["t1"] - it["t0"], 3)
        if it.get("kind") == "image" or os.path.splitext(it["file"])[1].lower() in IMG_EXT:
            cmd += ["-loop", "1", "-framerate", str(fps), "-t", str(d), "-i", it["file"]]
            frames = max(2, int(d * fps))
            chain = (f"[{k}:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
                     f"zoompan=z='1+0.08*on/{frames}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={fps}")
        else:
            cmd += ["-stream_loop", "-1", "-t", str(d), "-i", it["file"]]
            chain = f"[{k}:v]fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        fade = min(0.25, d / 4)
        chain += (f",setsar=1,format=yuva420p,fade=t=in:st=0:d={fade}:alpha=1,fade=t=out:st={round(d - fade, 3)}:d={fade}:alpha=1,"
                  f"setpts=PTS-STARTPTS+{it['t0']}/TB[b{k}]")
        fc.append(chain)
        fc.append(f"{last}[b{k}]overlay=enable='between(t,{it['t0']},{it['t1']})':eof_action=pass[o{k}]")
        last = f"[o{k}]"
    cmd += ["-filter_complex", ";".join(fc), "-map", last, "-map", "0:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "copy", out]
    r = run(cmd)
    if r.returncode:
        sys.exit("ffmpeg lỗi:\n" + r.stderr[-1500:])
    print("Xong ->", out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("index"); p.add_argument("folder")
    p = sp.add_parser("search"); p.add_argument("query"); p.add_argument("--out", required=True)
    p.add_argument("--kind", default="image"); p.add_argument("--n", type=int, default=3)
    p = sp.add_parser("fetch"); p.add_argument("needs"); p.add_argument("--out", required=True)
    p = sp.add_parser("match"); p.add_argument("scenes"); p.add_argument("library"); p.add_argument("--out", default="inserts.json")
    p = sp.add_parser("insert"); p.add_argument("video"); p.add_argument("inserts"); p.add_argument("out")
    a = ap.parse_args()
    if a.c == "index": cmd_index(a.folder)
    elif a.c == "search": search_and_download(a.query, a.out, a.kind, a.n)
    elif a.c == "fetch": cmd_fetch(a.needs, a.out)
    elif a.c == "match": cmd_match(a.scenes, a.library, a.out)
    elif a.c == "insert": cmd_insert(a.video, a.inserts, a.out)

if __name__ == "__main__":
    main()
