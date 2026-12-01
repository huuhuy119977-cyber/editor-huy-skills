"""Đóng gói một video đã dựng thành THƯ MỤC VIDEO Editor Huy: đủ mọi thành phần + trang chỉnh sửa, mở thẳng trong Claude Code.

  python -I dong_goi.py <editor.json của dự án> --ten <ten-video> [--goc <video gốc>] [--lop a.png b.png] [--ra "D:\\EDIT VIDEO CLAUDE\\VIDEO-XUAT"]

Tạo <ra>\\<ten> (Editor Huy)\\ gồm:
  xuat\\<ten>.mp4                 bản đã dựng (dựng lại sẽ thay bản này, giữ 3 bản cũ trong _lich-su)
  thanh-phan\\video-nen.mp4       hình đã có cảnh trám, zoom, hiệu ứng, lớp phủ; CHƯA có chữ
  thanh-phan\\video-goc.mp4       video gốc (nếu đưa --goc)
  thanh-phan\\canh-tram\\         từng cảnh trám
  thanh-phan\\lop-phu\\           thanh tiêu đề, thẻ sản phẩm (PNG)
  thanh-phan\\am-thanh\\          giọng nói (đã khử ồn, chuẩn âm), nhạc nền
  ke-hoach\\                      phụ đề, bảng chữ, SFX, nhạc, cảnh trám, zoom, hiệu ứng (JSON)
  editor.json, dung_lai.py, CLAUDE.md, .claude\\launch.json, MO-EDITOR.cmd, DOC-TRUOC.md
"""
import argparse, json, os, re, shutil, subprocess, sys, zlib

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
PYEXE = r"D:\EDIT VIDEO CLAUDE\TOOLS\Python312\python.exe"


def jl(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8-sig"))
    except Exception:
        return d


def jw(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(o, f, ensure_ascii=False, indent=1)


def tw(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s.strip() + "\n")


def cp(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not (os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src)):
        shutil.copy2(src, dst)
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("editor_json"); ap.add_argument("--ten", required=True); ap.add_argument("--goc"); ap.add_argument("--lop", nargs="*", default=[])
    ap.add_argument("--ra", default=r"D:\EDIT VIDEO CLAUDE\VIDEO-XUAT")
    a = ap.parse_args()
    src = os.path.dirname(os.path.abspath(a.editor_json)); m = jl(a.editor_json)
    S = lambda k: (m[k] if os.path.isabs(m[k]) else os.path.normpath(os.path.join(src, m[k]))) if m.get(k) else None
    G = os.path.join(a.ra, "%s (Editor Huy)" % a.ten); TP = os.path.join(G, "thanh-phan"); KH = os.path.join(G, "ke-hoach")
    rel = lambda p: os.path.relpath(p, G).replace("\\", "/")
    PORT = 8800 + zlib.crc32(a.ten.encode("utf-8")) % 190  # mỗi video một cổng riêng, mở nhiều video cùng lúc không đụng nhau
    print("Đóng gói ->", G)

    # video
    cp(S("video_nen"), os.path.join(TP, "video-nen.mp4"))
    out = os.path.join(G, "xuat", a.ten + ".mp4")
    if S("video_cuoi") and os.path.exists(S("video_cuoi")):
        cp(S("video_cuoi"), out)
    if a.goc and os.path.exists(a.goc):
        cp(a.goc, os.path.join(TP, "video-goc" + os.path.splitext(a.goc)[1].lower()))
    # giọng nói tách từ video nền (đã khử ồn + chuẩn âm, chưa SFX/nhạc)
    gn = os.path.join(TP, "am-thanh", "giong-noi.m4a"); os.makedirs(os.path.dirname(gn), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(TP, "video-nen.mp4"), "-vn", "-c:a", "aac", "-b:a", "192k", gn])

    # kế hoạch
    for k, name in (("words", "phu-de.json"), ("panels", "bang-chu.json"), ("sfx", "sfx.json"), ("plan_fx", "zoom-chuyen-canh.json"), ("effects", "hieu-ung.json")):
        if S(k) and os.path.exists(S(k)):
            cp(S(k), os.path.join(KH, name))
    bd = os.path.join(src, "ban-do-dung.json")
    if os.path.exists(bd):
        cp(bd, os.path.join(KH, "ban-do-dung.json"))
    # cảnh trám: chép từng file, sửa đường dẫn thành tương đối
    ins = jl(S("inserts"), {}) if S("inserts") else {}
    for i, x in enumerate(ins.get("inserts", [])):
        f = x.get("file")
        if f and os.path.exists(f):
            d = os.path.join(TP, "canh-tram", "%02d_%s" % (i + 1, re.sub(r"[^\w.-]+", "_", os.path.basename(f))))
            cp(f, d); x["file"] = rel(d)
        elif not f:
            x["file"] = ""; x["co_san"] = True  # cảnh có sẵn trong video gốc
    jw(os.path.join(KH, "canh-tram.json"), ins)
    # lớp phủ
    for p in a.lop:
        if os.path.exists(p):
            cp(p, os.path.join(TP, "lop-phu", os.path.basename(p)))
    # nhạc
    nh = jl(S("nhac"), {}) if S("nhac") else {}
    if nh.get("file") and os.path.exists(nh["file"]):
        d = cp(nh["file"], os.path.join(TP, "am-thanh", "nhac", os.path.basename(nh["file"])))
        nh["file"] = rel(d)
    jw(os.path.join(KH, "nhac.json"), nh or {"db": -24, "tat": True})

    # editor.json của thư mục (đường dẫn tương đối, chuyển chỗ vẫn chạy)
    em = {"ten": a.ten, "phien_ban": "Editor Huy 1.1", "ghi_chu": "ke-hoach/ghi-chu.json",
          "video_nen": "thanh-phan/video-nen.mp4", "video_cuoi": "xuat/%s.mp4" % a.ten,
          "words": "ke-hoach/phu-de.json", "panels": "ke-hoach/bang-chu.json", "sfx": "ke-hoach/sfx.json",
          "inserts": "ke-hoach/canh-tram.json", "plan_fx": "ke-hoach/zoom-chuyen-canh.json", "effects": "ke-hoach/hieu-ung.json",
          "nhac": "ke-hoach/nhac.json", "lenh_dung_lai": ["python", "dung_lai.py"], "cwd": ".",
          "nguon_du_an": src, "chep_them": [S("video_cuoi")] if S("video_cuoi") else []}
    jw(os.path.join(G, "editor.json"), em)
    cp(os.path.join(HERE, "dung_lai.py"), os.path.join(G, "dung_lai.py"))
    jw(os.path.join(G, ".claude", "launch.json"), {"version": "0.0.1", "configurations": [{
        "name": "editor", "runtimeExecutable": PYEXE,
        "runtimeArgs": ["-I", os.path.join(HERE, "server.py"), "--goc", G, "--port", str(PORT)], "port": PORT}]})
    tw(os.path.join(G, "MO-EDITOR.cmd"), (
        '@echo off\r\nrem Mo trang chinh sua Editor Huy thanh cua so ung dung rieng\r\n'
        'start "Editor Huy (may chu)" /min "%s" -I "%s" --goc "%%~dp0." --port %d\r\n'
        'timeout /t 2 /nobreak >nul\r\n'
        'start "" msedge --app=http://127.0.0.1:%d --window-size=1520,960\r\n') % (PYEXE, os.path.join(HERE, "server.py"), PORT, PORT))

    n_tram = len([x for x in ins.get("inserts", []) if x.get("file")])
    pan = jl(os.path.join(KH, "bang-chu.json"), {}); n_bang = len(pan.get("panels", [])) if isinstance(pan, dict) else 0
    n_sfx = len(jl(os.path.join(KH, "sfx.json"), []) or [])
    tw(os.path.join(G, "CLAUDE.md"), f"""
# {a.ten} · thư mục video Editor Huy

Người dùng nói tiếng Việt, xưng "anh"; Claude xưng "em". Đây là một video đã dựng xong, đóng gói đủ thành phần để anh tự sửa.

## Khi anh mở thư mục này
Mở ngay trang chỉnh sửa: `preview_start` tên **editor** (`.claude\\launch.json`, cổng {PORT}), rồi báo anh trang đã mở. Trang có danh sách thành phần, khung xem, timeline, sửa chữ/màu/vị trí/thời gian/SFX/nhạc, nút "Lưu & dựng lại video" (chạy `dung_lai.py`, xuất `xuat\\{a.ten}.mp4`).

## Thành phần
- `xuat\\{a.ten}.mp4`: bản đã dựng.
- `thanh-phan\\video-nen.mp4`: hình đã có cảnh trám, zoom, hiệu ứng, lớp phủ; chưa có chữ.
- `thanh-phan\\canh-tram\\` ({n_tram} file).
- `thanh-phan\\lop-phu\\`.
- `thanh-phan\\am-thanh\\` (giọng nói, nhạc).
- `ke-hoach\\`:
  - `phu-de.json`: từng từ;
  - `bang-chu.json`: {n_bang} bảng chữ/thẻ, từ khoá vàng, `style` vị trí/cỡ;
  - `sfx.json`: {n_sfx} tiếng;
  - `nhac.json`;
  - `canh-tram.json`, `zoom-chuyen-canh.json`, `hieu-ung.json`: chỉ để xem.

## Khi anh nói "xem ghi chú trong editor"
Anh ghi chú ngay trên trang chỉnh sửa. Đọc ghi chú ở 3 chỗ:
- `ke-hoach\\ghi-chu.json`:
  - `_chung` = ghi chú cả video;
  - `i<số>` = cảnh trám thứ mấy (theo `canh-tram.json`);
  - `e<số>` = hiệu ứng;
  - `z<số>` = zoom;
  - `s@<giây>` = dòng phụ đề bắt đầu tại giây đó.
- Trường `ghi_chu` trong từng bảng chữ của `bang-chu.json`.
- Trường `ghi_chu` trong từng tiếng của `sfx.json`.

Làm theo từng ghi chú, xoá ghi chú đã xong, rồi dựng lại.

## Anh nhờ sửa bằng lời
Sửa thẳng file trong `ke-hoach\\` rồi chạy `python -I dung_lai.py`.

Đổi cảnh trám, hiệu ứng, zoom thì phải dựng lại video nền từ dự án gốc: `{src}` (script dựng ở thư mục cha). Dựng xong chép video nền mới vào `thanh-phan\\video-nen.mp4`.

Luật của anh vẫn giữ:
- không chữ đỏ, không emoji/sticker nếu anh không dặn;
- zoom tối giản, sản phẩm luôn trong khung;
- bảng chữ cách nhau ≥6s, giữ ≥2,5s;
- SFX whoosh/pop −20 đến −24 dB.
""")
    tw(os.path.join(G, "DOC-TRUOC.md"), f"""
# {a.ten} (Editor Huy 1.0)

**Mở để chỉnh sửa:**
- Cách 1: bấm đúp `MO-EDITOR.cmd`, mở thành cửa sổ ứng dụng riêng.
- Cách 2: mở thư mục này trong Claude Code, em tự mở trang chỉnh sửa.
Địa chỉ: http://127.0.0.1:{PORT}.

**Ghi chú cho Claude:** mỗi thành phần có ô ghi chú. Ghi xong, anh nói với Claude "xem ghi chú trong editor" để em sửa những phần cần dựng lại hình (cảnh trám, hiệu ứng, zoom).

**Sửa được trên trang:**
- bảng chữ, thẻ câu chốt: chữ, màu, vị trí, cỡ, thời gian;
- phụ đề, từ khoá vàng;
- SFX;
- âm lượng nhạc.

Bấm **Lưu & dựng lại video** để ra bản mới trong `xuat\\` (giữ 3 bản cũ trong `_lich-su\\`).

**Đủ thành phần để mang sang phần mềm khác:**
- video nền chưa chữ;
- cảnh trám;
- lớp phủ PNG;
- giọng nói, nhạc;
- phụ đề, bảng chữ dạng JSON.
""")
    print("Xong: %d cảnh trám, %d bảng chữ, %d SFX." % (n_tram, n_bang, n_sfx))
    print(G)


if __name__ == "__main__":
    main()
