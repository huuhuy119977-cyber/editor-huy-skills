"""Máy chủ trang chỉnh sửa Editor Huy (chạy cục bộ 127.0.0.1).

  python -I server.py [--port 8765]

Tự tìm mọi dự án có file `editor.json` trong VIEC-DANG-LAM (sâu tối đa 5 cấp). Trang web đọc/lưu các file kế hoạch
(words.json, panels.json, sfx.json, am_nhac.json), phát video nền có tua, chạy kiểm và lệnh dựng lại.

editor.json (đường dẫn tương đối tính theo thư mục chứa editor.json):
{
 "ten": "Clip 7 dầu gội MUD+",
 "video_nen": "C:/.../h_bar.mp4",            # video đã có cảnh trám, zoom, hiệu ứng, lớp PNG; CHƯA có phụ đề/bảng chữ
 "video_cuoi": "D:/.../VIDEO-XUAT/x.mp4",   # bản đã giao
 "words": "words.json", "panels": "panels.json", "sfx": "sfx.json",
 "inserts": "inserts_all.json", "plan_fx": "plan_fx.json", "effects": "plan_effects.json",
 "nhac": "am_nhac.json",                     # {"file": "...mp3", "db": -24, "tat": false}
 "lenh_dung_lai": ["python", "dung.py", "clip7", "finish"],  # "python" = Python của máy chủ
 "cwd": ".."
}
"""
import argparse, base64, datetime, json, mimetypes, os, re, shutil, subprocess, sys, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts")
ROOTS = [r"D:\EDIT VIDEO CLAUDE\VIDEO-XUAT", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM"]
ALLOW = [r"D:\EDIT VIDEO CLAUDE", os.path.join(os.environ.get("LOCALAPPDATA", r"C:\Users\ACER\AppData\Local"), "Temp", "claude")]
FONT = r"D:\EDIT VIDEO CLAUDE\TU-LIEU\FONT\montserrat\Montserrat-ExtraBold.otf"
sys.path.insert(0, SCRIPTS)
import am_nhe  # noqa: E402  (lấy kho SFX whoosh/pop đúng như khi dựng)

mimetypes.add_type("audio/ogg", ".ogg"); mimetypes.add_type("font/otf", ".otf"); mimetypes.add_type("video/mp4", ".mp4")
JOBS = {}  # id -> dict(proc, log, start)


def enc(p):
    return base64.urlsafe_b64encode(p.encode("utf-8")).decode().rstrip("=")


def dec(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)).decode("utf-8")


def find_projects():
    out = []
    for root in ROOTS:
        base = root.rstrip("\\").count("\\")
        for d, dirs, files in os.walk(root):
            if d.count("\\") - base >= 5 or os.path.basename(d).startswith(("_tmp", "_lich-su")):
                dirs[:] = []
            if "editor.json" in files:
                p = os.path.join(d, "editor.json")
                try:
                    m = json.load(open(p, encoding="utf-8-sig"))
                    out.append(dict(id=enc(p), ten=m.get("ten", d), path=p, sua=os.path.getmtime(p)))
                except Exception as e:
                    out.append(dict(id=enc(p), ten="(lỗi đọc) " + str(e), path=p, sua=0))
    return sorted(out, key=lambda x: -x["sua"])


def manifest(pid):
    p = dec(pid)
    if os.path.basename(p) != "editor.json" or not os.path.isfile(p):
        raise ValueError("không có dự án")
    m = json.load(open(p, encoding="utf-8-sig"))
    d = os.path.dirname(p)
    R = lambda x: x if (not x or os.path.isabs(x)) else os.path.normpath(os.path.join(d, x))
    for k in ("video_nen", "video_cuoi", "words", "panels", "sfx", "inserts", "plan_fx", "effects", "nhac"):
        if m.get(k):
            m[k] = R(m[k])
    m["nhac"] = m.get("nhac") or os.path.join(d, "am_nhac.json")
    m["ghi_chu"] = R(m["ghi_chu"]) if m.get("ghi_chu") else os.path.join(os.path.dirname(m.get("panels") or os.path.join(d, "x")), "ghi-chu.json")
    m["cwd"] = R(m.get("cwd", "."))
    m["_dir"] = d
    return m


def jload(p, default):
    try:
        with open(p, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return default


def jsave(p, obj, d):
    if os.path.exists(p):
        h = os.path.join(d, "_lich-su"); os.makedirs(h, exist_ok=True)
        st = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy2(p, os.path.join(h, "%s.%s.json" % (os.path.splitext(os.path.basename(p))[0], st)))
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def allowed(p):
    ap = os.path.normcase(os.path.abspath(p))
    return any(ap.startswith(os.path.normcase(os.path.abspath(a))) for a in ALLOW)


def probe(v):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                            "-of", "json", v], capture_output=True, text=True, timeout=20)
        j = json.loads(r.stdout)
        return dict(w=j["streams"][0]["width"], h=j["streams"][0]["height"], dur=float(j["format"]["duration"]))
    except Exception:
        return dict(w=1080, h=1920, dur=0)


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout + r.stderr).strip()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers()
        self.wfile.write(b)

    def send_file(self, path, ctype=None):
        if not os.path.isfile(path):
            return self.send_error(404)
        size = os.path.getsize(path); ctype = ctype or mimetypes.guess_type(path)[0] or "application/octet-stream"
        rng = self.headers.get("Range"); start, end = 0, size - 1
        if rng and rng.startswith("bytes="):
            a, _, b = rng[6:].partition("-")
            start = int(a) if a else max(0, size - int(b)); end = int(b) if (a and b) else size - 1
            self.send_response(206); self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype); self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1)); self.send_header("Cache-Control", "no-store"); self.end_headers()
        with open(path, "rb") as f:
            f.seek(start); left = end - start + 1
            try:
                while left > 0:
                    chunk = f.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk); left -= len(chunk)
            except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
                pass

    def body(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n).decode("utf-8")) if n else {}

    def do_GET(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path in ("/", "/index.html"):
                return self.send_file(os.path.join(HERE, "index.html"), "text/html; charset=utf-8")
            if u.path == "/font.otf":
                return self.send_file(FONT, "font/otf")
            if u.path == "/api/projects":
                return self.send_json(find_projects())
            if u.path == "/api/project":
                m = manifest(q["p"])
                pan = jload(m.get("panels"), {})
                data = dict(
                    ten=m.get("ten"), dir=m["_dir"],
                    video_nen="/media?f=" + enc(m["video_nen"]) if m.get("video_nen") else None,
                    video_cuoi="/media?f=" + enc(m["video_cuoi"]) if m.get("video_cuoi") and os.path.exists(m["video_cuoi"]) else None,
                    info=probe(m["video_nen"]) if m.get("video_nen") else {},
                    words=jload(m.get("words"), []), panels=pan if isinstance(pan, dict) else {"panels": pan},
                    sfx=jload(m.get("sfx"), []), inserts=jload(m.get("inserts"), {}), plan_fx=jload(m.get("plan_fx"), {}),
                    effects=jload(m.get("effects"), {}), nhac=jload(m["nhac"], {}), ghi_chu=jload(m["ghi_chu"], {}),
                    phien_ban=m.get("phien_ban", "Editor Huy"),
                    sfx_files={k: ["/media?f=" + enc(f) for f in am_nhe.bank(k)] for k in ("whoosh", "pop")},
                    co_lenh=bool(m.get("lenh_dung_lai")))
                nh = data["nhac"].get("file")
                if nh and not os.path.isabs(nh):
                    nh = os.path.normpath(os.path.join(m["_dir"], nh))
                data["nhac_url"] = "/media?f=" + enc(nh) if nh and os.path.exists(nh) else None
                return self.send_json(data)
            if u.path == "/api/history":
                m = manifest(q["p"]); h = os.path.join(m["_dir"], "_lich-su"); st = {}
                if os.path.isdir(h):
                    for f in os.listdir(h):
                        mm = re.match(r"(.+)\.(\d{8}-\d{6})\.json$", f)
                        if mm:
                            st.setdefault(mm.group(2), []).append(mm.group(1))
                out = [dict(ts=k, nhan="%s/%s %s:%s:%s" % (k[6:8], k[4:6], k[9:11], k[11:13], k[13:15]), file=sorted(v)) for k, v in sorted(st.items(), reverse=True)]
                return self.send_json(out[:40])
            if u.path == "/api/render":
                j = JOBS.get(q["p"])
                if not j:
                    return self.send_json(dict(running=False, rc=None, log=""))
                rc = j["proc"].poll()
                with open(j["log"], encoding="utf-8", errors="replace") as f:
                    log = f.read()[-6000:]
                return self.send_json(dict(running=rc is None, rc=rc, log=log, giay=round(time.time() - j["start"])))
            if u.path == "/media":
                p = dec(q["f"])
                if not allowed(p):
                    return self.send_error(403)
                return self.send_file(p)
            return self.send_error(404)
        except Exception as e:
            return self.send_json(dict(loi=str(e)), 500)

    def do_POST(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            m = manifest(q["p"])
            if u.path == "/api/save":
                b = self.body()
                if "words" in b and m.get("words"): jsave(m["words"], b["words"], m["_dir"])
                if "panels" in b and m.get("panels"): jsave(m["panels"], b["panels"], m["_dir"])
                if "sfx" in b and m.get("sfx"): jsave(m["sfx"], b["sfx"], m["_dir"])
                if "nhac" in b: jsave(m["nhac"], b["nhac"], m["_dir"])
                if "ghi_chu" in b: jsave(m["ghi_chu"], b["ghi_chu"], m["_dir"])
                return self.send_json(dict(ok=True, luc=datetime.datetime.now().strftime("%H:%M:%S")))
            if u.path == "/api/restore":
                ts = q["ts"]; h = os.path.join(m["_dir"], "_lich-su"); n = 0
                for k in ("words", "panels", "sfx", "nhac", "ghi_chu"):
                    p = m.get(k)
                    if not p:
                        continue
                    bak = os.path.join(h, "%s.%s.json" % (os.path.splitext(os.path.basename(p))[0], ts))
                    if os.path.exists(bak):
                        jsave(p, jload(bak, {}), m["_dir"]); n += 1
                return self.send_json(dict(ok=n > 0, n=n))
            if u.path == "/api/check":
                py = [sys.executable, "-I"]
                out = run(py + [os.path.join(SCRIPTS, "hien_thi.py"), "check", "--words", m["words"], "--panels", m["panels"]], m["_dir"])
                out += "\n" + run(py + [os.path.join(SCRIPTS, "am_nhe.py"), "check", m["sfx"]], m["_dir"])
                return self.send_json(dict(out=out))
            if u.path == "/api/render":
                j = JOBS.get(q["p"])
                if j and j["proc"].poll() is None:
                    return self.send_json(dict(ok=False, loi="đang dựng"))
                cmd = [sys.executable if c == "python" else c for c in m["lenh_dung_lai"]]
                if cmd[0] == sys.executable and "-I" not in cmd:
                    cmd.insert(1, "-I")
                log = os.path.join(m["_dir"], "_lich-su", "dung-lai.log"); os.makedirs(os.path.dirname(log), exist_ok=True)
                lf = open(log, "w", encoding="utf-8")
                env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
                proc = subprocess.Popen(cmd, cwd=m["cwd"], stdout=lf, stderr=subprocess.STDOUT, env=env)
                JOBS[q["p"]] = dict(proc=proc, log=log, start=time.time())
                return self.send_json(dict(ok=True))
            return self.send_error(404)
        except Exception as e:
            return self.send_json(dict(loi=str(e)), 500)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--goc", help="chỉ mở một thư mục video (đóng gói bởi dong_goi.py)"); a = ap.parse_args()
    if a.goc:
        g = os.path.abspath(a.goc.rstrip("\\/.") or a.goc)
        ROOTS[:] = [g]; ALLOW.append(g)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    print("Editor Huy: http://127.0.0.1:%d  (%d dự án)" % (a.port, len(find_projects())), flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
