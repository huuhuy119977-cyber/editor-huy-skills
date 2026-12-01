"""Stage A: render base units (bg + rounded screen + circular cam w/ ring) and per-unit mic audio.
usage: python render_units.py [--limit N] [--only i,j] [--jobs 2]
Reads: atoms.json, face-track.json, cuts.json (master-time removed intervals), cards.json (master-time card intervals)
Writes: units/uNNNN.mp4, uaudio/uNNNN.wav, units.json (final-time mapping)
"""
import json, os, subprocess, sys, statistics, concurrent.futures as cf
BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = "D:/EDIT VIDEO CLAUDE/VIEC-DANG-LAM/camtasia/huong-dan-chay-hermes-agent-vps-hostinger.tscproj"
A = os.path.join(BASE, "assets")
FPS = 30
CAM_D, RING = 270, 10
CAM_CX, CAM_CY = 1752, 150
SX, SY, SW, SH = 96, 70, 1728, 972
PAD = int(open(os.path.join(A, "ring.txt")).read())


def load(name, default):
    p = os.path.join(BASE, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def fr(x):
    return round(x * FPS) / FPS


def subtract(intervals, cuts):
    out = []
    for a, b in intervals:
        cur = a
        for c0, c1 in sorted(cuts):
            if c1 <= cur or c0 >= b:
                continue
            if c0 > cur:
                out.append((cur, c0))
            cur = max(cur, c1)
        if cur < b:
            out.append((cur, b))
    return out


def build_units():
    atoms = load("atoms.json", [])
    cuts = [tuple(c) for c in load("cuts.json", [])]
    cards = load("cards.json", [])
    units = []
    for at in atoms:
        a, b = at["mStart"], at["mStart"] + at["dur"]
        keep = subtract([(a, b)], cuts)
        for (k0, k1) in keep:
            k0, k1 = fr(k0), fr(k1)
            # split at card boundaries
            pts = {k0, k1}
            for c in cards:
                for x in (c["t"], c["t"] + c["d"]):
                    if k0 < x < k1:
                        pts.add(fr(x))
            pts = sorted(pts)
            for p0, p1 in zip(pts[:-1], pts[1:]):
                if p1 - p0 < 1.5 / FPS:
                    continue
                mid = (p0 + p1) / 2
                card = next((c for c in cards if c["t"] <= mid < c["t"] + c["d"]), None)
                off = p0 - at["mStart"]
                units.append({
                    "m0": p0, "m1": p1, "dur": round(p1 - p0, 4), "clip": at["clip"],
                    "cam": {"file": at["cam"]["file"], "ms": at["cam"]["ms"] + off},
                    "screen": None if at["screen"] is None else {"file": at["screen"]["file"], "ms": at["screen"]["ms"] + off},
                    "card": card["png"] if card else None,
                })
    # final-time mapping
    t = 0.0
    for i, u in enumerate(units):
        u["id"] = i
        u["f0"] = round(t, 4)
        t += u["dur"]
        u["f1"] = round(t, 4)
    return units


FACE = None

import numpy as np, hashlib
CORNERS = {"TR": (1752, 150), "BR": (1752, 930), "BL": (168, 930)}
# region of the screen frame (1920x1080 coords) hidden by the circle for each corner
REG = {"TR": (1690, 0, 1920, 240), "BR": (1690, 806, 1920, 1080), "BL": (0, 806, 230, 1080)}


def corner_density(frames):
    res = {}
    for k, (x0, y0, x1, y1) in REG.items():
        best = 0.0
        for g in frames:
            r = g[y0 // 4:y1 // 4, x0 // 4:x1 // 4].astype(np.int16)
            gx = np.abs(np.diff(r, axis=1))[:-1, :]
            gy = np.abs(np.diff(r, axis=0))[:, :-1]
            best = max(best, float(((gx + gy) > 40).mean()))
        res[k] = best
    return res


def pick_corner(u, prev):
    if u["screen"] is None or u["card"] is not None:
        return "TR", {}
    sp = PROJ + "/" + u["screen"]["file"]
    frames = []
    for fr_ in (0.15, 0.5, 0.85):
        t = u["screen"]["ms"] + u["dur"] * fr_
        p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", sp, "-map", "0:v:0", "-frames:v", "1",
                            "-vf", "scale=480:270,format=gray", "-f", "rawvideo", "-"], capture_output=True)
        if len(p.stdout) == 480 * 270:
            frames.append(np.frombuffer(p.stdout, np.uint8).reshape(270, 480))
    if not frames:
        return "TR", {}
    d = corner_density(frames)
    TH = 0.035
    if prev and d.get(prev, 1) <= TH:
        return prev, d
    if d["TR"] <= TH:
        return "TR", d
    best = min(d, key=lambda k: d[k] + (0.01 if k != "TR" else 0))
    return best, d


def unit_key(u, zoom):
    sig = json.dumps([u["cam"], u["screen"], round(u["dur"], 4), u["card"], zoom, u.get("corner", "TR"), "v4"], sort_keys=True)
    return hashlib.md5(sig.encode()).hexdigest()[:14]



def face_for(u, face):
    pts = face.get(str(u["clip"]), [])
    if not pts:
        return 716.0, 337.0, 288.0
    cx = statistics.median(p["cx"] for p in pts)
    cy = statistics.median(p["cy"] for p in pts)
    sz = statistics.median(p["size"] for p in pts)
    return cx, cy, sz


def cam_crop(u, face, zoom):
    cx, cy, sz = face_for(u, face)
    S = min(720.0, sz * 2.0 / zoom)
    x = min(max(cx - S / 2, 0), 1280 - S)
    y = min(max(cy + 0.10 * S - S / 2, 0), 720 - S)
    return int(S) // 2 * 2, int(x), int(y)


def render_unit(u, face, outdir):
    i = u["id"]
    vid = os.path.join(outdir, f"{u['key']}.mp4")
    aud = os.path.join(BASE, "uaudio", f"{u['key']}.wav")
    cam_src = PROJ + "/" + u["cam"]["file"]
    dur = u["dur"]
    zoom = u["zoom"]
    S, cx, cy = cam_crop(u, face, zoom)
    ccx, ccy = CORNERS[u.get("corner", "TR")]
    inputs, fc = [], []
    idx = 0

    def add(a):
        nonlocal idx
        inputs.extend(a)
        idx += 1
        return idx - 1

    if u["screen"] is None:
        c = add(["-ss", f'{u["cam"]["ms"]:.3f}', "-t", f"{dur:.4f}", "-i", cam_src])
        fc.append(f"[{c}:v:1]fps={FPS},crop=1280:720:0:0,scale=1920:1080:flags=bicubic,format=yuv420p[out]")
    else:
        if u["card"] is None:
            sp = PROJ + "/" + u["screen"]["file"]
            # .trec screen stream only emits frames when the screen changes: seek M s early so the last
            # frame before the cut point is decoded, then hold/trim (prevents black/empty lead-in frames)
            M = min(3.2, u["screen"]["ms"])
            s = add(["-ss", f'{u["screen"]["ms"] - M:.3f}', "-t", f"{dur + M:.4f}", "-i", sp])
        c = add(["-ss", f'{u["cam"]["ms"]:.3f}', "-t", f"{dur:.4f}", "-i", cam_src])
        base_png = os.path.join(A, "plate.png") if u["card"] is None else u["card"]
        pl = add(["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.4f}", "-i", base_png])
        ms_ = add(["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.4f}", "-i", os.path.join(A, "mask_screen.png")])
        rg = add(["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.4f}", "-i", os.path.join(A, "ring.png")])
        mc = add(["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.4f}", "-i", os.path.join(A, "mask_cam.png")])
        inner = CAM_D - 2 * RING
        if u["card"] is None:
            fc.append(f"[{s}:v:0]fps={FPS}:start_time=0,trim=start={M:.4f}:duration={dur:.4f},setpts=PTS-STARTPTS,scale={SW}:{SH}:flags=bicubic,format=rgba[sc]")
            fc.append(f"[{ms_}:v]format=gray[sm]")
            fc.append("[sc][sm]alphamerge[sr]")
            fc.append(f"[{pl}:v]format=rgba[pl2]")
            fc.append(f"[pl2][sr]overlay={SX}:{SY}:format=auto[b1]")
        else:
            fc.append(f"[{pl}:v]format=rgba[b1]")
        fc.append(f"[{c}:v:1]fps={FPS},crop={S}:{S}:{cx}:{cy},scale={inner}:{inner}:flags=bicubic,format=rgba[cc]")
        fc.append(f"[{mc}:v]format=gray[cm]")
        fc.append("[cc][cm]alphamerge[cr]")
        fc.append(f"[{rg}:v]format=rgba[rg2]")
        fc.append(f"[b1][rg2]overlay={ccx - CAM_D // 2 - PAD}:{ccy - CAM_D // 2 - PAD}:format=auto[b2]")
        fc.append(f"[b2][cr]overlay={ccx - inner // 2}:{ccy - inner // 2}:format=auto,format=yuv420p[out]")
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[out]", "-an",
           "-r", str(FPS), "-t", f"{dur:.4f}", "-c:v", ENC[0]] + ENC[1:] + ["-g", str(FPS), "-pix_fmt", "yuv420p", vid]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        return i, "VIDEO FAIL " + r.stderr.decode("utf8", "ignore")[-400:]
    fade = 0.012
    acmd = ["ffmpeg", "-v", "error", "-y", "-ss", f'{u["cam"]["ms"]:.3f}', "-t", f"{dur:.4f}", "-i", cam_src, "-map", "0:a:0",
            "-ar", "48000", "-ac", "2", "-af", f"afade=t=in:d={fade},afade=t=out:st={max(0, dur - fade):.4f}:d={fade},apad,atrim=0:{dur:.4f}",
            "-c:a", "pcm_s16le", aud]
    r = subprocess.run(acmd, capture_output=True)
    if r.returncode != 0:
        return i, "AUDIO FAIL " + r.stderr.decode("utf8", "ignore")[-300:]
    return i, "ok"


ENC = ["libx264", "-preset", "veryfast", "-crf", "18", "-threads", "4"]


def main():
    args = sys.argv[1:]
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else None
    only = set(int(x) for x in args[args.index("--only") + 1].split(",")) if "--only" in args else None
    jobs = int(args[args.index("--jobs") + 1]) if "--jobs" in args else 2
    outdir = os.path.join(BASE, "units")
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(os.path.join(BASE, "uaudio"), exist_ok=True)
    face = load("face-track.json", {})
    units = build_units()
    cc_path = os.path.join(BASE, "corners.json")
    cache = json.load(open(cc_path)) if os.path.exists(cc_path) else {}
    prev, last_clip = None, None
    for u in units:
        ck = (f'{u["screen"]["file"]}@{u["screen"]["ms"]:.2f}+{u["dur"]:.2f}' if u["screen"] else "none") + ("#card" if u["card"] else "")
        if ck in cache:
            c = cache[ck]
        else:
            c, d = pick_corner(u, prev if u["clip"] == last_clip else None)
            cache[ck] = c
        u["corner"] = c
        prev, last_clip = c, u["clip"]
        u["zoom"] = 1.0 if (u["id"] % 2 == 0) else 1.16
        u["key"] = unit_key(u, u["zoom"])
    json.dump(cache, open(cc_path, "w"))
    from collections import Counter
    print("corners", dict(Counter(u["corner"] for u in units)), flush=True)
    json.dump(units, open(os.path.join(BASE, "units.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(units), "units; final duration", units[-1]["f1"], "s", flush=True)
    if "--plan-only" in args:
        print("plan only", flush=True)
        return
    todo = [u for u in units if (only is None or u["id"] in only)]
    if limit:
        todo = todo[:limit]
    # skip finished
    todo = [u for u in todo if not (os.path.exists(os.path.join(outdir, f"{u['key']}.mp4")) and os.path.exists(os.path.join(BASE, "uaudio", f"{u['key']}.wav")) and "--force" not in args)]
    done = 0
    with cf.ThreadPoolExecutor(jobs) as ex:
        for i, st in ex.map(lambda u: render_unit(u, face, outdir), todo):
            done += 1
            if st != "ok":
                print("unit", i, st, flush=True)
            elif done % 10 == 0:
                print(f"{done}/{len(todo)}", flush=True)
    print("render done", flush=True)


if __name__ == "__main__":
    main()
