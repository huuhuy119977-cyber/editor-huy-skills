"""OCR + QR scan of SCREEN source frames (raw 1920x1080 from .trec / mp4), every STEP seconds of each unit.
Output ocr.json: { "<file>|<t>": {"items":[[x0,y0,x1,y1,"text",conf],...], "qr":[[x0,y0,x1,y1],...]} }
Used for: privacy blur (email/phone/api key/QR), overlay placement (avoid covering text), sketch highlights.
usage: python ocr_scan.py [--step 2.0] [--jobs 3]"""
import json, os, sys, subprocess, hashlib, multiprocessing as mp
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = "D:/EDIT VIDEO CLAUDE/VIEC-DANG-LAM/camtasia/huong-dan-chay-hermes-agent-vps-hostinger.tscproj"
STEP = float(sys.argv[sys.argv.index("--step") + 1]) if "--step" in sys.argv else 2.0
JOBS = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 3
OUT = os.path.join(BASE, "ocr.json")


def work(args):
    import cv2
    from rapidocr_onnxruntime import RapidOCR
    chunk, wid = args
    ocr = RapidOCR()
    qrd = cv2.QRCodeDetector()
    res = {}
    for n, (file, t) in enumerate(chunk):
        p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t - 3.0):.3f}", "-i", PROJ + "/" + file, "-map", "0:v:0",
                            "-vf", f"fps=30:start_time=0,trim=start={min(3.0, t):.3f},setpts=PTS-STARTPTS,scale=1920:1080", "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        if not p.stdout:
            continue
        img = cv2.imdecode(np.frombuffer(p.stdout, np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            continue
        r, _ = ocr(img)
        items = []
        for box, text, conf in (r or []):
            xs = [pt[0] for pt in box]; ys = [pt[1] for pt in box]
            items.append([int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)), text, round(float(conf), 2)])
        qr = []
        try:
            ok, pts = qrd.detect(img)
            if ok and pts is not None:
                pts = pts.reshape(-1, 2)
                qr.append([int(pts[:, 0].min()), int(pts[:, 1].min()), int(pts[:, 0].max()), int(pts[:, 1].max())])
        except Exception:
            pass
        res[f"{file}|{t:.1f}"] = {"items": items, "qr": qr}
        if n % 25 == 0:
            print(f"worker {wid}: {n}/{len(chunk)}", flush=True)
    return res


if __name__ == "__main__":
    units = json.load(open(os.path.join(BASE, "units.json"), encoding="utf-8"))
    done = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    todo, seen = [], set()
    for u in units:
        if not u["screen"] or u["card"]:
            continue
        k = 0
        while k * STEP < u["dur"] + 1e-6:
            t = round(u["screen"]["ms"] + k * STEP, 1)
            key = f'{u["screen"]["file"]}|{t:.1f}'
            if key not in seen and key not in done:
                seen.add(key); todo.append((u["screen"]["file"], t))
            k += 1
    print(len(todo), "frames to OCR", flush=True)
    chunks = [todo[i::JOBS] for i in range(JOBS)]
    with mp.Pool(JOBS) as pool:
        for part in pool.imap_unordered(work, [(c, i) for i, c in enumerate(chunks)]):
            done.update(part)
            json.dump(done, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print("done", len(done), flush=True)
