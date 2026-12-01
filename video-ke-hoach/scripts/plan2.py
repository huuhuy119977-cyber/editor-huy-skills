#!/usr/bin/env python
"""Kế hoạch dựng (bổ sung): từ kịch bản chữ, khoảng trống footage, kế hoạch B-roll, báo cáo bản quyền.
  plan2.py script  kichban.txt --out DIR [--wps 2.7]     kịch bản chữ (mỗi đoạn/dòng = một ý) -> shot list, thời lượng ước tính, từ khoá, nhu cầu hình
  plan2.py gaps    DIR/shotlist.csv library.json [--out gaps.json]   cảnh nào thiếu footage (so với thư viện footage.py index)
  plan2.py broll   scenes.json [--max-cover 0.4] --out broll.json   lập kế hoạch B-roll: cảnh nào, thời điểm nào, từ khoá cần tìm (query_en điền sau)
  plan2.py rights  <thư_mục_footage> [--out bao_cao.md]  báo cáo bản quyền: nguồn/giấy phép từng tệp, tệp chưa rõ, nhạc/ảnh cần xác nhận
"""
import argparse, csv, json, os, re, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
STOP = set("và là của có không được cho với này đó những các một thì mà ở trong khi để cũng đã sẽ rất như nhưng nên vì nếu thế vậy ra vào lên anh em tôi bạn mình ạ nhé cái việc làm sẽ đang bị bởi hơn nhiều còn tại về theo từ lại cả sau trước".split())
VIS = {"phần mềm": "màn hình/phần mềm", "app": "màn hình ứng dụng", "ứng dụng": "màn hình ứng dụng", "công cụ": "màn hình công cụ", "tiền": "cảnh tiền/doanh thu", "doanh thu": "biểu đồ doanh thu",
       "khách": "cảnh khách hàng", "sản phẩm": "cận sản phẩm", "ví dụ": "cảnh ví dụ", "người": "cảnh con người", "thành phố": "cảnh thành phố", "văn phòng": "cảnh văn phòng", "máy tính": "cảnh làm việc máy tính"}

def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")

def kw(text, n=5):
    ws = [w.strip(".,!?;:\"'()-").lower() for w in text.split()]; f = {}
    for w in ws:
        if len(w) > 2 and w not in STOP and not w.isdigit(): f[w] = f.get(w, 0) + 1
    nums = re.findall(r"\d[\d.,%]*", text)
    return nums[:2] + [w for w, _ in sorted(f.items(), key=lambda x: (-x[1], -len(x[0])))[:n]]

def need(text):
    t = text.lower(); r = [v for k, v in VIS.items() if k in t]
    if re.search(r"\d", t): r.append("số liệu/chữ to")
    if "?" in text: r.append("câu hỏi: zoom + chữ")
    return r

def cmd_script(path, out, wps):
    paras = [p.strip() for p in re.split(r"\n\s*\n|\n", open(path, encoding="utf-8-sig").read()) if p.strip()]; os.makedirs(out, exist_ok=True); t = 0.0; rows = []
    for i, p in enumerate(paras):
        words = len(p.split()); d = max(2.0, round(words / wps + 0.4, 1)); role = "HOOK" if i == 0 else "CHỐT/CTA" if i == len(paras) - 1 else "NỘI DUNG"
        rows.append({"scene": i + 1, "start": round(t, 1), "end": round(t + d, 1), "dur": d, "role": role, "text": p, "keywords": ", ".join(kw(p)), "visual_need": "; ".join(need(p)) or "người nói/cận mặt",
                     "on_screen": " ".join(kw(p, 3)[:3]).upper(), "words": words}); t += d
    with open(os.path.join(out, "kichban_shotlist.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(os.path.join(out, "kichban_shotlist.md"), "w", encoding="utf-8") as f:
        f.write(f"# Kịch bản → shot list ({len(rows)} cảnh, ~{t:.0f}s ở {wps} từ/giây)\n\n| # | Thời gian | Vai trò | Lời | Hình cần | Chữ nhấn |\n|---|---|---|---|---|---|\n")
        for r in rows: f.write(f"| {r['scene']} | {r['start']}–{r['end']}s | {r['role']} | {r['text'][:80]} | {r['visual_need']} | {r['on_screen']} |\n")
    json.dump(rows, open(os.path.join(out, "kichban_scenes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(rows)} cảnh, ước tính {t:.0f}s -> {out}\\kichban_shotlist.md/.csv + kichban_scenes.json")
    if t > 90: print("⚠ >90s: short dọc nên 30–60s; cân nhắc rút lời hoặc tách nhiều video")

def cmd_gaps(shotlist, library, out):
    rows = list(csv.DictReader(open(shotlist, encoding="utf-8-sig"))); lib = json.load(open(library, encoding="utf-8-sig")); res = []
    for r in rows:
        words = set(norm(" ".join([r.get("keywords", ""), r.get("text", ""), r.get("visual_need", ""), r.get("broll", "")])).split())
        best = max(((len(words & set(it["tags"])), it["path"]) for it in lib), default=(0, None))
        has = best[0] > 0; needs = (r.get("broll") or r.get("visual_need") or "").strip() not in ("", "—", "người nói/cận mặt")
        res.append({"scene": r.get("scene"), "needs_visual": needs, "matched": best[1] if has else None, "gap": needs and not has, "keywords": r.get("keywords", "")})
    gaps = [g for g in res if g["gap"]]
    if out: json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(gaps)}/{len(res)} cảnh cần hình mà chưa có footage khớp:")
    for g in gaps: print(f"  cảnh {g['scene']}: từ khoá {g['keywords']}  -> viết query_en rồi footage.py fetch")
    if not gaps: print("Không thiếu (theo từ khoá). Vẫn cần xem bằng mắt.")

def cmd_broll(scenes_json, mx, out):
    d = json.load(open(scenes_json, encoding="utf-8-sig")); sc = d["scenes"]; dur = d["info"]["duration"]; plan = []; used = 0.0
    for s in sc:
        n = need(s["text"])
        if not n or s["start"] < 3.0: continue  # giữ mặt người nói ở hook
        t0 = round(s["start"] + 0.4, 2); t1 = round(min(s["end"] - 0.3, t0 + 4.5), 2)
        if t1 - t0 < 1.2 or used + (t1 - t0) > mx * dur: continue
        plan.append({"scene": s["id"], "t0": t0, "t1": t1, "why": n, "keywords": kw(s["text"]), "query_en": "", "kind": "image"}); used += t1 - t0
    json.dump({"needs": plan}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(plan)} đoạn B-roll, phủ {used:.1f}s ({used / dur * 100:.0f}% video, trần {mx * 100:.0f}%) -> {out}. Điền query_en rồi: footage.py fetch")

def cmd_rights(folder, out):
    lines = ["# Báo cáo bản quyền tư liệu", ""]; ok = unk = 0; EXT = {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov", ".mkv", ".webm", ".mp3", ".wav", ".m4a"}
    for root, _, fs in os.walk(folder):
        for fn in sorted(fs):
            if os.path.splitext(fn)[1].lower() not in EXT: continue
            p = os.path.join(root, fn); side = p + ".json"; audio = fn.lower().endswith((".mp3", ".wav", ".m4a"))
            if os.path.exists(side):
                try: m = json.load(open(side, encoding="utf-8-sig")); lines.append(f"- ✅ {fn}: {m.get('source', '?')} · {m.get('license', '?')} · {m.get('credit', '')} · {m.get('page', '')}"); ok += 1; continue
                except Exception: pass
            lines.append(f"- ⚠ {fn}: **chưa rõ nguồn/giấy phép**" + (" (NHẠC: cần giấy phép sử dụng/đăng nền tảng)" if audio else " (chỉ dùng nếu là tư liệu của chính người dùng)")); unk += 1
    lines += ["", f"Tổng: {ok} có nguồn, {unk} chưa rõ.", "Giấy phép CC BY/BY-SA phải ghi nguồn trong mô tả. Báo cáo này KHÔNG thay tư vấn pháp lý; người dùng chịu trách nhiệm xác nhận quyền."]
    txt = "\n".join(lines); print(txt)
    if out: open(out, "w", encoding="utf-8").write(txt)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("script"); p.add_argument("path"); p.add_argument("--out", required=True); p.add_argument("--wps", type=float, default=2.7)
    p = sp.add_parser("gaps"); p.add_argument("shotlist"); p.add_argument("library"); p.add_argument("--out")
    p = sp.add_parser("broll"); p.add_argument("scenes"); p.add_argument("--max-cover", type=float, default=0.4); p.add_argument("--out", required=True)
    p = sp.add_parser("rights"); p.add_argument("folder"); p.add_argument("--out")
    a = ap.parse_args()
    if a.c == "script": cmd_script(a.path, a.out, a.wps)
    elif a.c == "gaps": cmd_gaps(a.shotlist, a.library, a.out)
    elif a.c == "broll": cmd_broll(a.scenes, a.max_cover, a.out)
    else: cmd_rights(a.folder, a.out)

if __name__ == "__main__":
    main()
