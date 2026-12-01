"""ÂM THANH AI — một cửa cho giọng đọc tiếng Việt, tách giọng, khử ồn AI, phụ đề khớp từng chữ,
cắt khoảng lặng, thư viện SFX/nhạc CC0 và nhạc AI. Chạy bằng Python hệ thống:
    python -I am_thanh_ai.py <lenh> ...      (xem: python -I am_thanh_ai.py -h)
Các phần nặng (VieNeu, Demucs, WhisperX, ACE-Step) tự chạy trong môi trường riêng của chúng.
Mọi công cụ và tài nguyên đều miễn phí, giấy phép cho phép chia sẻ (Apache/MIT/BSD/Unlicense/CC0).
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, unicodedata
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.environ.get("EVC_ROOT", r"D:\EDIT VIDEO CLAUDE")
AI = os.path.join(ROOT, "TOOLS", "am-thanh-ai")
# .venv = bản GPU (PC có card NVIDIA, gói Full); .venv-cpu = bản nhẹ cho laptop (gói chia sẻ). Ưu tiên GPU nếu có.
_VENV = os.environ.get("EVC_AM_THANH_VENV") or next(
    (v for v in (".venv", ".venv-cpu") if os.path.exists(os.path.join(AI, v, "Scripts", "python.exe"))), ".venv")
VPY = os.path.join(AI, _VENV, "Scripts", "python.exe")
BIN = os.path.join(AI, "bin")
ACE = os.path.join(ROOT, "TOOLS", "ACE-Step-1.5")
APY = os.path.join(ACE, ".venv", "Scripts", "python.exe")
SFX = os.path.join(ROOT, "TU-LIEU", "SFX")
NHAC = os.path.join(ROOT, "TU-LIEU", "NHAC")
AUDIO_EXT = (".wav", ".ogg", ".mp3", ".flac", ".m4a")
os.environ.setdefault("HF_HOME", os.path.join(ROOT, "CACHE", "huggingface"))
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("PYTHONWARNINGS", "ignore")
os.environ["PYTHONIOENCODING"] = "utf-8"


def run(cmd, **kw):
    print("  >", " ".join(f'"{c}"' if " " in str(c) else str(c) for c in cmd)[:300])
    r = subprocess.run([str(c) for c in cmd], **kw)
    if r.returncode: sys.exit(f"Lỗi (mã {r.returncode}) khi chạy {os.path.basename(str(cmd[0]))}")
    return r


def need(p, ten):
    if not os.path.exists(p): sys.exit(f"Chưa cài {ten}: thiếu {p}. Xem SKILL.md phần 'Âm thanh AI' để cài.")


def is_video(p): return os.path.splitext(p)[1].lower() in (".mp4", ".mov", ".mkv", ".webm", ".avi")


def py_inline(py, code, cwd=None):
    """Chạy đoạn mã Python trong môi trường khác (truyền mã qua tệp tạm để tránh lỗi trích dẫn)."""
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f: f.write(code)
    try: run([py, f.name], cwd=cwd)
    finally: os.remove(f.name)


# ---------------- giọng đọc tiếng Việt (VieNeu-TTS, Apache-2.0) ----------------
def giong_list(a):
    need(VPY, "VieNeu-TTS")
    py_inline(VPY, "from vieneu import Vieneu\nv=Vieneu(backend='onnx')\n"
                   "for lab, vid in v.list_preset_voices(): print(f'  {vid:22} {lab}')")


def giong(a):
    need(VPY, "VieNeu-TTS")
    text = open(a.text[1:], encoding="utf-8").read() if a.text.startswith("@") else a.text
    out = os.path.abspath(a.out)
    opts = {"voice": a.giong} if a.giong and not a.mau else {}
    if a.mau: opts["ref_audio"] = os.path.abspath(a.mau)
    if a.style: opts["style"] = a.style
    backend = "" if (a.gpu and _VENV == ".venv") else "backend='onnx'"   # bản CPU luôn dùng ONNX
    py_inline(VPY, f"import json\nfrom vieneu import Vieneu\nv=Vieneu({backend})\n"
                   f"a=v.infer({json.dumps(text, ensure_ascii=False)}, **{json.dumps(opts, ensure_ascii=False)})\n"
                   f"v.save(a, {json.dumps(out)})\nprint('Đã lưu', {json.dumps(out)})")


# ---------------- tách giọng / nhạc (Demucs, MIT) ----------------
def tach(a):
    need(VPY, "Demucs")
    od = os.path.abspath(a.out_dir); os.makedirs(od, exist_ok=True)
    src = os.path.abspath(a.inp); tmp = None
    if is_video(src):
        tmp = os.path.join(od, "_am_thanh_goc.wav"); run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vn", "-ac", "2", "-ar", "44100", tmp]); src = tmp
    run([VPY, "-m", "demucs", "--two-stems=vocals", "-n", a.model, "-o", od, "--filename", "{stem}.{ext}", src])
    sub = os.path.join(od, a.model)
    for s, d in (("vocals.wav", "giong.wav"), ("no_vocals.wav", "nhac.wav")):
        if os.path.exists(os.path.join(sub, s)): shutil.move(os.path.join(sub, s), os.path.join(od, d))
    shutil.rmtree(sub, ignore_errors=True)
    if tmp: os.remove(tmp)
    print("Xong:", os.path.join(od, "giong.wav"), "|", os.path.join(od, "nhac.wav"))


# ---------------- khử ồn AI (DeepFilterNet, MIT/Apache) ----------------
def khu_on(a):
    exe = os.path.join(BIN, "deep-filter.exe"); need(exe, "DeepFilterNet")
    src, out = os.path.abspath(a.inp), os.path.abspath(a.out)
    with tempfile.TemporaryDirectory() as td:
        w = os.path.join(td, "vao.wav")
        run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", w])
        run([exe, "-a", str(a.muc), "-D", "-o", os.path.join(td, "ra"), w])
        clean = os.path.join(td, "ra", "vao.wav")
        if is_video(out):
            run(["ffmpeg", "-y", "-v", "error", "-i", src, "-i", clean, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                 "-c:a", "aac", "-b:a", "192k", "-shortest", out])
        else: shutil.copy(clean, out)
    print("Xong:", out, f"(giới hạn khử {a.muc} dB; giọng bị 'nước' thì giảm --muc 15-20)")


# ---------------- phụ đề khớp từng chữ (WhisperX, BSD-2) ----------------
def phu_de(a):
    exe = os.path.join(AI, _VENV, "Scripts", "whisperx.exe"); need(exe, "WhisperX")
    od = os.path.abspath(a.out_dir); os.makedirs(od, exist_ok=True)
    import importlib.util  # noqa
    gpu = subprocess.run([VPY, "-c", "import torch;print(torch.cuda.is_available())"], capture_output=True, text=True).stdout.strip() == "True"
    run([exe, os.path.abspath(a.inp), "--language", a.lang, "--model", a.model, "--output_dir", od, "--output_format", "all",
         "--device", "cuda" if gpu else "cpu", "--compute_type", "float16" if gpu else "int8", "--highlight_words", "False"]
        # model căn chữ mặc định của WhisperX cho tiếng Việt (vlsp2020) cho mốc sai (dồn về đầu, điểm ~0.01);
        # wav2vec2-base-vietnamese-250h cho mốc đúng (điểm 0.7-0.99) -> dùng mặc định
        + (["--align_model", "nguyenvulebinh/wav2vec2-base-vietnamese-250h"] if a.lang == "vi" else []))
    print("Xong:", od, "(.srt, .json có mốc từng chữ — 'word_segments')")


# ---------------- cắt khoảng lặng (auto-editor, Unlicense) ----------------
def cat_lang(a):
    exe = os.path.join(BIN, "auto-editor.exe"); need(exe, "auto-editor")
    run([exe, os.path.abspath(a.inp), "--margin", a.margin, "--edit", f"audio:threshold={a.nguong}", "-o", os.path.abspath(a.out), "--no-open"])
    print("Xong:", a.out)


# ---------------- thư viện SFX / nhạc CC0 ----------------
VI_EN = {"bấm": "click", "nhấp": "click", "click": "click", "vút": "whoosh", "lướt": "swoosh", "chuyển cảnh": "whoosh",
         "va": "impact", "đập": "impact", "rơi": "drop", "kim loại": "metal", "gỗ": "wood", "kính": "glass", "đồng xu": "coin",
         "tiền": "coin", "chuông": "bell", "lỗi": "error", "sai": "error", "đúng": "confirm", "xác nhận": "confirm",
         "thông báo": "notification", "mở": "open", "đóng": "close", "laser": "laser", "nổ": "explosion", "bước chân": "footstep",
         "cửa": "door", "bài": "card", "xúc xắc": "dice", "chip": "chip", "máy": "computer", "điện tử": "digital", "nhạc hiệu": "jingle",
         "thắng": "jingle", "thua": "lose", "nhảy": "jump", "bật": "pop", "pop": "pop", "gõ": "tap", "lật": "flip", "giấy": "paper"}
MOOD = {"hài": "comedy", "vui": "upbeat", "sôi động": "upbeat", "hùng tráng": "epic", "kịch tính": "epic", "rùng rợn": "horror",
        "kinh dị": "horror", "lãng mạn": "romance", "tình cảm": "romance", "nền phim": "scoring", "điện tử": "electronic",
        "dân tộc": "world", "thư giãn": "zoned", "chill": "zoned", "khác": "miscellaneous"}


def _bo_dau(s): return "".join(c for c in unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D")) if unicodedata.category(c) != "Mn").lower()


def _quet(base):
    return [os.path.join(dp, f) for dp, _, fs in os.walk(base) for f in fs if f.lower().endswith(AUDIO_EXT)]


def sfx_tim(a):
    q = a.tu.lower().strip(); keys = [VI_EN.get(q, q)] + [VI_EN[k] for k in VI_EN if k in q and VI_EN[k] != VI_EN.get(q)]
    keys = [_bo_dau(k) for k in keys if k]
    hits = [p for p in _quet(SFX) if any(k in _bo_dau(os.path.relpath(p, SFX)) for k in keys)]
    print(f"{len(hits)} âm thanh khớp '{a.tu}' (từ khoá: {', '.join(keys)}) — CC0, dùng tự do:")
    for p in hits[:a.n]: print("  ", p)
    if not hits: print("  Không có trong kho. Thử từ tiếng Anh (whoosh, click, impact, coin...) hoặc dùng MCP sfxmint / foley.py.")


def nhac_list(a):
    files = _quet(NHAC)
    tl = MOOD.get(a.the_loai.lower(), a.the_loai.lower()) if a.the_loai else ""
    if tl: files = [f for f in files if tl in _bo_dau(os.path.relpath(f, NHAC))]
    import collections
    if not tl:
        c = collections.Counter(os.path.relpath(f, NHAC).split(os.sep)[-2] for f in files)
        print("Thể loại:", ", ".join(f"{k} ({v})" for k, v in sorted(c.items())), f"| tổng {len(files)} bài CC0")
        print("Tên tiếng Việt dùng được:", ", ".join(MOOD)); return
    for f in files[:a.n]: print("  ", f)


# ---------------- nhạc AI (ACE-Step 1.5, MIT — nhạc tạo ra dùng thương mại được) ----------------
def nhac_ai(a):
    if not os.path.exists(APY):
        sys.exit("Máy này chưa có ACE-Step (bản laptop/chia sẻ không kèm vì cần card NVIDIA, ~15 GB). "
                 "Dùng nhạc CC0 có sẵn: `am_thanh_ai.py nhac <thể loại>` hoặc `music.py gen` (tạo nhạc đơn giản không cần GPU).")
    out = os.path.abspath(a.out); od = os.path.dirname(out); os.makedirs(od, exist_ok=True)
    lyr = "[Instrumental]" if not a.loi else (open(a.loi[1:], encoding="utf-8").read() if a.loi.startswith("@") else a.loi)
    code = f"""import glob, os, shutil, sys, torch
sys.path.insert(0, {json.dumps(ACE)})
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music
dev = "cuda" if torch.cuda.is_available() else "cpu"
dit = AceStepHandler(); dit.initialize_service(project_root={json.dumps(ACE)}, config_path="acestep-v15-turbo", device=dev)
llm = LLMHandler()
try: llm.initialize(checkpoint_dir=os.path.join({json.dumps(ACE)}, "checkpoints"), lm_model_path="acestep-5Hz-lm-0.6B", backend="pt", device=dev)
except Exception as e: print("(bỏ qua LM:", e, ")"); llm = None
p = GenerationParams(caption={json.dumps(a.mo_ta, ensure_ascii=False)}, lyrics={json.dumps(lyr, ensure_ascii=False)},
                     instrumental={not a.loi}, duration={a.dur})
r = generate_music(dit, llm, p, GenerationConfig(batch_size=1, audio_format="wav"), save_dir={json.dumps(od)})
if not r.success: sys.exit("ACE-Step lỗi: " + str(r.error))
shutil.move(r.audios[0]["path"], {json.dumps(out)}); print("Đã lưu", {json.dumps(out)})
"""
    py_inline(APY, code, cwd=ACE)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("giong-list", help="liệt kê giọng Việt có sẵn"); p.set_defaults(f=giong_list)
    p = s.add_parser("giong", help="đọc chữ thành giọng Việt (VieNeu)"); p.add_argument("text", help='câu, hoặc @tep.txt'); p.add_argument("out")
    p.add_argument("--giong", default="Mai Anh"); p.add_argument("--mau", help="file giọng mẫu 3-8s để nhân bản giọng")
    p.add_argument("--style", help="vd tin_tuc"); p.add_argument("--gpu", action="store_true", help="dùng card NVIDIA (nhanh hơn)"); p.set_defaults(f=giong)
    p = s.add_parser("tach", help="tách giọng nói khỏi nhạc (Demucs)"); p.add_argument("inp"); p.add_argument("out_dir")
    p.add_argument("--model", default="htdemucs"); p.set_defaults(f=tach)
    p = s.add_parser("khu-on", help="khử ồn giọng nói bằng AI (DeepFilterNet)"); p.add_argument("inp"); p.add_argument("out")
    p.add_argument("--muc", type=int, default=30, help="giới hạn khử (dB): 15 nhẹ, 30 vừa, 100 tối đa"); p.set_defaults(f=khu_on)
    p = s.add_parser("phu-de", help="phụ đề khớp từng chữ (WhisperX)"); p.add_argument("inp"); p.add_argument("out_dir")
    p.add_argument("--lang", default="vi"); p.add_argument("--model", default="large-v3-turbo"); p.set_defaults(f=phu_de)
    p = s.add_parser("cat-lang", help="cắt khoảng lặng tự động (auto-editor)"); p.add_argument("inp"); p.add_argument("out")
    p.add_argument("--margin", default="0.2s"); p.add_argument("--nguong", default="0.04"); p.set_defaults(f=cat_lang)
    p = s.add_parser("sfx", help="tìm hiệu ứng âm thanh CC0 trong kho"); p.add_argument("tu"); p.add_argument("-n", type=int, default=15); p.set_defaults(f=sfx_tim)
    p = s.add_parser("nhac", help="liệt kê nhạc nền CC0 (theo thể loại)"); p.add_argument("the_loai", nargs="?"); p.add_argument("-n", type=int, default=30); p.set_defaults(f=nhac_list)
    p = s.add_parser("nhac-ai", help="tạo nhạc mới bằng AI (ACE-Step)"); p.add_argument("mo_ta", help="mô tả tiếng Anh, vd 'calm lofi piano'"); p.add_argument("out")
    p.add_argument("--dur", type=float, default=30); p.add_argument("--loi", help="lời hát (hoặc @tep.txt); bỏ trống = nhạc không lời"); p.set_defaults(f=nhac_ai)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
