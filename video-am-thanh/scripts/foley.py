#!/usr/bin/env python
"""Foley/SFX: tạo âm thanh mô phỏng bằng code (không cần thư viện âm thanh, không bản quyền) và đặt đúng mốc thời gian.
  foley.py list
  foley.py make   type out.wav [--dur 0.6]                 tạo một âm thanh lẻ
  foley.py place  in.mp4 events.json out.mp4 [--master -14]   chèn các âm thanh vào video (hình giữ nguyên)
events.json: [{"t":1.2,"type":"whoosh","gain":-9},{"t":3.4,"type":"footstep","gain":-12},{"t":5,"type":"riser","dur":1.5}]
Loại: whoosh hit click pop riser knock footstep ding swipe typing drop
"""
import argparse, json, os, subprocess, sys, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SR = 44100
rng = np.random.default_rng(7)

def env(n, a=0.01, d=0.2, curve=3.0):
    t = np.linspace(0, 1, n); e = np.minimum(t / max(a, 1e-4) * 1.0, 1.0) * np.exp(-curve * t / max(d, 1e-3) * 0.2); return e

def lp(x, k):  # lọc thông thấp đơn giản
    if k <= 1: return x
    c = np.cumsum(np.insert(x, 0, 0)); return (c[k:] - c[:-k]) / k

def noise(n): return rng.standard_normal(n).astype(np.float32)

def synth(kind, dur=None):
    if kind == "whoosh":
        n = int(SR * (dur or 0.7)); x = noise(n); t = np.linspace(0, 1, n)
        out = np.zeros(n, np.float32)
        for k, w in ((40, 0.5), (12, 0.3), (4, 0.2)):  # quét tần số thấp -> cao qua trộn các bộ lọc
            seg = np.pad(lp(x, k), (0, k - 1)) if k > 1 else x
            out += w * seg[:n]
        return out * np.sin(np.pi * t) ** 2 * 1.8
    if kind == "swipe":
        n = int(SR * (dur or 0.35)); t = np.linspace(0, 1, n); x = noise(n); x = np.pad(lp(x, 6), (0, 5))[:n]
        return x * np.sin(np.pi * t) ** 1.5 * 2.2
    if kind == "hit":
        n = int(SR * (dur or 0.5)); t = np.arange(n) / SR; f = 90 * np.exp(-6 * t) + 45
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-7 * t) + 0.35 * noise(n) * np.exp(-40 * t)).astype(np.float32) * 1.4
    if kind == "click":
        n = int(SR * (dur or 0.06)); t = np.arange(n) / SR; return (noise(n) * np.exp(-180 * t) + 0.6 * np.sin(2 * np.pi * 2400 * t) * np.exp(-220 * t)).astype(np.float32)
    if kind == "pop":
        n = int(SR * (dur or 0.16)); t = np.arange(n) / SR; f = 500 * np.exp(-25 * t) + 180; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-22 * t)).astype(np.float32) * 1.2
    if kind == "riser":
        n = int(SR * (dur or 1.5)); t = np.linspace(0, 1, n); f = 200 + 2800 * t ** 2
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + noise(n) * 0.25 * t
        return (s * t ** 1.5).astype(np.float32)
    if kind == "knock":
        n = int(SR * (dur or 0.22)); t = np.arange(n) / SR; one = np.sin(2 * np.pi * 150 * t) * np.exp(-30 * t) + 0.4 * noise(n) * np.exp(-90 * t)
        out = np.zeros(int(SR * 0.45), np.float32); out[:n] += one; out[int(SR * 0.2):int(SR * 0.2) + n] += one[:len(out) - int(SR * 0.2)][:n] * 0.9; return out
    if kind == "footstep":
        n = int(SR * (dur or 0.25)); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 70 * t) * np.exp(-26 * t) + 0.5 * np.pad(lp(noise(n), 10), (0, 9))[:n] * np.exp(-30 * t)).astype(np.float32) * 1.3
    if kind == "ding":
        n = int(SR * (dur or 1.2)); t = np.arange(n) / SR; return ((np.sin(2 * np.pi * 1320 * t) + 0.5 * np.sin(2 * np.pi * 1980 * t) + 0.25 * np.sin(2 * np.pi * 2640 * t)) * np.exp(-3.2 * t) * 0.35).astype(np.float32)
    if kind == "typing":
        n = int(SR * (dur or 1.0)); out = np.zeros(n, np.float32); pos = 0.0
        while pos < dur if dur else pos < 1.0:
            k = synth("click"); i = int(pos * SR)
            if i + len(k) > n: break
            out[i:i + len(k)] += k * rng.uniform(0.6, 1.0); pos += rng.uniform(0.07, 0.17)
        return out
    if kind == "drop":
        n = int(SR * (dur or 0.9)); t = np.arange(n) / SR; f = 400 * np.exp(-4 * t) + 40; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-3.5 * t)).astype(np.float32)
    sys.exit(f"Không có loại '{kind}'")

KINDS = ["whoosh", "hit", "click", "pop", "riser", "knock", "footstep", "ding", "swipe", "typing", "drop"]

def norm(x):
    p = float(np.max(np.abs(x)) + 1e-9); return (x / p * 0.9).astype(np.float32)

def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

def cmd_place(src, ev_json, out, master):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
    ev = json.load(open(ev_json, encoding="utf-8-sig")); track = np.zeros(int(SR * (dur + 2)), np.float32)
    for e in ev:
        x = norm(synth(e["type"], e.get("dur"))) * (10 ** (e.get("gain", -10) / 20)); i = int(e["t"] * SR)
        if i < len(track): track[i:i + len(x)] += x[:len(track) - i]
    wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True); wav = os.path.join(wt, "foley_track.wav"); write_wav(wav, track[:int(SR * dur)])
    fc = f"[0:a]aresample=48000,aformat=channel_layouts=stereo[a];[1:a]aresample=48000,aformat=channel_layouts=stereo[f];[a][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.75:level=disabled[A]"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", wav, "-filter_complex", fc, "-map", "0:v", "-map", "[A]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    os.remove(wav)
    if r.returncode: sys.exit(r.stderr[-800:])
    print(f"Xong -> {out} ({len(ev)} âm thanh). Chuẩn âm lượng cuối: video-am-thanh audio.py master.")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
    sp.add_parser("list"); p = sp.add_parser("make"); p.add_argument("type"); p.add_argument("out"); p.add_argument("--dur", type=float)
    p = sp.add_parser("place"); p.add_argument("src"); p.add_argument("events"); p.add_argument("out"); p.add_argument("--master", type=float, default=-14)
    a = ap.parse_args()
    if a.c == "list": print(", ".join(KINDS))
    elif a.c == "make": write_wav(a.out, norm(synth(a.type, a.dur))); print("Xong ->", a.out)
    else: cmd_place(a.src, a.events, a.out, a.master)

if __name__ == "__main__":
    main()
