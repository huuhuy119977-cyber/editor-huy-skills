#!/usr/bin/env python
"""Zoom in/out + chuyển cảnh.
  fx.py apply <video> <plan.json> <out.mp4>   zoom + chớp/dip/punch tại mốc cắt, KHÔNG đổi độ dài (an toàn để phủ chữ sau)
  fx.py xfade <video> <plan.json> <out.mp4>   chuyển cảnh xfade thật (slide/wipe/circle...), video NGẮN lại mỗi mối nối
  fx.py auto  <scenes.json> <plan.json> [--density 2] [--max 1.25]   gợi ý plan từ phân cảnh (rồi chỉnh tay)
plan.json:
 {"zooms":[{"t0":3,"t1":6,"to":1.25,"cx":0.5,"cy":0.4,"in":0.5,"out":0.5}],
  "transitions":[{"at":15.02,"type":"flash|dip|dipwhite|punch","dur":0.18}],   (apply)
  "cuts":[{"at":15.02,"type":"slideleft|wipeleft|circleopen|fadeblack|zoomin|dissolve|pixelize|...","dur":0.35}]}  (xfade)
"""
import argparse, json, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def probe(v):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
             "-of", "json", v])
    j = json.loads(r.stdout)
    s = j["streams"][0]; n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), float(j["format"]["duration"])

def smooth(e):
    return f"(clip({e},0,1)*clip({e},0,1)*(3-2*clip({e},0,1)))"

def env(z):
    ti, to = z.get("in", 0.5), z.get("out", 0.5)
    return smooth(f"min((t-{z['t0']})/{ti},({z['t1']}-t)/{to})")

def build_apply(plan, W, H):
    zooms = plan.get("zooms", [])
    trans = plan.get("transitions", [])
    z_terms = [f"({z.get('to', 1.2) - 1:.4f})*{env(z)}" for z in zooms]
    for tr in trans:  # punch = giật zoom tại điểm cắt rồi xả dần
        if tr["type"] == "punch":
            T, d = tr["at"], tr.get("dur", 0.35)
            z_terms.append(f"0.12*gte(t,{T})*clip(1-(t-{T})/{d},0,1)")
    parts = []
    if z_terms:
        Z = "1+" + "+".join(z_terms)
        cx = "0.5+" + "+".join([f"({z.get('cx', 0.5) - 0.5:.4f})*{env(z)}" for z in zooms] or ["0"])
        cy = "0.5+" + "+".join([f"({z.get('cy', 0.5) - 0.5:.4f})*{env(z)}" for z in zooms] or ["0"])
        parts.append(f"scale=w='trunc(iw*({Z})/2)*2':h='trunc(ih*({Z})/2)*2':eval=frame:flags=bicubic")
        parts.append(f"crop=w={W}:h={H}:x='clip(({cx})*in_w-{W}/2,0,in_w-{W})':y='clip(({cy})*in_h-{H}/2,0,in_h-{H})'")
    dips = [f"max(0,1-abs(t-{t['at']})/{t.get('dur', 0.18)})" for t in trans if t["type"] == "dip"]
    whites = [f"max(0,1-abs(t-{t['at']})/{t.get('dur', 0.18)})" for t in trans if t["type"] in ("flash", "dipwhite")]
    if dips:
        parts.append("eq=brightness='-(" + "+".join(dips) + ")':eval=frame")
    if whites:
        parts.append("eq=brightness='min(1,(" + "+".join(whites) + "))':eval=frame")
    parts.append(f"scale={W}:{H},setsar=1,format=yuv420p")
    return ",".join(parts)

def cmd_apply(v, plan_path, out):
    plan = json.load(open(plan_path, encoding="utf-8-sig"))
    W, H, fps, dur = probe(v)
    vf = build_apply(plan, W, H)
    r = run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", vf, "-map", "0:v", "-map", "0:a?", "-c:v", "libx264", "-preset", "medium",
             "-crf", "18", "-c:a", "copy", out])
    if r.returncode:
        sys.exit("ffmpeg lỗi:\n" + r.stderr[-1800:])
    print("Xong ->", out)

def cmd_xfade(v, plan_path, out):
    plan = json.load(open(plan_path, encoding="utf-8-sig"))
    cuts = sorted(plan.get("cuts", []), key=lambda c: c["at"])
    W, H, fps, dur = probe(v)
    if not cuts:
        sys.exit("Plan không có 'cuts'")
    edges = [0.0] + [c["at"] for c in cuts] + [dur]
    segs = [(edges[i], edges[i + 1]) for i in range(len(edges) - 1)]
    fc = []
    for i, (a, b) in enumerate(segs):
        fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={fps:.3f},format=yuv420p[v{i}]")
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}]")
    cur_v, cur_a, acc = "v0", "a0", segs[0][1] - segs[0][0]
    for i, c in enumerate(cuts, 1):
        d = min(c.get("dur", 0.35), (segs[i][1] - segs[i][0]) / 2, acc / 2)
        fc.append(f"[{cur_v}][v{i}]xfade=transition={c.get('type', 'fade')}:duration={d}:offset={round(acc - d, 3)}[x{i}]")
        fc.append(f"[{cur_a}][a{i}]acrossfade=d={d}[y{i}]")
        acc += (segs[i][1] - segs[i][0]) - d
        cur_v, cur_a = f"x{i}", f"y{i}"
    r = run(["ffmpeg", "-v", "error", "-y", "-i", v, "-filter_complex", ";".join(fc), "-map", f"[{cur_v}]", "-map", f"[{cur_a}]",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k", out])
    if r.returncode:
        sys.exit("ffmpeg lỗi:\n" + r.stderr[-1800:])
    print(f"Xong -> {out}  (ngắn lại {dur - acc:.2f}s do chồng mối nối; phủ chữ phải làm SAU bước này)")

def cmd_auto(scenes_json, out, density, mx):
    sc = json.load(open(scenes_json, encoding="utf-8-sig"))["scenes"]
    zooms, trans = [], []
    for i, s in enumerate(sc):
        if i % 2 == 1 and s["duration"] >= 3:  # cảnh chẵn: zoom vào (so le, không lạm dụng)
            zooms.append({"t0": round(s["start"] + 0.2, 2), "t1": round(s["end"] - 0.2, 2), "to": round(min(mx, 1.15 + 0.05 * (i % 3)), 2),
                          "cx": 0.5, "cy": 0.4})
        if i > 0:
            trans.append({"at": s["start"], "type": ["punch", "flash", "dip"][i % 3], "dur": 0.18})
    json.dump({"zooms": zooms, "transitions": trans[:: max(1, int(density))]}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Gợi ý {len(zooms)} zoom + {len(trans[::max(1, int(density))])} chuyển cảnh -> {out}")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    for n in ("apply", "xfade"):
        p = sp.add_parser(n); p.add_argument("video"); p.add_argument("plan"); p.add_argument("out")
    p = sp.add_parser("auto"); p.add_argument("scenes"); p.add_argument("out")
    p.add_argument("--density", type=float, default=1); p.add_argument("--max", type=float, default=1.25)
    a = ap.parse_args()
    if a.c == "apply": cmd_apply(a.video, a.plan, a.out)
    elif a.c == "xfade": cmd_xfade(a.video, a.plan, a.out)
    else: cmd_auto(a.scenes, a.out, a.density, a.max)

if __name__ == "__main__":
    main()
