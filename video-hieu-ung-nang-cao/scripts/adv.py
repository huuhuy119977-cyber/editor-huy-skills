#!/usr/bin/env python
"""Hiệu ứng dựng nâng cao bằng ffmpeg (hình + tiếng đồng bộ).
 Thời gian:
  adv.py speed   in out --from 5 --to 9 --factor 2        tăng/giảm tốc một đoạn (0.25-4x)
  adv.py ramp    in out --from 5 --to 9 --f0 1 --f1 3     speed ramp mượt (tốc độ đổi dần)
  adv.py freeze  in out --at 7.5 --dur 1.2                đóng băng khung hình (tiếng im)
  adv.py reverse in out --from 5 --to 8                   phát ngược một đoạn (tiếng ngược)
  adv.py loop    in out --from 5 --to 6.5 --times 3       lặp một đoạn
  adv.py jlcut   A.mp4 B.mp4 out --lead 0.6 --mode j|l    nối A→B, tiếng B vào trước hình (J) hoặc tiếng A kéo sang hình B (L)
 Ghép lớp:
  adv.py split   in1 in2 out [--layout v|h]               chia đôi khung hình (tiếng của in1)
  adv.py pip     main small out [--pos br|tr|tl|bl] [--scale 0.3] [--from 0 --to 99]
  adv.py chroma  fg bg out [--color 0x00ff00 --sim 0.18 --blend 0.08]   tách nền xanh, ghép lên bg (ảnh/video)
  adv.py beforeafter before after out [--dur 4]           so sánh trước/sau: thanh trượt quét ngang
Tiếng/hình giữ đồng bộ. Xuất h264 crf 18 + aac. Cần ffmpeg trong PATH.
"""
import argparse, json, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def info(v):
    j = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", v]).stdout)
    s = next(x for x in j["streams"] if x["codec_type"] == "video"); n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], round(float(n) / float(d)), float(j["format"]["duration"]), any(x["codec_type"] == "audio" for x in j["streams"])

def encode(cmd_in, fc, vmap, amap, out):
    cmd = ["ffmpeg", "-v", "error", "-y"] + cmd_in + ["-filter_complex", fc, "-map", vmap]
    if amap: cmd += ["-map", amap, "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    r = run(cmd)
    if r.returncode: sys.exit("ffmpeg lỗi:\n" + r.stderr[-1800:])
    print("Xong ->", out)

def atempo(f):
    ch = []
    while f > 2.0: ch.append("atempo=2.0"); f /= 2.0
    while f < 0.5: ch.append("atempo=0.5"); f /= 0.5
    ch.append(f"atempo={f:.4f}"); return ",".join(ch)

def timeline(src, out, parts):
    """parts: danh sách {s,e,kind(speed|freeze|reverse),f,dur} -> nối lại theo thứ tự, hình + tiếng đồng bộ."""
    W, H, fps, dur, has_a = info(src)
    fc, labels = [], ""
    for i, p in enumerate(parts):
        s, e, k = p["s"], p["e"], p.get("kind", "speed")
        vf = f"fps={fps},setsar=1,format=yuv420p"
        if k == "speed":
            f = p.get("f", 1.0)
            fc.append(f"[0:v]trim={s}:{e},setpts=(PTS-STARTPTS)/{f},{vf}[v{i}]")
            if has_a: fc.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,{atempo(f)},aresample=48000,aformat=channel_layouts=stereo[a{i}]")
        elif k == "reverse":
            fc.append(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS,reverse,{vf}[v{i}]")
            if has_a: fc.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,areverse,aresample=48000,aformat=channel_layouts=stereo[a{i}]")
        else:  # freeze: giữ 1 khung trong p['dur'] giây
            n = max(1, int(round(p["dur"] * fps)))
            fc.append(f"[0:v]trim={s}:{s + 1.0 / fps},setpts=PTS-STARTPTS,loop=loop={n}:size=1:start=0,trim=duration={p['dur']},setpts=PTS-STARTPTS,{vf}[v{i}]")
            if has_a: fc.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={p['dur']},asetpts=PTS-STARTPTS[a{i}]")
        labels += f"[v{i}]" + (f"[a{i}]" if has_a else "")
    fc.append(f"{labels}concat=n={len(parts)}:v=1:a={1 if has_a else 0}[V]" + ("[A]" if has_a else ""))
    encode(["-i", src], ";".join(fc), "[V]", "[A]" if has_a else None, out)

def cmd_speed(a):
    _, _, _, d, _ = info(a.src); s, e = a.start, min(a.end, d)
    P = []
    if s > 0: P.append(dict(s=0, e=s, f=1))
    P.append(dict(s=s, e=e, f=a.factor))
    if e < d - 0.05: P.append(dict(s=e, e=d, f=1))
    timeline(a.src, a.out, P)

def cmd_ramp(a):
    _, _, _, d, _ = info(a.src); s, e = a.start, min(a.end, d); N = 10
    P = [dict(s=0, e=s, f=1)] if s > 0 else []
    for i in range(N):
        t0, t1 = s + (e - s) * i / N, s + (e - s) * (i + 1) / N
        f = a.f0 + (a.f1 - a.f0) * (i + 0.5) / N
        P.append(dict(s=round(t0, 3), e=round(t1, 3), f=round(f, 3)))
    if e < d - 0.05: P.append(dict(s=e, e=d, f=1))
    timeline(a.src, a.out, P)

def cmd_freeze(a):
    _, _, _, d, _ = info(a.src)
    P = [dict(s=0, e=a.at, f=1), dict(s=a.at, e=a.at, kind="freeze", dur=a.dur), dict(s=a.at, e=d, f=1)]
    timeline(a.src, a.out, [p for p in P if p["e"] - p["s"] > 0 or p.get("kind") == "freeze"])

def cmd_reverse(a):
    _, _, _, d, _ = info(a.src); s, e = a.start, min(a.end, d)
    P = ([dict(s=0, e=s, f=1)] if s > 0 else []) + [dict(s=s, e=e, kind="reverse")] + ([dict(s=e, e=d, f=1)] if e < d - 0.05 else [])
    timeline(a.src, a.out, P)

def cmd_loop(a):
    _, _, _, d, _ = info(a.src); s, e = a.start, min(a.end, d)
    P = ([dict(s=0, e=s, f=1)] if s > 0 else []) + [dict(s=s, e=e, f=1)] * a.times + ([dict(s=e, e=d, f=1)] if e < d - 0.05 else [])
    timeline(a.src, a.out, P)

def cmd_jlcut(a):
    W, H, fps, dA, hasA = info(a.A); W2, H2, _, dB, hasB = info(a.B); L = a.lead
    if not (hasA and hasB): sys.exit("Cả hai clip cần có tiếng")
    norm = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={fps},setsar=1,format=yuv420p"
    af = "aresample=48000,aformat=channel_layouts=stereo"
    if a.mode == "j":   # tiếng B vào trước L giây; hình B bắt đầu từ giây L của B
        fc = (f"[0:v]{norm}[v0];[1:v]trim={L},setpts=PTS-STARTPTS,{norm}[v1];"
              f"[0:a]atrim=0:{dA - L},asetpts=PTS-STARTPTS,{af}[a0];[1:a]asetpts=PTS-STARTPTS,{af}[a1];"
              f"[a0][a1]concat=n=2:v=0:a=1[A];[v0][v1]concat=n=2:v=1:a=0[V]")
    else:               # tiếng A kéo dài thêm L giây trên hình B; hình A cắt sớm L giây
        fc = (f"[0:v]trim=0:{dA - L},setpts=PTS-STARTPTS,{norm}[v0];[1:v]{norm}[v1];"
              f"[0:a]asetpts=PTS-STARTPTS,{af}[a0];[1:a]atrim={L},asetpts=PTS-STARTPTS,{af}[a1];"
              f"[a0][a1]concat=n=2:v=0:a=1[A];[v0][v1]concat=n=2:v=1:a=0[V]")
    encode(["-i", a.A, "-i", a.B], fc, "[V]", "[A]", a.out)

def cmd_split(a):
    W, H, fps, d, hasA = info(a.in1); lay = a.layout
    w2, h2 = (W, H // 2) if lay == "v" else (W // 2, H)
    stack = "vstack" if lay == "v" else "hstack"
    fc = (f"[0:v]scale={w2}:{h2}:force_original_aspect_ratio=increase,crop={w2}:{h2},setsar=1[a];"
          f"[1:v]scale={w2}:{h2}:force_original_aspect_ratio=increase,crop={w2}:{h2},setsar=1[b];[a][b]{stack}=inputs=2,fps={fps},format=yuv420p[V]")
    cmd_in = ["-i", a.in1, "-i", a.in2]
    encode(cmd_in, fc + (";[0:a]anull[A]" if hasA else ""), "[V]", "[A]" if hasA else None, a.out)

def cmd_pip(a):
    W, H, fps, d, hasA = info(a.main); w = int(W * a.scale) // 2 * 2
    pos = {"br": f"W-w-{int(W * .04)}:H-h-{int(H * .18)}", "tr": f"W-w-{int(W * .04)}:{int(H * .06)}",
           "tl": f"{int(W * .04)}:{int(H * .06)}", "bl": f"{int(W * .04)}:H-h-{int(H * .18)}"}[a.pos]
    fc = (f"[1:v]scale={w}:-2,setsar=1,pad=iw+12:ih+12:6:6:color=white[p];"
          f"[0:v][p]overlay={pos}:enable='between(t,{a.start},{a.end})':shortest=1,format=yuv420p[V]")  # small lặp vô hạn -> kết thúc theo main
    encode(["-i", a.main, "-stream_loop", "-1", "-i", a.small], fc + (";[0:a]anull[A]" if hasA else ""), "[V]", "[A]" if hasA else None, a.out)

def cmd_chroma(a):
    W, H, fps, d, hasA = info(a.fg)
    bg_in = ["-stream_loop", "-1", "-i", a.bg] if a.bg.lower().endswith((".mp4", ".mov", ".mkv")) else ["-loop", "1", "-framerate", str(fps), "-i", a.bg]
    fc = (f"[0:v]chromakey={a.color}:{a.sim}:{a.blend},format=yuva420p[fg];"
          f"[1:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[bg];[bg][fg]overlay=shortest=1,format=yuv420p[V]")
    encode(["-i", a.fg] + bg_in, fc + (";[0:a]anull[A]" if hasA else ""), "[V]", "[A]" if hasA else None, a.out)

def cmd_beforeafter(a):
    W, H, fps, d, _ = info(a.after); D = a.dur
    fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[bef];"
          f"[1:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[aft];"
          f"[bef]fps={fps},format=yuv420p[b2];[aft]fps={fps},format=yuv420p[a2];"
          f"[b2][a2]xfade=transition=wiperight:duration={D}:offset=0.5,format=yuv420p[V]")  # quét trước -> sau từ trái sang phải
    encode(["-i", a.before, "-i", a.after], fc, "[V]", None, a.out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    def P(name, args, kw=None):
        p = sp.add_parser(name)
        for x in args: p.add_argument(x)
        for k, v in (kw or {}).items(): p.add_argument("--" + k, **v)
        return p
    rng = {"from": dict(dest="start", type=float, required=True), "to": dict(dest="end", type=float, required=True)}
    P("speed", ["src", "out"], {**rng, "factor": dict(type=float, required=True)})
    P("ramp", ["src", "out"], {**rng, "f0": dict(type=float, default=1.0), "f1": dict(type=float, default=3.0)})
    P("freeze", ["src", "out"], {"at": dict(type=float, required=True), "dur": dict(type=float, default=1.0)})
    P("reverse", ["src", "out"], rng)
    P("loop", ["src", "out"], {**rng, "times": dict(type=int, default=2)})
    P("jlcut", ["A", "B", "out"], {"lead": dict(type=float, default=0.6), "mode": dict(default="j", choices=["j", "l"])})
    P("split", ["in1", "in2", "out"], {"layout": dict(default="v", choices=["v", "h"])})
    P("pip", ["main", "small", "out"], {"pos": dict(default="br", choices=["br", "tr", "tl", "bl"]), "scale": dict(type=float, default=0.3),
                                          "from": dict(dest="start", type=float, default=0), "to": dict(dest="end", type=float, default=9999)})
    P("chroma", ["fg", "bg", "out"], {"color": dict(default="0x00ff00"), "sim": dict(type=float, default=0.18), "blend": dict(type=float, default=0.08)})
    P("beforeafter", ["before", "after", "out"], {"dur": dict(type=float, default=4.0)})
    a = ap.parse_args()
    globals()["cmd_" + a.c](a)

if __name__ == "__main__":
    main()
