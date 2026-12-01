"""overlays.json (master-time plan) -> resolved events with sprites + final-time mapping.
Plan item: {kind: pill|lower|tag|prog|card, at: master seconds (approx), w: anchor phrase (optional), d: duration,
            text/lines/markup, y (optional), stack (pill row index), ...}
Output: overlays.resolved.json, cards.json, assets/spr/*.png
"""
import json, os, re, hashlib, unicodedata
import assets as A

BASE = os.path.dirname(os.path.abspath(__file__))
SPR = os.path.join(A.A, "spr")
os.makedirs(SPR, exist_ok=True)


def norm(s):
    s = unicodedata.normalize("NFC", s.lower())
    return re.sub(r"[^\w]+", "", s)


def load_words():
    tr = json.load(open(os.path.join(BASE, "transcript.words.json"), encoding="utf-8"))
    ws = []
    for s in tr:
        for w in s["words"]:
            ws.append((norm(w["w"]), w["s"], w["e"]))
    return ws


def find_anchor(ws, phrase, t0, window=10.0):
    toks = [norm(x) for x in phrase.split() if norm(x)]
    if not toks:
        return None
    for i, (w, s, e) in enumerate(ws):
        if s < t0 - 1.0:
            continue
        if s > t0 + window:
            break
        if w == toks[0] and all(i + k < len(ws) and ws[i + k][0] == toks[k] for k in range(1, len(toks))):
            return s
    return None


def sprite(item):
    key = hashlib.md5(json.dumps(item, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
    path = os.path.join(SPR, f"{item['kind']}_{key}.png")
    if os.path.exists(path):
        from PIL import Image
        return path, Image.open(path).size
    k = item["kind"]
    if k == "pill":
        img = A.pill(item["text"], size=item.get("size", 32), path=path, yellow_bg=item.get("yellow", False), icon=tuple(item["icon"]) if item.get("icon") else None)
        return path, img.size
    if k == "lower":
        img = A.lower_third(item["lines"], size=item.get("size", 54), path=path)
        return path, img.size
    if k == "tag":
        A.tag_topleft(item["text"], path, size=item.get("size", 32))
        from PIL import Image
        return path, Image.open(path).size
    if k == "prog":
        sz = A.progress_bar(item["labels"], item["active"], path)
        return path, sz
    if k == "card":
        A.chapter_card(item["num"], item["total"], item["kicker"], item["title"], path, grid=item.get("grid"))
        return path, (1920, 1080)
    raise ValueError(k)


def main():
    plan = json.load(open(os.path.join(BASE, "overlays.json"), encoding="utf-8"))
    units = json.load(open(os.path.join(BASE, "units.json"), encoding="utf-8"))
    ws = load_words()
    A.bottom_gradient(os.path.join(A.A, "grad.png"))

    def to_final(m, side):
        # map master time -> final time; if inside a cut, snap forward (start) / backward (end)
        for u in units:
            if u["m0"] - 1e-6 <= m < u["m1"] - 1e-6:
                return u["f0"] + (m - u["m0"])
        if side == "start":
            for u in units:
                if u["m0"] >= m:
                    return u["f0"]
            return units[-1]["f1"]
        for u in reversed(units):
            if u["m1"] <= m:
                return u["f1"]
        return 0.0

    out, cards = [], []
    for it in plan:
        t = it["at"]
        if it.get("w"):
            a = find_anchor(ws, it["w"], t)
            if a is not None:
                t = a
        d = it.get("d", 3.0)
        k = it["kind"]
        if k == "card":
            cards.append({"t": round(t, 3), "d": d})
        path, (w, h) = sprite(it)
        if k == "card":
            cards[-1]["png"] = path
            continue
        f0, f1 = to_final(t, "start"), to_final(t + d, "end")
        if f1 - f0 < 0.5:
            continue
        ev = {"kind": k, "png": path, "m": round(t, 3), "f0": round(f0, 3), "f1": round(f1, 3), "w": w, "h": h}
        # placement
        if k == "pill":
            ev["x"] = it.get("x", 110)
            ev["y"] = it.get("y", 100 + 78 * it.get("row", 0))
            ev["anim"] = "slide"
        elif k == "tag":
            ev["x"], ev["y"], ev["anim"] = it.get("x", 110), it.get("y", 92), "slide"
        elif k == "lower":
            ev["x"] = 0
            ev["y"] = it.get("y", 1080 - h - 70)
            ev["anim"] = "rise"
            ev["grad"] = True
        elif k == "prog":
            ev["x"] = int((1920 - w) / 2)
            ev["y"] = 1080 - h - 8
            ev["anim"] = "fade"
        out.append(ev)
    # ---- layout pass: stack pills, lift lower-thirds above progress bar ----
    out.sort(key=lambda e: (e["f0"], e["kind"]))
    rows_end = []          # end time of the pill occupying each row
    final = []
    for ev in out:
        if ev["kind"] == "pill":
            r = next((i for i, en in enumerate(rows_end) if en <= ev["f0"] + 0.05), None)
            if r is None:
                if len(rows_end) >= 4:
                    continue          # too crowded: drop
                rows_end.append(ev["f1"])
                r = len(rows_end) - 1
            else:
                rows_end[r] = ev["f1"]
            ev["y"] = 100 + 76 * r
        final.append(ev)
    progs = [e for e in final if e["kind"] == "prog"]
    for ev in final:
        if ev["kind"] == "lower" and any(p["f0"] < ev["f1"] and p["f1"] > ev["f0"] for p in progs):
            ev["y"] -= 64
    out = final
    json.dump(out, open(os.path.join(BASE, "overlays.resolved.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    json.dump(cards, open(os.path.join(BASE, "cards.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(out), "overlays,", len(cards), "cards")


if __name__ == "__main__":
    main()
