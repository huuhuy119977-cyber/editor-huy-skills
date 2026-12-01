#!/usr/bin/env python
"""Thu thập video thô + phân cảnh -> <out>/scenes.json
python -I ingest.py <video> [--out DIR] [--model small] [--thr 0.30] [--min 2.0] [--max 12] [--no-asr]
Cần: ffmpeg/ffprobe trong PATH, faster-whisper (tùy chọn, bỏ bằng --no-asr).
"""
import argparse, json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # -I bỏ qua PYTHONUTF8; console Windows mặc định cp1252

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration:stream=codec_type,width,height,r_frame_rate,sample_rate",
             "-of", "json", path])
    j = json.loads(r.stdout or "{}")
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), None)
    num, den = (v.get("r_frame_rate", "30/1").split("/") + ["1"])[:2]
    return {"duration": float(j["format"]["duration"]), "width": v.get("width"), "height": v.get("height"),
            "fps": round(float(num) / float(den or 1), 3), "has_audio": a is not None,
            "orientation": "9:16" if (v.get("height") or 0) > (v.get("width") or 0) else "16:9"}

def detect_cuts(path, thr):
    """Mốc đổi cảnh hình ảnh (giây) bằng bộ lọc scene của ffmpeg."""
    r = run(["ffmpeg", "-hide_banner", "-i", path, "-vf", f"select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"])
    return [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]

def transcribe(path, model):
    from faster_whisper import WhisperModel
    for dev, ct in (("cuda", "int8_float16"), ("cpu", "int8")):
        try:
            m = WhisperModel(model, device=dev, compute_type=ct)
            segs, _ = m.transcribe(path, language="vi", word_timestamps=True, vad_filter=True)
            words, sents = [], []
            for s in segs:
                sents.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()})
                for w in (s.words or []):
                    words.append({"text": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2), "prob": round(float(w.probability), 2)})
            return words, sents
        except Exception as e:  # cuda không có -> thử cpu
            err = e
    raise err

def build_scenes(dur, cuts, sents, mn, mx):
    """Ranh giới = đổi cảnh hình ảnh + chỗ ngắt câu; gộp đoạn < mn, tách đoạn > mx theo câu."""
    bounds = {0.0, round(dur, 2)}
    bounds.update(round(c, 2) for c in cuts)
    bounds.update(round(s["end"], 2) for s in sents if 0 < s["end"] < dur)
    b = sorted(bounds)
    out = []
    for t in b:
        if out and t - out[-1][0] < mn and t != b[-1]:
            continue
        out.append([t])
    edges = [x[0] for x in out]
    if edges[-1] != round(dur, 2):
        edges.append(round(dur, 2))
    if len(edges) > 2 and edges[-1] - edges[-2] < mn:
        edges.pop(-2)
    scenes = []
    for i in range(len(edges) - 1):
        s, e = edges[i], edges[i + 1]
        if e - s > mx:  # chia đều, không để dư đoạn quá ngắn
            k = int((e - s) // mx) + 1
            step = (e - s) / k
            for j in range(k):
                scenes.append([round(s + j * step, 2), round(s + (j + 1) * step, 2) if j < k - 1 else e])
        else:
            scenes.append([s, e])
    res = []
    for i, (s, e) in enumerate(scenes):
        txt = " ".join(x["text"] for x in sents if x["start"] < e and x["end"] > s)
        res.append({"id": i + 1, "start": s, "end": e, "duration": round(e - s, 2), "text": txt,
                    "visual_cut_at_start": any(abs(c - s) < 0.15 for c in cuts)})
    return res

STOP = set("và là của có không được cho với này đó những các một thì mà ở trong khi để cũng đã sẽ rất như nhưng nên vì nếu thế vậy ra vào lên anh em tôi bạn mình ạ nhé".split())

def keywords(text, n=5):
    ws = [w.strip(".,!?;:\"'()").lower() for w in text.split()]
    freq = {}
    for w in ws:
        if len(w) > 2 and w not in STOP:
            freq[w] = freq.get(w, 0) + 1
    return [w for w, _ in sorted(freq.items(), key=lambda x: (-x[1], -len(x[0])))[:n]]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--out"); ap.add_argument("--model", default="small")
    ap.add_argument("--thr", type=float, default=0.30); ap.add_argument("--min", type=float, default=2.0)
    ap.add_argument("--max", type=float, default=12.0); ap.add_argument("--no-asr", action="store_true")
    a = ap.parse_args()
    v = os.path.abspath(a.video)
    out = a.out or os.path.splitext(v)[0] + "__scenes"
    os.makedirs(out, exist_ok=True)
    info = probe(v)
    print("Video:", info)
    cuts = detect_cuts(v, a.thr)
    words, sents = ([], [])
    if info["has_audio"] and not a.no_asr:
        print("Phiên âm...")
        words, sents = transcribe(v, a.model)
    scenes = build_scenes(info["duration"], cuts, sents, a.min, a.max)
    for s in scenes:
        s["keywords"] = keywords(s["text"])
        thumb = os.path.join(out, f"scene_{s['id']:02d}.jpg")
        run(["ffmpeg", "-v", "error", "-y", "-ss", str((s["start"] + s["end"]) / 2), "-i", v,
             "-frames:v", "1", "-vf", "scale=360:-2", thumb])
        s["thumb"] = thumb
    data = {"source": v, "info": info, "visual_cuts": cuts, "scenes": scenes}
    with open(os.path.join(out, "scenes.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "words.json"), "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False)
    print(f"{len(scenes)} cảnh -> {os.path.join(out, 'scenes.json')}")
    for s in scenes:
        print(f"  #{s['id']:02d} {s['start']:6.2f}-{s['end']:6.2f}  {s['text'][:60]}")

if __name__ == "__main__":
    main()
