#!/usr/bin/env python
"""Nhạc nền tự tạo (không bản quyền) + đặt SFX tự động theo mốc chữ/chuyển cảnh + sửa phụ đề theo từ điển + làm sạch voice-over.
  music.py gen  out.wav --dur 30 [--bpm 100] [--mood calm|upbeat|epic|dark] [--key C]    nhạc nền vòng lặp (hợp âm + bass + trống nhẹ)
  music.py sfx-auto items.json [plan_fx.json] --out events.json     tự đặt SFX: chữ hiện = pop/click, ảnh = swipe, chuyển cảnh = whoosh, flash = hit
  music.py srtfix words.json out_words.json [--dict fixes.json] [--srt out.srt]   sửa lỗi chính tả phụ đề theo từ điển + gắn cờ từ chưa chắc
  music.py vo-clean in.mp3|wav|m4a out.m4a [--min-gap 0.5]   cắt khoảng lặng dài trong voice-over + khử ồn + chuẩn âm (giữ nhịp thở 0.2s)
fixes.json: {"ten bi nghe sai":"EDITOR HUY", "claud code":"Claude Code"}  (khớp không phân biệt hoa thường/dấu)
"""
import argparse, json, os, re, subprocess, sys, unicodedata, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SR = 44100
SK = os.environ.get("SKILLS_AI") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
PROG = {"calm": [(0, "maj"), (5, "maj"), (9, "min"), (7, "maj")], "upbeat": [(0, "maj"), (7, "maj"), (9, "min"), (5, "maj")],
        "epic": [(9, "min"), (5, "maj"), (0, "maj"), (7, "maj")], "dark": [(9, "min"), (5, "maj"), (7, "maj"), (4, "min")]}

def freq(semi): return 440.0 * 2 ** ((semi - 9) / 12)  # semi: 0=C4

def tone(f, n, kind="sine", a=0.02, r=0.3):
    t = np.arange(n) / SR; ph = 2 * np.pi * f * t
    w = np.sin(ph) if kind == "sine" else (2 * ((f * t) % 1) - 1) * 0.6 + np.sin(ph) * 0.4
    e = np.minimum(t / a, 1) * np.minimum((n / SR - t) / r, 1); return (w * np.clip(e, 0, 1)).astype(np.float32)

def gen(dur, bpm, mood, key):
    root = NOTE.get(key.upper(), 0); spb = 60.0 / bpm; bar = spb * 4; n = int(dur * SR); out = np.zeros(n, np.float32); rng = np.random.default_rng(3)
    prog = PROG[mood]; nb = int(np.ceil(dur / bar))
    for b in range(nb):
        r, q = prog[b % len(prog)]; r += root; third = 3 if q == "min" else 4; chord = [r, r + third, r + 7]; t0 = int(b * bar * SR); L = int(bar * SR)
        for note in chord:  # pad
            x = tone(freq(note + 12 * 0), L, "saw" if mood in ("epic", "dark") else "sine", a=0.15, r=0.5) * 0.12; out[t0:t0 + L] += x[:max(0, min(L, n - t0))] if t0 < n else 0
        bass = tone(freq(r - 12), L, "sine", a=0.01, r=0.3) * 0.22; out[t0:t0 + L] += bass[:max(0, min(L, n - t0))] if t0 < n else 0
        for k in range(8 if mood == "upbeat" else 4):  # arpeggio
            step = int((bar / (8 if mood == "upbeat" else 4)) * SR); i = t0 + k * step; note = chord[k % 3] + 12; x = tone(freq(note), step, "sine", a=0.005, r=step / SR * 0.8) * 0.09
            if i < n: out[i:i + step] += x[:min(step, n - i)]
        for beat in range(4):  # kick nhẹ + hat
            i = t0 + int(beat * spb * SR)
            if i >= n: break
            kd = int(0.18 * SR); tt = np.arange(kd) / SR; kick = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-18 * tt) + 45) / SR) * np.exp(-9 * tt) * (0.28 if mood != "calm" else 0.12)
            out[i:i + kd] += kick[:min(kd, n - i)].astype(np.float32)
            if mood in ("upbeat", "epic"):
                hh = int(0.04 * SR); j = i + int(spb * SR * 0.5)
                if j + hh < n: out[j:j + hh] += (rng.standard_normal(hh) * np.exp(-np.arange(hh) / SR * 90) * 0.04).astype(np.float32)
    fade = int(1.5 * SR); out[-fade:] *= np.linspace(1, 0, fade); out[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    return out / (np.max(np.abs(out)) + 1e-9) * 0.8

def cmd_gen(a):
    x = gen(a.dur, a.bpm, a.mood, a.key)
    with wave.open(a.out, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"Xong -> {a.out} ({a.dur:.0f}s, {a.bpm} BPM, {a.mood}). Mix vào video: audio.py master in out --music {a.out} --music-db -24")

def cmd_sfx_auto(a):
    items = json.load(open(a.items, encoding="utf-8-sig")); items = items.get("items", items); ev = []
    for it in items:
        t = it["t0"]; k = it["type"]; typ = {"text": "pop", "icon": "click", "image": "swipe", "lower": "swipe", "arrow": "click"}.get(k, "pop")
        ev.append({"t": round(t, 2), "type": typ, "gain": -12})
    if a.plan:
        p = json.load(open(a.plan, encoding="utf-8-sig"))
        for tr in p.get("transitions", []): ev.append({"t": round(tr["at"] - 0.05, 2), "type": "hit" if tr["type"] in ("punch", "flash") else "whoosh", "gain": -10})
        for c in p.get("cuts", []): ev.append({"t": round(c["at"] - 0.1, 2), "type": "whoosh", "gain": -10})
    ev.sort(key=lambda e: e["t"]); last = -1; res = []
    for e in ev:  # không dày đặc: cách nhau ≥ 0.35s
        if e["t"] - last >= 0.35: res.append(e); last = e["t"]
    json.dump(res, open(a.out, "w", encoding="utf-8"), indent=1); print(f"{len(res)} SFX -> {a.out}. Chèn: foley.py place in.mp4 {a.out} out.mp4")

def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")

def cmd_srtfix(a):
    ws = json.load(open(a.words, encoding="utf-8-sig")); fixes = json.load(open(a.dict, encoding="utf-8-sig")) if a.dict and os.path.exists(a.dict) else {}
    pairs = sorted(((norm(k).split(), v) for k, v in fixes.items()), key=lambda x: -len(x[0])); out, i, changed = [], 0, 0
    while i < len(ws):
        hit = None
        for seq, v in pairs:
            if all(i + j < len(ws) and norm(ws[i + j]["text"]).strip(".,!?;:\"'") == seq[j] for j in range(len(seq))): hit = (seq, v); break
        if hit:
            seq, v = hit; tail = re.search(r"[.,!?;:]+$", ws[i + len(seq) - 1]["text"]); out.append({"text": v + (tail.group(0) if tail else ""), "start": ws[i]["start"], "end": ws[i + len(seq) - 1]["end"], "fixed": True})
            i += len(seq); changed += 1
        else: out.append(dict(ws[i])); i += 1
    flag = [w for w in out if w.get("prob") is not None and w["prob"] < 0.5]
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"Sửa {changed} chỗ theo từ điển; {len(flag)} từ độ tin cậy thấp (<0.5) cần nghe lại:" + (" " + ", ".join(f"'{w['text']}'@{w['start']:.1f}s" for w in flag[:12]) if flag else " không có/không có dữ liệu độ tin cậy"))
    if a.srt:
        sys.path.insert(0, os.path.join(SK, "video-xuat-ban-qc", "scripts")); import export; export.cmd_srt(a.out, a.srt, 6)

def cmd_vo_clean(a):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.src], capture_output=True, text=True).stdout)
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.src, "-vn", "-af", f"silencedetect=n=-38dB:d={a.min_gap}", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]; keep, pos = [], 0.0
    for s, e in zip(st, en):
        if e - s > a.min_gap + 0.4: keep.append((pos, max(0, s) + 0.2)); pos = e - 0.2
    keep.append((pos, dur)); keep = [(x, y) for x, y in keep if y - x > 0.25]
    fc = "".join(f"[0:a]atrim={x:.3f}:{y:.3f},asetpts=PTS-STARTPTS[a{i}];" for i, (x, y) in enumerate(keep)) + "".join(f"[a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[A]"
    wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True); fs = os.path.join(wt, "vo.filter.txt"); open(fs, "w", encoding="utf-8").write(fc)
    tmp = os.path.join(wt, "vo_clean.m4a"); r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-/filter_complex", fs, "-map", "[A]", "-c:a", "aac", tmp], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: sys.exit(r.stderr[-600:])
    newd = sum(y - x for x, y in keep); print(f"Cắt {dur - newd:.1f}s khoảng lặng ({(dur - newd) / dur * 100:.0f}%) — voice-over ngắn lại {dur:.1f}s → {newd:.1f}s")
    am = os.path.join(SK, "video-am-thanh", "scripts", "audio.py")
    r = subprocess.run([sys.executable, "-I", am, "master", tmp, a.out, "--preset", "voice"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: sys.exit((r.stdout + r.stderr)[-500:])
    print("Xong ->", a.out, "(đã khử ồn + chuẩn -14 LUFS). Hình/mốc sau đó phải cắt tương ứng nếu voice-over đi kèm video.")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("gen"); p.add_argument("out"); p.add_argument("--dur", type=float, default=30); p.add_argument("--bpm", type=int, default=100); p.add_argument("--mood", default="calm", choices=list(PROG)); p.add_argument("--key", default="C")
    p = sp.add_parser("sfx-auto"); p.add_argument("items"); p.add_argument("plan", nargs="?"); p.add_argument("--out", required=True)
    p = sp.add_parser("srtfix"); p.add_argument("words"); p.add_argument("out"); p.add_argument("--dict"); p.add_argument("--srt")
    p = sp.add_parser("vo-clean"); p.add_argument("src"); p.add_argument("out"); p.add_argument("--min-gap", type=float, default=0.5)
    a = ap.parse_args(); globals()["cmd_" + a.c.replace("-", "_")](a)

if __name__ == "__main__":
    main()
