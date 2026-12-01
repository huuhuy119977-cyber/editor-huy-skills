"""CHẾ ĐỘ VIDEO THÔ (không cần Camtasia): chuẩn bị thư mục làm việc từ MỘT file video bất kỳ (OBS, Camtasia xuất mp4, Loom, QuickTime, ScreenFlow, Bandicam, CapCut, điện thoại...).
Ra: master_16k.wav (âm thanh mono 16 kHz của track âm thanh đầu tiên), segments.json (ánh xạ đồng nhất: thời gian master == thời gian video),
manual_cuts.json (rỗng). Sau đó chạy: transcribe.py -> plan_cuts.py -> (rà tay manual_cuts.json) -> cut_video.py.
usage: python prepare_raw_video.py <video> <thư-mục-làm-việc> [--audio-stream N]"""
import json, os, subprocess, sys
src, W = sys.argv[1], sys.argv[2]
idx = sys.argv[sys.argv.index("--audio-stream") + 1] if "--audio-stream" in sys.argv else "0"
os.makedirs(W, exist_ok=True)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", f"0:a:{idx}", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", os.path.join(W, "master_16k.wav")])
if r.returncode: sys.exit("Không đọc được luồng âm thanh (thử --audio-stream 1 nếu file có nhiều track: mic thường là track 0, âm hệ thống track 1)")
json.dump([{"i": 0, "src": 0, "srcName": os.path.basename(src), "ms": 0.0, "dur": dur, "projStart": 0.0, "masterStart": 0.0}], open(os.path.join(W, "segments.json"), "w"), indent=1)
if not os.path.exists(os.path.join(W, "manual_cuts.json")): open(os.path.join(W, "manual_cuts.json"), "w").write("[]")
print(f"OK: {dur:.1f}s -> {W} (master_16k.wav, segments.json, manual_cuts.json). Copy scripts/ vào thư mục này rồi chạy transcribe.py và plan_cuts.py.")
