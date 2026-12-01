#!/usr/bin/env python
"""Chạy chuỗi: phân cảnh -> (footage) -> zoom/chuyển cảnh -> minh hoạ, mỗi bước một file trung gian.
  run.py scenes <video> [--out DIR]                       bước 1: phân cảnh -> DIR/scenes.json
  run.py build  <video> --dir DIR [--items items.json] [--inserts inserts.json] [--plan plan.json] [--no-zoom] [--out final.mp4]
Thứ tự build: footage chèn -> zoom/chớp -> chữ/icon/ảnh minh hoạ (chữ luôn sau cùng để không bị zoom cắt/làm mờ).
Mỗi bước được bỏ qua nếu không có đầu vào tương ứng. Dừng ngay khi một bước lỗi.
"""
import argparse, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SK = os.path.join(os.path.expanduser("~"), ".claude", "skills")
PY = [sys.executable, "-I"]

def step(name, args):
    print(f"\n=== {name} ===")
    r = subprocess.run(PY + args, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"Bước '{name}' lỗi (mã {r.returncode}). Dừng.")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("scenes"); p.add_argument("video"); p.add_argument("--out")
    p = sp.add_parser("build"); p.add_argument("video"); p.add_argument("--dir", required=True)
    p.add_argument("--items"); p.add_argument("--inserts"); p.add_argument("--plan"); p.add_argument("--no-zoom", action="store_true")
    p.add_argument("--out")
    a = ap.parse_args()
    v = os.path.abspath(a.video)
    if a.c == "scenes":
        step("Phân cảnh", [f"{SK}/video-thu-thap-phan-canh/scripts/ingest.py", v] + (["--out", a.out] if a.out else []))
        return
    d = os.path.abspath(a.dir)
    cur = v
    if a.inserts:
        nxt = os.path.join(d, "s1_footage.mp4")
        step("Chèn footage", [f"{SK}/video-footage-tu-tim/scripts/footage.py", "insert", cur, a.inserts, nxt]); cur = nxt
    if not a.no_zoom:
        plan = a.plan or os.path.join(d, "plan_fx.json")
        if not a.plan:
            step("Gợi ý zoom/chuyển cảnh", [f"{SK}/video-zoom-chuyen-canh/scripts/fx.py", "auto", os.path.join(d, "scenes.json"), plan])
        nxt = os.path.join(d, "s2_fx.mp4")
        step("Zoom + chuyển cảnh", [f"{SK}/video-zoom-chuyen-canh/scripts/fx.py", "apply", cur, plan, nxt]); cur = nxt
    final = os.path.abspath(a.out) if a.out else os.path.join(d, "final.mp4")
    if a.items:
        step("Minh hoạ + bố cục", [f"{SK}/video-minh-hoa-bo-cuc/scripts/overlay.py", "render", cur, a.items, final])
    elif cur != final:
        import shutil; shutil.copyfile(cur, final)
    print(f"\nXong -> {final}")

if __name__ == "__main__":
    main()
