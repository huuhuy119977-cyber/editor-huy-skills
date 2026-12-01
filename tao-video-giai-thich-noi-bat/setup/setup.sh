#!/usr/bin/env bash
# Cài tự động mọi thứ skill tao-video-giai-thich-noi-bat cần trên macOS (Homebrew) hoặc Linux Debian/Ubuntu (apt):
# Node.js 22+, ffmpeg/ffprobe, Google Chrome/Chromium, Python 3 + môi trường Python riêng có edge-tts + thư viện npm.
# Chạy: bash "<thư mục skill>/setup/setup.sh"   (chạy lại bao nhiêu lần cũng được)
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
missing=()
has() { command -v "$1" >/dev/null 2>&1; }
node_major() { has node && node -v | sed -E 's/^v([0-9]+).*/\1/' || echo 0; }
chrome_ok() { for p in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" /usr/bin/google-chrome /usr/bin/google-chrome-stable /usr/bin/chromium /usr/bin/chromium-browser; do [ -x "$p" ] && { echo "$p"; return 0; }; done; return 1; }
OS="$(uname -s)"
SUDO=""; [ "$(id -u)" -ne 0 ] && has sudo && SUDO="sudo"

install_pkgs() {   # $1 = gói brew, $2 = gói apt
  if [ "$OS" = Darwin ]; then
    if ! has brew; then
      echo "  Đang cài Homebrew..."; NONINTERACTIVE=1 /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
      eval "$(/opt/homebrew/bin/brew shellenv 2>/dev/null || /usr/local/bin/brew shellenv)"
    fi
    brew install $1
  elif has apt-get; then
    $SUDO apt-get update -qq && $SUDO apt-get install -y $2
  else
    echo "  Không có brew/apt: cài thủ công $1 rồi chạy lại setup."
  fi
}

echo "== Cài đặt skill tao-video-giai-thich-noi-bat =="
echo "[1/6] Node.js 22+"
if [ "$(node_major)" -lt 22 ]; then
  if [ "$OS" = Darwin ]; then install_pkgs node ""
  elif has apt-get; then curl -fsSL https://deb.nodesource.com/setup_22.x | $SUDO -E bash - && $SUDO apt-get install -y nodejs
  fi
fi
[ "$(node_major)" -ge 22 ] && echo "  OK node $(node -v)" || missing+=("Node.js 22+")

echo "[2/6] ffmpeg + ffprobe"
{ has ffmpeg && has ffprobe; } || install_pkgs ffmpeg ffmpeg
{ has ffmpeg && has ffprobe; } && echo "  OK ffmpeg" || missing+=("ffmpeg/ffprobe")

echo "[3/6] Google Chrome / Chromium"
if ! chrome_ok >/dev/null; then
  if [ "$OS" = Darwin ]; then install_pkgs "--cask google-chrome" ""; else install_pkgs "" chromium || install_pkgs "" chromium-browser; fi
fi
chrome_ok >/dev/null && echo "  OK $(chrome_ok)" || missing+=("Chrome")

echo "[4/6] Python 3"
has python3 || install_pkgs python python3
if [ "$OS" != Darwin ] && has apt-get && ! python3 -m venv --help >/dev/null 2>&1; then $SUDO apt-get install -y python3-venv; fi
has python3 && echo "  OK $(python3 --version)" || missing+=("Python 3")

echo "[5/6] Môi trường Python riêng + edge-tts"
VPY="$SKILL/.venv/bin/python"
[ -x "$VPY" ] || { has python3 && python3 -m venv "$SKILL/.venv"; }
if [ -x "$VPY" ]; then
  "$VPY" -c "import edge_tts" 2>/dev/null || "$VPY" -m pip install --quiet --disable-pip-version-check edge-tts
  "$VPY" -c "import edge_tts" 2>/dev/null && echo "  OK edge-tts" || missing+=("edge-tts (Python)")
else missing+=("edge-tts (Python)"); fi

echo "[6/6] Thư viện npm (khoảng 445 MB, chỉ tải lần đầu)"
if [ "$(node_major)" -ge 22 ]; then
  [ -d "$SKILL/node_modules/gsap" ] || (cd "$SKILL" && npm ci --no-audit --no-fund)
  [ -d "$SKILL/node_modules/gsap" ] && echo "  OK node_modules" || missing+=("thư viện npm")
else missing+=("thư viện npm (cần Node trước)"); fi

if [ ${#missing[@]} -gt 0 ]; then echo "CHƯA XONG, còn thiếu: ${missing[*]}"; exit 1; fi
date -u +%FT%T > "$SKILL/.setup-ok"
echo "SETUP XONG. Video sẽ lưu ở: $(node "$SKILL/engine/cli.mjs" where)"
