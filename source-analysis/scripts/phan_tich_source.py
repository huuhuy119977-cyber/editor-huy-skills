#!/usr/bin/env python
"""Phân tích và lập danh mục source của một dự án video (không sửa, không xoá source).

  python -I phan_tich_source.py <thư mục hoặc file>... --out <dự án>\\brief\\analysis [--model turbo|small] [--force] [--sua "Hattop=HTOP;tếp=tệp"]
  python -I phan_tich_source.py --bang --out <dự án>\\brief\\analysis      # chỉ dựng lại bảng .md từ catalog.json

Đầu ra trong --out:
  catalog.json            danh mục file + cảnh (mã S001…), Tag tự động, cờ chất lượng, đề xuất giữ/xem lại
  danh-muc-source.md      bảng để anh đọc
  transcript\\Fxx.txt      lời theo câu, có mốc thời gian gốc
  words\\Fxx.json          từng từ (dùng cho phụ đề / editor-huy)
  thumbs\\Sxxx.jpg         ảnh đại diện từng cảnh;  contact_Fxx.jpg  bảng ảnh có mã cảnh để xem nhanh
Chạy lại: file không đổi (cùng kích thước + thời gian sửa) thì dùng kết quả cũ, giữ nguyên các trường em/anh đã điền tay
(noi_dung, tags_ai, de_xuat_tay, ghi_chu).
"""
import argparse, json, os, re, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("HF_HOME", r"D:\EDIT VIDEO CLAUDE\CACHE\huggingface")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, r"D:\EDIT VIDEO CLAUDE\SKILLS-AI\video-thu-thap-phan-canh\scripts")
import ingest  # probe, detect_cuts, transcribe, build_scenes, keywords

MODELS = {"turbo": "mobiuslabsgmbh/faster-whisper-large-v3-turbo", "small": "small"}
VIDEO = {".mp4", ".mov", ".mkv", ".m4v", ".avi", ".webm"}
IMAGE = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
AUDIO = {".mp3", ".wav", ".m4a", ".aac", ".flac"}
FILLER = {"ờ", "à", "ừ", "ừm", "ơ", "ờm", "uhm", "ừa", "ầy"}
# Câu whisper hay "nghe ảo" khi chỉ có nhạc / tiếng ồn
HALLU = re.compile(r"subscribe|đăng ký kênh|đăng kí kênh|la la school|ghiền mì gõ|không bỏ lỡ những video|cảm ơn các bạn đã (xem|theo dõi)", re.I)


def apply_fix(text, fixes):
    for a, b in fixes:
        text = re.sub(r"(?<![\wÀ-ỹ])" + re.escape(a) + r"(?![\wÀ-ỹ])", b, text, flags=re.I)
    return text
MANUAL = ("noi_dung", "tags_ai", "de_xuat_tay", "ghi_chu")


def jdefault(o):
    """Chuyển kiểu numpy (bool_, int64, float32…) sang kiểu Python khi ghi JSON."""
    if hasattr(o, "item"):
        return o.item()
    raise TypeError(type(o).__name__)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


PARTIAL = (".crdownload", ".part", ".partial", ".download", ".tmp", ".opdownload")


def list_files(paths):
    out = []
    for p in paths:
        p = os.path.abspath(p)
        if os.path.isdir(p):
            for root, _, fs in os.walk(p):
                for f in fs:
                    out.append(os.path.join(root, f))
        elif os.path.isfile(p):
            out.append(p)
    keep = []
    for f in sorted(set(out), key=lambda x: x.lower()):
        if f.lower().endswith(PARTIAL) or os.path.basename(f).startswith("~$"):
            print(f"Bỏ qua file đang tải dở / file tạm: {os.path.basename(f)} (tải xong thì chạy lại)")
            continue
        keep.append(f)
    return keep


def silences(path, noise="-35dB", dmin=0.7):
    r = run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=noise={noise}:d={dmin}", "-vn", "-f", "null", "-"])
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return [[round(s, 2), round(e, 2)] for s, e in zip(st, en + [None] * (len(st) - len(en))) if e is not None]


def overlap(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def img_metrics(path):
    """dHash 64 bit, độ nét (phương sai Laplacian), độ sáng trung bình."""
    try:
        import cv2, numpy as np
        im = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
        if im is None:
            return None
        small = cv2.resize(im, (9, 8))
        bits = (small[:, 1:] > small[:, :-1]).flatten()
        h = 0
        for b in bits:
            h = (h << 1) | int(b)
        return {"dhash": h, "sharp": round(float(cv2.Laplacian(im, cv2.CV_64F).var()), 1), "bright": round(float(im.mean()), 1)}
    except Exception:
        return None


def thumb(src, t, dst):
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.2f}", "-i", src, "-frames:v", "1", "-vf", "scale=360:-2", dst])
    return os.path.exists(dst)


def clean_transcript(words, sents, fixes):
    """Bỏ câu nghe ảo, sửa tên riêng theo --sua. Trả về (words, sents, so_cau_bo)."""
    keep, dropped = [], 0
    for s in sents:
        if HALLU.search(s["text"]):
            dropped += 1
            continue
        s["text"] = apply_fix(s["text"], fixes)
        keep.append(s)
    kw = [w for w in words if any(s["start"] - 0.05 <= w["start"] <= s["end"] + 0.05 for s in keep)]
    for w in kw:
        w["text"] = apply_fix(w["text"], fixes)
    return kw, keep, dropped


def analyse_video(f, fid, out, model, words_dir, tr_dir, th_dir, fixes=()):
    try:
        info = ingest.probe(f)
    except Exception as e:
        return {"doc_duoc": False, "loi": f"ffprobe không đọc được: {e}"}, []
    cuts = ingest.detect_cuts(f, 0.30)
    words, sents = [], []
    if info["has_audio"]:
        print(f"  phiên âm {fid}…", flush=True)
        words, sents = ingest.transcribe(f, model)
    words, sents, dropped = clean_transcript(words, sents, fixes)
    sil = silences(f) if info["has_audio"] else []
    scenes = ingest.build_scenes(info["duration"], cuts, sents, 2.0, 8.0)
    with open(os.path.join(words_dir, fid + ".json"), "w", encoding="utf-8") as fh:
        json.dump(words, fh, ensure_ascii=False)
    with open(os.path.join(tr_dir, fid + ".txt"), "w", encoding="utf-8") as fh:
        for s in sents:
            fh.write(f"[{s['start']:7.2f}-{s['end']:7.2f}] {s['text']}\n")
    speech_total = sum(w["end"] - w["start"] for w in words)
    file_has_speech = speech_total > 0.25 * info["duration"]
    res = []
    for s in scenes:
        a, b = s["start"], s["end"]
        ws = [w for w in words if w["start"] < b and w["end"] > a]
        speech = sum(overlap(w["start"], w["end"], a, b) for w in ws)
        cover = speech / max(0.01, b - a)
        silent = sum(overlap(x[0], x[1], a, b) for x in sil) / max(0.01, b - a)
        flags = []
        toks = [re.sub(r"[^\wÀ-ỹ]", "", w["text"].lower()) for w in ws]
        if any(t in FILLER for t in toks):
            flags.append("có tiếng ừ/à")
        # nói vấp / nói lại: cùng cụm 3 từ lặp lại trong vòng 6 giây (lặp xa hơn thường là nhấn ý, không tính)
        rep = set()
        seq = [(re.sub(r"[^\wÀ-ỹ]", "", w["text"].lower()), w["start"]) for w in words if a - 6 <= w["start"] < b]
        for i in range(len(seq) - 2):
            g = " ".join(x[0] for x in seq[i:i + 3])
            for j in range(i + 1, len(seq) - 2):
                if seq[j][1] - seq[i][1] > 6:
                    break
                if " ".join(x[0] for x in seq[j:j + 3]) == g and seq[j][1] >= a:
                    rep.add(g)
        if rep:
            flags.append("có thể nói vấp/nói lại: " + "; ".join(sorted(rep)[:2]))
        probs = [w.get("prob", 1) for w in ws]
        if probs and sum(probs) / len(probs) < 0.55:
            flags.append("lời nghe không rõ")
        if file_has_speech and cover < 0.2 and silent > 0.6:
            flags.append(f"khoảng lặng {silent:.0%}")
        txt = apply_fix(" ".join(w["text"] for w in words if a <= (w["start"] + w["end"]) / 2 < b).strip(), fixes)
        res.append({"start": a, "end": b, "duration": s["duration"], "text": txt,
                    "keywords": ingest.keywords(txt), "speech_cover": round(cover, 2),
                    "silence": round(silent, 2), "visual_cut_at_start": s["visual_cut_at_start"], "flags": flags})
    meta = {"doc_duoc": True, "loai": "video", "thoi_luong": round(info["duration"], 2),
            "khung": f"{info['width']}x{info['height']}", "fps": info["fps"], "co_tieng": info["has_audio"],
            "co_loi": file_has_speech, "doi_canh": len(cuts), "khoang_lang": sil, "cau_nghe_ao_da_bo": dropped}
    return meta, res


def analyse(args):
    out = os.path.abspath(args.out)
    for d in ("transcript", "words", "thumbs"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    cat_path = os.path.join(out, "catalog.json")
    old = {"files": [], "scenes": []}
    if os.path.exists(cat_path):
        try:
            with open(cat_path, encoding="utf-8") as fh:
                old = json.load(fh)
        except Exception:
            print("catalog.json cũ bị hỏng: bỏ qua, phân tích lại.")
    old_files = {f["path"]: f for f in old["files"]}
    old_scenes = {}
    for s in old["scenes"]:
        old_scenes.setdefault(s["file_id"], []).append(s)
    model = MODELS.get(args.model, args.model)
    fixes = [tuple(x.split("=", 1)) for x in (args.sua or "").split(";") if "=" in x]
    files, scenes = [], []
    for i, f in enumerate(list_files(args.inputs), 1):
        fid = f"F{i:02d}"
        st = os.stat(f)
        key = f"{st.st_size}-{int(st.st_mtime)}"
        ext = os.path.splitext(f)[1].lower()
        prev = old_files.get(f)
        if prev and prev.get("cache_key") == key and not args.force:
            print(f"{fid} giữ kết quả cũ: {os.path.basename(f)}")
            meta = {k: v for k, v in prev.items() if k not in ("id", "path", "cache_key")}
            sc = [dict(x) for x in old_scenes.get(prev["id"], [])]
            for x in sc:
                x.pop("id", None)
            # đổi mã file cũ -> mới nếu thứ tự thay đổi
            for d, e in (("words", ".json"), ("transcript", ".txt")):
                a_, b_ = os.path.join(out, d, prev["id"] + e), os.path.join(out, d, fid + e)
                if prev["id"] != fid and os.path.exists(a_) and not os.path.exists(b_):
                    os.replace(a_, b_)
            # áp --sua lên kết quả cũ (anh xác nhận tên riêng mới: không cần phiên âm lại)
            if fixes:
                for x in sc:
                    x["text"] = apply_fix(x.get("text", ""), fixes)
                tp = os.path.join(out, "transcript", fid + ".txt")
                if os.path.exists(tp):
                    t_ = apply_fix(open(tp, encoding="utf-8").read(), fixes)
                    open(tp, "w", encoding="utf-8").write(t_)
                wp = os.path.join(out, "words", fid + ".json")
                if os.path.exists(wp):
                    ws_ = json.load(open(wp, encoding="utf-8"))
                    for w in ws_:
                        w["text"] = apply_fix(w["text"], fixes)
                    json.dump(ws_, open(wp, "w", encoding="utf-8"), ensure_ascii=False)
        else:
            print(f"{fid} phân tích: {os.path.basename(f)}", flush=True)
            if ext in VIDEO:
                meta, sc = analyse_video(f, fid, out, model, os.path.join(out, "words"), os.path.join(out, "transcript"),
                                         os.path.join(out, "thumbs"), fixes)
            elif ext in IMAGE:
                m = img_metrics(f)
                meta = {"doc_duoc": m is not None, "loai": "ảnh"}
                if m is None:
                    meta["loi"] = "không mở được ảnh"
                sc = [{"start": 0, "end": 0, "duration": 0, "text": "", "keywords": [], "speech_cover": 0, "silence": 0, "flags": []}] if m else []
            elif ext in AUDIO:
                r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f])
                ok = r.stdout.strip() != ""
                meta = {"doc_duoc": ok, "loai": "âm thanh", "thoi_luong": round(float(r.stdout or 0), 2) if ok else None}
                sc = []
            else:
                meta = {"doc_duoc": False, "loai": "khác", "loi": f"định dạng {ext} chưa hỗ trợ (cần xuất sang PNG/JPG/MP4)"}
                sc = []
        files.append({"id": fid, "path": f, "cache_key": key, **meta})
        for x in sc:
            x["file_id"] = fid
            scenes.append(x)
    # mã cảnh toàn cục, ảnh đại diện, chỉ số hình
    for n, s in enumerate(scenes, 1):
        s["id"] = f"S{n:03d}"
        fobj = next(f for f in files if f["id"] == s["file_id"])
        th = os.path.join(out, "thumbs", s["id"] + ".jpg")
        if fobj.get("loai") == "ảnh":
            run(["ffmpeg", "-v", "error", "-y", "-i", fobj["path"], "-vf", "scale=360:-2", th])
        else:
            thumb(fobj["path"], (s["start"] + s["end"]) / 2, th)
        s["thumb"] = os.path.relpath(th, out)
        m = img_metrics(th) or {}
        s["dhash"], s["sharp"], s["bright"] = m.get("dhash"), m.get("sharp"), m.get("bright")
        # khôi phục trường điền tay của lần trước (cùng file, cùng mốc thời gian)
        for o in old["scenes"]:
            if old_files.get(fobj["path"], {}).get("id") == o.get("file_id") and abs(o["start"] - s["start"]) < 0.3 and abs(o["end"] - s["end"]) < 0.3:
                for k in MANUAL:
                    if o.get(k):
                        s[k] = o[k]
                break
    # cờ hình: mờ, tối, trùng
    for i, s in enumerate(scenes):
        fl = [x for x in s.get("flags", []) if not x.startswith(("hình mờ", "hình tối", "trùng hình"))]
        if s.get("sharp") is not None and s["sharp"] < 40:
            fl.append("hình mờ?")
        if s.get("bright") is not None and s["bright"] < 35:
            fl.append("hình tối")
        for o in scenes[:i]:
            if s.get("dhash") is not None and o.get("dhash") is not None and o["file_id"] != s["file_id"] \
                    and bin(s["dhash"] ^ o["dhash"]).count("1") <= 5:
                fl.append(f"trùng hình với {o['id']}")
                break
        s["flags"] = fl
        fobj = next(f for f in files if f["id"] == s["file_id"])
        s["tags_auto"] = auto_tags(s, fobj)
        s["de_xuat"] = "Xem lại" if fl else "Giữ"
    data = {"files": files, "scenes": scenes}
    tmp = cat_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1, default=jdefault)
    os.replace(tmp, cat_path)
    contact_sheets(out, data)
    write_md(out, data)
    bad = [f for f in files if not f.get("doc_duoc")]
    print(f"Xong: {len(files)} file ({len(bad)} không đọc được), {len(scenes)} cảnh, {sum(1 for s in scenes if s['de_xuat'] != 'Giữ')} cảnh cần xem lại -> {cat_path}")


def auto_tags(s, fobj):
    """Tag tự động chỉ nói về âm thanh và cắt cảnh. Loại hình (người nói, cận sản phẩm…) do em gắn sau khi xem ảnh."""
    if fobj.get("loai") == "ảnh":
        return ["ảnh"]
    if not fobj.get("co_tieng"):
        tags = ["không tiếng"]
    elif s["speech_cover"] >= 0.5:
        tags = ["có lời"]
    elif fobj.get("co_loi"):
        tags = ["ít lời"]
    else:
        tags = ["không lời (nhạc/tiếng nền)"]
    if s.get("visual_cut_at_start"):
        tags.append("đổi cảnh")
    return tags


def contact_sheets(out, data):
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 22)
    except Exception:
        font = ImageFont.load_default()
    for f in data["files"]:
        sc = [s for s in data["scenes"] if s["file_id"] == f["id"]]
        if not sc:
            continue
        ims = []
        for s in sc:
            p = os.path.join(out, s["thumb"])
            if os.path.exists(p):
                im = Image.open(p).convert("RGB")
                im.thumbnail((240, 240))
                d = ImageDraw.Draw(im)
                lab = f"{s['id']} {s['start']:.0f}-{s['end']:.0f}s"
                d.rectangle([0, 0, d.textlength(lab, font=font) + 8, 28], fill=(0, 0, 0))
                d.text((4, 2), lab, font=font, fill=(255, 212, 0) if s["flags"] else (255, 255, 255))
                ims.append(im)
        if not ims:
            continue
        cols = min(6, len(ims))
        w = max(i.width for i in ims); h = max(i.height for i in ims)
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * w, rows * h), (20, 20, 20))
        for k, im in enumerate(ims):
            sheet.paste(im, ((k % cols) * w, (k // cols) * h))
        sheet.save(os.path.join(out, f"contact_{f['id']}.jpg"), quality=85)


def write_md(out, data):
    L = ["# Danh mục source", "", "> Tạo bởi skill `source-analysis`. Đề xuất chỉ là gợi ý: **không xoá source**. Cảnh có cờ = cần xem lại bằng mắt/tai.", "",
         "## File", "", "| Mã | File | Loại | Thời lượng | Khung | Có lời | Đọc được | Ghi chú |", "|---|---|---|---|---|---|---|---|"]
    for f in data["files"]:
        L.append(f"| {f['id']} | {os.path.basename(f['path'])} | {f.get('loai','')} | {f.get('thoi_luong','') or ''} | {f.get('khung','')} | "
                 f"{'có' if f.get('co_loi') else ''} | {'có' if f.get('doc_duoc') else '**KHÔNG**'} | {f.get('loi','')} |")
    L += ["", "## Cảnh", "", "| Đề xuất | Cảnh | File · thời gian gốc | Nội dung | Tag | Cờ / ghi chú |", "|---|---|---|---|---|---|"]
    for s in data["scenes"]:
        de = s.get("de_xuat_tay") or s["de_xuat"]
        nd = s.get("noi_dung") or (s["text"][:90] + ("…" if len(s["text"]) > 90 else ""))
        tags = ", ".join(s.get("tags_auto", []) + s.get("tags_ai", []))
        note = "; ".join(s["flags"] + ([s["ghi_chu"]] if s.get("ghi_chu") else []))
        L.append(f"| {de} | {s['id']} | {s['file_id']} · {s['start']:.1f}–{s['end']:.1f}s | {nd.replace('|', '/')} | {tags} | {note.replace('|', '/')} |")
    open(os.path.join(out, "danh-muc-source.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="*")
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="turbo")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--sua", help='sửa tên riêng whisper hay nghe sai, vd. "Hattop=HTOP;tếp=tệp" (lấy từ hồ sơ thương hiệu)')
    ap.add_argument("--bang", action="store_true", help="chỉ dựng lại danh-muc-source.md + contact sheet từ catalog.json")
    a = ap.parse_args()
    if a.bang:
        data = json.load(open(os.path.join(a.out, "catalog.json"), encoding="utf-8"))
        fmap = {f["id"]: f for f in data["files"]}
        for s in data["scenes"]:
            s["de_xuat"] = "Xem lại" if s["flags"] else "Giữ"
            s["tags_auto"] = auto_tags(s, fmap[s["file_id"]])
        tmp = os.path.join(a.out, "catalog.json.tmp")
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1, default=jdefault)
        os.replace(tmp, os.path.join(a.out, "catalog.json"))
        contact_sheets(a.out, data)
        write_md(a.out, data)
        print("Đã dựng lại bảng.")
        return
    if not a.inputs:
        ap.error("cần đường dẫn source")
    analyse(a)


if __name__ == "__main__":
    main()
