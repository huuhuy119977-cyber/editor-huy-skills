#!/usr/bin/env python
"""Chuyển động máy quay giả lập (pan/tilt/zoom theo đường đi) cho video hoặc ảnh tĩnh.
  cam.py path in out --keys keys.json          đường đi máy theo các mốc: [{"t":0,"cx":0.5,"cy":0.5,"zoom":1.0},{"t":4,"cx":0.7,"cy":0.4,"zoom":1.3,"ease":"inout"}]
  cam.py ken  in out --zoom 1.0:1.25 --from 0.5,0.5 --to 0.6,0.4 [--dur 5]   Ken Burns nhanh (ảnh -> video nếu in là ảnh)
  cam.py pan  in out --dir left|right|up|down [--amount 0.15] [--zoom 1.15]    lia máy ngang/dọc đều
cx,cy: tâm khung (tỉ lệ 0-1 của nguồn); zoom >= 1. Hình đổi, tiếng giữ nguyên (không đổi độ dài video).
"""
import argparse, json, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
def probe(v):
    j = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", v]).stdout)
    s = j["streams"][0]; n, d = s["r_frame_rate"].split("/"); return s["width"], s["height"], float(n) / float(d), float(j.get("format", {}).get("duration", 0) or 0)

EASE = {"linear": "{u}", "inout": "(3*{u}*{u}-2*{u}*{u}*{u})", "out": "(1-pow(1-{u},3))", "in": "pow({u},3)"}

def lerp_expr(keys, name):
    """Biểu thức ffmpeg theo t: nội suy từng đoạn giữa các mốc (có easing)."""
    parts = []
    for k0, k1 in zip(keys, keys[1:]):
        u = f"clip((t-{k0['t']})/{max(1e-6, k1['t'] - k0['t'])},0,1)"; e = EASE[k1.get("ease", "inout")].format(u=u)
        parts.append(f"between(t,{k0['t']},{k1['t']})*({k0[name]}+({k1[name]}-{k0[name]})*{e})")
    last = f"gt(t,{keys[-1]['t']})*{keys[-1][name]}"; first = f"lt(t,{keys[0]['t']})*{keys[0][name]}"
    return "+".join([first] + parts + [last])

def render(src, out, keys, is_image=False, dur=None):
    W, H, fps, d = probe(src); keys = sorted(keys, key=lambda k: k["t"])
    for k in keys: k.setdefault("zoom", 1.0); k.setdefault("cx", 0.5); k.setdefault("cy", 0.5)
    Z, CX, CY = lerp_expr(keys, "zoom"), lerp_expr(keys, "cx"), lerp_expr(keys, "cy")
    vf = (f"scale=w='trunc(iw*({Z})/2)*2':h='trunc(ih*({Z})/2)*2':eval=frame:flags=bicubic,"
          f"crop=w={W}:h={H}:x='clip(({CX})*in_w-{W}/2,0,in_w-{W})':y='clip(({CY})*in_h-{H}/2,0,in_h-{H})',setsar=1,format=yuv420p")
    cmd = ["ffmpeg", "-v", "error", "-y"] + (["-loop", "1", "-framerate", "30", "-t", str(dur or keys[-1]["t"]), "-i", src] if is_image else ["-i", src])
    cmd += ["-vf", vf, "-map", "0:v", "-map", "0:a?", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "copy", out]
    r = run(cmd)
    if r.returncode: sys.exit("ffmpeg lỗi:\n" + r.stderr[-1500:])
    print("Xong ->", out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("path"); p.add_argument("src"); p.add_argument("out"); p.add_argument("--keys", required=True)
    p = sp.add_parser("ken"); p.add_argument("src"); p.add_argument("out"); p.add_argument("--zoom", default="1.0:1.25"); p.add_argument("--from", dest="fr", default="0.5,0.5"); p.add_argument("--to", default="0.5,0.5"); p.add_argument("--dur", type=float)
    p = sp.add_parser("pan"); p.add_argument("src"); p.add_argument("out"); p.add_argument("--dir", default="right", choices=["left", "right", "up", "down"]); p.add_argument("--amount", type=float, default=0.15); p.add_argument("--zoom", type=float, default=1.15); p.add_argument("--dur", type=float)
    a = ap.parse_args()
    is_img = a.src.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    if a.c == "path": render(a.src, a.out, json.load(open(a.keys, encoding="utf-8-sig")), is_img)
    else:
        W, H, fps, d = probe(a.src); dur = a.dur or d or 5.0
        if a.c == "ken":
            z0, z1 = [float(x) for x in a.zoom.split(":")]; f = [float(x) for x in a.fr.split(",")]; t = [float(x) for x in a.to.split(",")]
            keys = [{"t": 0, "cx": f[0], "cy": f[1], "zoom": z0}, {"t": dur, "cx": t[0], "cy": t[1], "zoom": z1, "ease": "inout"}]
        else:
            dx, dy = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[a.dir]; m = a.amount / 2
            keys = [{"t": 0, "cx": 0.5 - dx * m, "cy": 0.5 - dy * m, "zoom": a.zoom}, {"t": dur, "cx": 0.5 + dx * m, "cy": 0.5 + dy * m, "zoom": a.zoom, "ease": "inout"}]
        render(a.src, a.out, keys, is_img, dur)

if __name__ == "__main__":
    main()
