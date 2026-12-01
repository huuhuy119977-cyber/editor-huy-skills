#!/usr/bin/env python
r"""Thư viện font của người dùng (D:\EDIT VIDEO CLAUDE\TU-LIEU\FONT): quét, liệt kê, kiểm tiếng Việt, xem thử.
  font.py scan                  quét lại thư mục font -> fonts.json (họ font, kiểu, độ đậm, đủ dấu tiếng Việt?)
  font.py list                  liệt kê họ font + style đã ánh xạ trong overlay.py
  font.py preview <style|đường_dẫn.ttf> [--text "..."]   vẽ thử một dòng chữ tiếng Việt ra PNG
Thêm font mới: chép vào TU-LIEU\FONT\<tên-họ-font>\ rồi `font.py scan`; muốn dùng làm style mới thì thêm vào FONTS trong overlay.py hoặc truyền thẳng đường dẫn .ttf/.otf vào "style".
"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.environ.get("FONT_LIB", r"D:\EDIT VIDEO CLAUDE\TU-LIEU\FONT")
VI = "ăâđêôơưĂÂĐÊÔƠƯàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ"
def scan():
    from fontTools.ttLib import TTFont
    rows = []
    for dp, dn, fn in os.walk(ROOT):
        for f in sorted(fn):
            if not f.lower().endswith((".ttf", ".otf")): continue
            p = os.path.join(dp, f)
            try:
                t = TTFont(p, lazy=True); cm = t.getBestCmap(); nm = t["name"]; miss = [c for c in VI if ord(c) not in cm]
                rows.append({"file": os.path.relpath(p, ROOT).replace("\\", "/"), "family": nm.getDebugName(16) or nm.getDebugName(1), "style": nm.getDebugName(17) or nm.getDebugName(2),
                             "weight": t["OS/2"].usWeightClass, "vi": not miss, "vi_missing": "".join(miss)[:10]})
            except Exception as e: rows.append({"file": f, "error": str(e)})
    json.dump(rows, open(os.path.join(ROOT, "fonts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fams = {}
    for r in rows:
        if "family" in r: fams.setdefault(r["family"], []).append(r)
    print(f"{len(rows)} tệp font, {len(fams)} họ")
    for fam, rs in fams.items(): ok = sum(r["vi"] for r in rs); print(f"  {fam:32s} {len(rs):3d} kiểu | tiếng Việt đủ: {ok}/{len(rs)}" + ("" if ok == len(rs) else "  ⚠ thiếu dấu: KHÔNG dùng cho chữ tiếng Việt"))
def main():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "video-minh-hoa-bo-cuc", "scripts")); import overlay as ov
    c = sys.argv[1] if len(sys.argv) > 1 else "list"
    if c == "scan": scan()
    elif c == "list":
        for s in ov.FONTS: print(f"  style {s:12s} -> {os.path.basename(ov.font_path(s))}")
        print("Họ font có trong thư viện: font.py scan")
    elif c == "preview":
        from PIL import Image, ImageDraw
        st = sys.argv[2]; txt = sys.argv[sys.argv.index("--text") + 1] if "--text" in sys.argv else "Xin chào: Editor Huy ắằẳẵặ ếềểễệ ốồổỗộ"
        im = Image.new("RGB", (1400, 140), (30, 30, 30)); ImageDraw.Draw(im).text((20, 30), txt, font=ov.font(st, 64), fill=(255, 255, 255)); out = os.path.join(os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"), "font_preview.png"); os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out); print("->", out)
if __name__ == "__main__": main()