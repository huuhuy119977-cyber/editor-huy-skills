"""Stage B: concat units -> base_full.mp4, overlay chunks, audio assembly (loudnorm), final mux.
usage: python compose.py [--chunk 45] [--range f0,f1] [--out name.mp4] [--skip-base] [--jobs 3]
--range renders only a final-time window (for previews)
"""
import json, os, subprocess, sys, concurrent.futures as cf, re
BASE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "4", "-pix_fmt", "yuv420p", "-g", "30"]


def run(cmd, what):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        print("FAIL", what, r.stderr.decode("utf8", "ignore")[-600:], flush=True)
        sys.exit(1)
    return r


def concat_units(units, listfile, out, kind="video"):
    with open(listfile, "w", encoding="utf-8") as f:
        for u in units:
            p = os.path.join(BASE, "units" if kind == "video" else "uaudio", f"{u['key']}.{ 'mp4' if kind == 'video' else 'wav'}")
            f.write(f"file '{p.replace(chr(92), '/')}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", listfile, "-c", "copy", out], "concat " + kind)


def overlay_chain(events, c0, c1):
    """build filter graph pieces for a chunk [c0,c1) of final time. returns (inputs, filtergraph, last_label)"""
    inputs, fc = [], []
    prev = "[0:v]"
    k = 0
    # bottom gradient first (once per lower third)
    for ev in events:
        a_abs, b_abs = ev["f0"], ev["f1"]
        if b_abs <= c0 or a_abs >= c1:
            continue
        a = max(a_abs, c0) - c0
        b = min(b_abs, c1) - c0
        d = b - a
        fade_in = a_abs >= c0
        fade_out = b_abs <= c1
        k += 1
        idx = k
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{c1 - c0:.3f}", "-i", ev["png"]]
        fi = 0.28 if ev["anim"] != "fade" else 0.4
        fo = 0.22
        chain = f"[{idx}:v]format=rgba"
        if fade_in:
            chain += f",fade=t=in:st={a:.3f}:d={fi}:alpha=1"
        if fade_out and d > fi + fo:
            chain += f",fade=t=out:st={b - fo:.3f}:d={fo}:alpha=1"
        chain += f"[o{idx}]"
        fc.append(chain)
        x, y = ev["x"], ev["y"]
        if ev["anim"] == "slide" and fade_in:
            yexp = f"{y}+16*max(0\\,1-(t-{a:.3f})/{fi})"
        elif ev["anim"] == "rise" and fade_in:
            yexp = f"{y}+26*max(0\\,1-(t-{a:.3f})/{fi})"
        else:
            yexp = f"{y}"
        if ev.get("grad"):
            gi = k = k + 1
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{c1 - c0:.3f}", "-i", os.path.join(BASE, "assets", "grad.png")]
            gc = f"[{gi}:v]format=rgba"
            if fade_in:
                gc += f",fade=t=in:st={a:.3f}:d={fi}:alpha=1"
            if fade_out and d > fi + fo:
                gc += f",fade=t=out:st={b - fo:.3f}:d={fo}:alpha=1"
            gc += f"[g{gi}]"
            fc.append(gc)
            fc.append(f"{prev}[g{gi}]overlay=0:{1080 - 330}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[vg{gi}]")
            prev = f"[vg{gi}]"
        fc.append(f"{prev}[o{idx}]overlay=x={x}:y='{yexp}':eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{idx}]")
        prev = f"[v{idx}]"
    return inputs, fc, prev


def render_chunk(args):
    ci, c0, c1, events, base, outdir = args
    out = os.path.join(outdir, f"c{ci:04d}.mp4")
    if os.path.exists(out) and "--force" not in sys.argv:
        return ci
    inputs, fc, last = overlay_chunk_inputs(events, c0, c1)
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{c0:.3f}", "-t", f"{c1 - c0:.3f}", "-i", base] + inputs
    if fc:
        cmd += ["-filter_complex", ";".join(fc), "-map", last]
    else:
        cmd += ["-map", "0:v"]
    cmd += ["-an", "-r", str(FPS), "-t", f"{c1 - c0:.3f}"] + ENC + [out]
    run(cmd, f"chunk {ci}")
    return ci


def overlay_chunk_inputs(events, c0, c1):
    return overlay_chain(events, c0, c1)


def main():
    a = sys.argv
    chunk = float(a[a.index("--chunk") + 1]) if "--chunk" in a else 45.0
    rng = [float(x) for x in a[a.index("--range") + 1].split(",")] if "--range" in a else None
    outname = a[a.index("--out") + 1] if "--out" in a else "final.mp4"
    jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 3
    units = json.load(open(os.path.join(BASE, "units.json"), encoding="utf-8"))
    events = json.load(open(os.path.join(BASE, "overlays.resolved.json"), encoding="utf-8")) if os.path.exists(os.path.join(BASE, "overlays.resolved.json")) else []
    events.sort(key=lambda e: (e["kind"] == "prog", e["f0"]))
    total = units[-1]["f1"]
    base = os.path.join(BASE, "base_full.mp4")
    if "--skip-base" not in a:
        concat_units(units, os.path.join(BASE, "list_v.txt"), base, "video")
        print("base concat ok", flush=True)
    r0, r1 = (rng if rng else (0.0, total))
    outdir = os.path.join(BASE, "chunks" if not rng else "chunks_preview")
    os.makedirs(outdir, exist_ok=True)
    if rng:
        for f in os.listdir(outdir):
            os.remove(os.path.join(outdir, f))
    tasks, ci, c = [], 0, r0
    while c < r1 - 1e-6:
        e = min(c + chunk, r1)
        tasks.append((ci, c, e, events, base, outdir))
        ci += 1
        c = e
    done = 0
    with cf.ThreadPoolExecutor(jobs) as ex:
        for _ in ex.map(render_chunk, tasks):
            done += 1
            if done % 5 == 0:
                print(f"chunks {done}/{len(tasks)}", flush=True)
    lst = os.path.join(BASE, "list_c.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for t in tasks:
            f.write(f"file '{os.path.join(outdir, 'c%04d.mp4' % t[0]).replace(chr(92), '/')}'\n")
    vid = os.path.join(BASE, "video_only.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], "concat chunks")
    print("video ok", flush=True)
    # audio
    aud = os.path.join(BASE, "audio_final.m4a")
    if not rng and ("--skip-audio" not in a):
        build_audio(units, aud)
    if rng:
        # window audio from final audio if exists
        if os.path.exists(aud):
            run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-ss", f"{r0:.3f}", "-t", f"{r1 - r0:.3f}", "-i", aud, "-map", "0:v", "-map", "1:a", "-c", "copy", "-shortest", os.path.join(BASE, outname)], "mux preview")
        else:
            os.replace(vid, os.path.join(BASE, outname))
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", os.path.join(BASE, outname)], "mux")
    print("DONE", outname, flush=True)


def build_audio(units, out):
    wav = os.path.join(BASE, "audio_concat.wav")
    concat_units(units, os.path.join(BASE, "list_a.txt"), wav, "audio")
    # pass 1 loudnorm measure
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True)
    txt = p.stderr.decode("utf8", "ignore")
    j = json.loads(txt[txt.rindex("{"):txt.rindex("}") + 1])
    af = (f"highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,"
          f"alimiter=limit=0.5:attack=5:release=50:level=disabled")
    run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", out], "loudnorm")
    print("audio ok", j["input_i"], "->", -14, flush=True)


if __name__ == "__main__":
    main()
