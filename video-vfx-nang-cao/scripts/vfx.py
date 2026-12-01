#!/usr/bin/env python
"""VFX & chuyển động nâng cao bằng ffmpeg: motion blur, glitch, rung máy, vignette, hiệu ứng tia sáng, hạt phim, logo animation, parallax.
  vfx.py motionblur in out [--frames 3]
  vfx.py glitch     in out --t0 2 --t1 2.6 [--amp 10]
  vfx.py shake      in out --t0 3 --t1 4 [--amp 14]
  vfx.py vignette   in out [--strength 0.6]
  vfx.py leak       in out --t0 1 --t1 3 [--color ffb060]
  vfx.py grain      in out [--amount 12]
  vfx.py logo       in out --logo logo.png --t0 0.5 --t1 4 [--pos tr|tl|br|bl|center] [--size 0.2] [--anim pop|fade|slide]
  vfx.py parallax   in out [--mask mask.mp4] [--amp 22] [--bg-zoom 1.1]     tách người khỏi nền (RVM), nền trôi chậm, người ngược chiều
Hình đổi, tiếng giữ nguyên. Ghi file mới (không sửa file gốc). Làm việc trên ổ D (TMP/TEMP -> D).
"""
import argparse, json, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SK = os.environ.get("SKILLS_AI") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def probe(v):
    j = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", v]).stdout)
    s = j["streams"][0]; n, d = s["r_frame_rate"].split("/"); return s["width"], s["height"], float(n) / float(d), float(j["format"]["duration"])

def enc(inputs, fc, out, vmap="[V]"):
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", vmap, "-map", "0:a?", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                                                       "-pix_fmt", "yuv420p", "-c:a", "copy", out]
    r = run(cmd)
    if r.returncode: sys.exit("ffmpeg lỗi:\n" + r.stderr[-1500:])
    print("Xong ->", out)

def c_motionblur(a):
    w = {2: "1 1", 3: "1 2 1", 4: "1 2 2 1", 5: "1 2 3 2 1"}[max(2, min(5, a.frames))]
    enc(["-i", a.src], f"[0:v]tmix=frames={a.frames}:weights='{w}',format=yuv420p[V]", a.out)

def c_glitch(a):
    e = f"between(t,{a.t0},{a.t1})"
    A = a.amp
    fc = (f"[0:v]rgbashift=rh={A}:bh=-{A}:gv={A // 2}:enable='{e}',noise=alls=35:allf=t:enable='{e}',"
          f"hue=h='if({e},40*sin(t*90),0)':enable='{e}',format=yuv420p[V]")
    enc(["-i", a.src], fc, a.out)

def c_shake(a):
    W, H, fps, d = probe(a.src); A = a.amp
    sx = f"if(between(t,{a.t0},{a.t1}),{A}*sin(t*53)+{A}*0.5*sin(t*97),0)"; sy = f"if(between(t,{a.t0},{a.t1}),{A}*cos(t*61)+{A}*0.5*sin(t*83),0)"
    pad = int(A * 3)
    fc = (f"[0:v]scale={W + pad * 2}:{H + pad * 2},crop={W}:{H}:x='{pad}+({sx})':y='{pad}+({sy})',setsar=1,format=yuv420p[V]")
    enc(["-i", a.src], fc, a.out)

def c_vignette(a):
    enc(["-i", a.src], f"[0:v]vignette=angle={0.35 + 0.5 * a.strength:.3f},format=yuv420p[V]", a.out)

def c_leak(a):
    W, H, fps, d = probe(a.src); L = round(a.t1 - a.t0, 3); col = a.color.lstrip("#")
    fc = (f"gradients=s={W}x{H}:c0=0x{col}d0:c1=0x{col}00:type=radial:x0={int(W * 0.85)}:y0={int(H * 0.15)}:x1={int(W * 0.1)}:y1={int(H * 0.9)}:d={L}:r={fps:.3f},"
          f"format=rgba,fade=t=in:st=0:d={min(0.5, L / 3)}:alpha=1,fade=t=out:st={max(0, L - 0.6)}:d=0.6:alpha=1,setpts=PTS-STARTPTS+{a.t0}/TB[l];"
          f"[0:v][l]overlay=0:0:enable='between(t,{a.t0},{a.t1})',format=yuv420p[V]")
    enc(["-i", a.src], fc, a.out)

def c_grain(a):
    enc(["-i", a.src], f"[0:v]noise=alls={a.amount}:allf=t+u,format=yuv420p[V]", a.out)

def c_logo(a):
    W, H, fps, d = probe(a.src); T0, T1 = a.t0, a.t1; lw = int(W * a.size); m = int(W * 0.04)
    base = {"tr": (f"W-w-{m}", f"{m}"), "tl": (f"{m}", f"{m}"), "br": (f"W-w-{m}", f"H-h-{m}"), "bl": (f"{m}", f"H-h-{m}"), "center": ("(W-w)/2", "(H-h)/2")}[a.pos]
    f = f"clip((t-{T0})/0.45,0,1)"
    if a.anim == "pop":
        # độ phóng: 0 -> 1.12 -> 1 (nảy), giữ tâm tại vị trí logo
        sc = f"({lw}*sin({f}*1.5708)*(1+0.12*sin({f}*3.1416)))"
        chain = f"[1:v]format=rgba,setpts=PTS-STARTPTS+{T0}/TB,scale=w='max(2,{sc})':h=-1:eval=frame[lg]"
        fc = f"{chain};[0:v][lg]overlay=x='{base[0]}':y='{base[1]}':enable='between(t,{T0},{T1})':eval=frame:shortest=1,format=yuv420p[V]"
    elif a.anim == "slide":
        chain = f"[1:v]scale={lw}:-1,format=rgba,fade=t=in:st=0:d=0.3:alpha=1,fade=t=out:st={max(0, T1 - T0 - 0.3)}:d=0.3:alpha=1,setpts=PTS-STARTPTS+{T0}/TB[lg]"
        fc = f"{chain};[0:v][lg]overlay=x='{base[0]}':y='({base[1]})-{int(H * 0.05)}*(1-{f})':enable='between(t,{T0},{T1})':shortest=1,format=yuv420p[V]"
    else:
        chain = f"[1:v]scale={lw}:-1,format=rgba,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st={max(0, T1 - T0 - 0.4)}:d=0.4:alpha=1,setpts=PTS-STARTPTS+{T0}/TB[lg]"
        fc = f"{chain};[0:v][lg]overlay=x='{base[0]}':y='{base[1]}':enable='between(t,{T0},{T1})':shortest=1,format=yuv420p[V]"
    enc(["-i", a.src, "-loop", "1", "-framerate", str(round(fps)), "-t", str(round(d, 2)), "-i", a.logo], fc, a.out)

def c_parallax(a):
    W, H, fps, d = probe(a.src); wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True)
    mask = a.mask
    if not mask:
        mask = os.path.join(wt, "parallax_mask.mp4")
        m = os.path.join(SK, "edit-video-toan-dien", "scripts", "text3d", "matte.py")
        print("Tách người (RVM, CPU, có thể vài phút)...", flush=True)
        r = subprocess.run([sys.executable, "-I", m, a.src, "-o", mask], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if not os.path.exists(mask) or os.path.getsize(mask) == 0: sys.exit("matte lỗi:\n" + (r.stdout + r.stderr)[-800:])
    A, Z = a.amp, a.bg_zoom; sw, sh = int(W * Z) // 2 * 2, int(H * Z) // 2 * 2; ox, oy = (sw - W) // 2, (sh - H) // 2
    pan = f"{ox}+{A}*sin(t*0.9)"; panf = f"-{A * 0.45:.1f}*sin(t*0.9)"
    # nền "sạch người": phủ vùng người (mở rộng) bằng bản nhoè mạnh trước khi trôi, để khi nền dịch không lộ bóng người thứ hai (ghosting)
    fc = (f"[0:v]split=3[v0][v1][v2];"
          f"[1:v]scale={W}:{H},format=gray,split=2[mk1][mk2];"
          f"[mk1]gblur=sigma=6,lut=y='clip(val*3-60,0,255)'[md];"
          f"[v1]gblur=sigma=22,format=rgba[bl];[bl][md]alphamerge[smudge];"
          f"[v0]format=rgba[v0a];[v0a][smudge]overlay=0:0[bgflat];"
          f"[bgflat]scale={sw}:{sh},crop={W}:{H}:x='{pan}':y='{oy}',gblur=sigma=1.0,format=rgba[bg];"
          f"[v2]format=rgba[c];[c][mk2]alphamerge[fg];"
          f"[bg][fg]overlay=x='{panf}':y=0:format=auto,format=yuv420p[V]")
    enc(["-i", a.src, "-i", mask], fc, a.out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
    def P(n, extra):
        p = sp.add_parser(n); p.add_argument("src"); p.add_argument("out")
        for k, kw in extra.items(): p.add_argument("--" + k.replace("_", "-"), **kw)
    P("motionblur", {"frames": dict(type=int, default=3)})
    P("glitch", {"t0": dict(type=float, required=True), "t1": dict(type=float, required=True), "amp": dict(type=int, default=10)})
    P("shake", {"t0": dict(type=float, required=True), "t1": dict(type=float, required=True), "amp": dict(type=int, default=14)})
    P("vignette", {"strength": dict(type=float, default=0.6)})
    P("leak", {"t0": dict(type=float, required=True), "t1": dict(type=float, required=True), "color": dict(default="ffb060")})
    P("grain", {"amount": dict(type=int, default=12)})
    P("logo", {"logo": dict(required=True), "t0": dict(type=float, default=0.5), "t1": dict(type=float, default=4), "pos": dict(default="tr", choices=["tr", "tl", "br", "bl", "center"]),
               "size": dict(type=float, default=0.2), "anim": dict(default="pop", choices=["pop", "fade", "slide"])})
    P("parallax", {"mask": dict(), "amp": dict(type=int, default=22), "bg_zoom": dict(type=float, default=1.1)})
    a = ap.parse_args(); globals()["c_" + a.c](a)

if __name__ == "__main__":
    main()
