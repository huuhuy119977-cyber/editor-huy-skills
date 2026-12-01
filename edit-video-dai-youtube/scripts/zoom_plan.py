"""Đọc con trỏ/click từ .trec theo timeline dự án -> work/cursor_track.json (mẫu 10Hz: [t,x,y]) + work/clicks.json ([t,x,y]) trên thời gian video xuất."""
import json, os, sys, bisect, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trec_cursor import read_cursor, read_tscm, chunks
BASE = os.path.dirname(os.path.abspath(__file__)); WK = os.path.join(BASE, "..", "work")
PD = r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\topview-ai-film-studio-2-huong-dan.tscproj - Copy"
proj = json.load(open(os.path.join(PD, "topview-ai-film-studio-2-huong-dan.tscproj"), encoding="utf-8"))
R = proj["editRate"]; bin_ = {b["id"]: b["src"] for b in proj["sourceBin"]}
cur = {}
def get(f):
    if f not in cur:
        ev, cl = read_cursor(os.path.join(PD, f)); cur[f] = (ev, [e[0] for e in ev], cl); print(f, len(ev), "ev", len(cl), "clicks", flush=True)
    return cur[f]
def downs(f):
    out = []
    body = read_tscm(os.path.join(PD, f))
    for g, rsz, data in chunks(body or b""):
        if g == "2b7b6af0" and rsz == 12:
            for i in range(len(data) // 12):
                t, st = struct.unpack("<di", data[i * 12:i * 12 + 12])
                if st == 1: out.append(t)
    return out
def pos(f, ts):
    ev, tt, _ = get(f); i = bisect.bisect_right(tt, ts) - 1
    return (ev[i][1], ev[i][2]) if i >= 0 else None
tracks = proj["timeline"]["sceneTrack"]["scenes"][0]["csml"]["tracks"]
clips = []
for ti in (0, 2):
    for m in tracks[ti]["medias"]:
        v = m.get("video") or m
        if v.get("_type") == "ScreenVMFile" and m["_type"] == "UnifiedMedia":
            clips.append((m["start"] / R, (m["start"] + m["duration"]) / R, bin_[v["src"]], m["mediaStart"] / R, ti))
clips.sort()
track, clicks = [], []
for s, e, f, ms, ti in clips:
    t = s
    while t < e - 1e-6:
        p = pos(f, ms + (t - s))
        if p: track.append([round(t, 2), p[0], p[1]])
        t += 0.1
    get(f); cl = [(c, 0, 0) for c in downs(f)]
    for (ct, a, b) in cl:
        if ms <= ct < ms + (e - s):
            p = pos(f, ct); clicks.append([round(s + ct - ms, 2), p[0] if p else a, p[1] if p else b])
clicks.sort()
json.dump(track, open(os.path.join(WK, "cursor_track.json"), "w")); json.dump(clicks, open(os.path.join(WK, "clicks.json"), "w"))
print(len(track), "mẫu con trỏ;", len(clicks), "click-ish")
for t in (300, 30): print("t", t, [x for x in track if abs(x[0] - t) < 0.06])
