#!/usr/bin/env bash
# Check and install what the skill needs. Safe to run again. Prints everything it installs.
set -u; HERE="$(cd "$(dirname "$0")/.." && pwd)"; ok=1
need(){ command -v "$1" >/dev/null 2>&1; }
echo "== smartclip setup =="
need ffmpeg && need ffprobe && echo "ok  ffmpeg" || { echo "MISSING ffmpeg   -> macOS: brew install ffmpeg | Windows: winget install ffmpeg | Linux: apt install ffmpeg"; ok=0; }
PY=""; for c in python3.12 python3.11 python3.10 python3; do need $c && { PY=$c; break; }; done
[ -n "$PY" ] && echo "ok  $PY" || { echo "MISSING python 3.10-3.12 -> https://www.python.org/downloads/"; ok=0; }
[ $ok -eq 1 ] || { echo "Install the missing tools above, then run this again."; exit 1; }
ffmpeg -hide_banner -filters 2>/dev/null | grep -q " ass " || { echo "MISSING: this ffmpeg has no 'ass' subtitle filter (libass). Install a full build (macOS: brew install ffmpeg)."; exit 1; }
if [ ! -d "$HERE/.venv" ]; then echo "creating python environment in $HERE/.venv"; $PY -m venv "$HERE/.venv" || exit 1; fi
"$HERE/.venv/bin/pip" -q install --upgrade pip >/dev/null
echo "installing python packages: faster-whisper numpy"
"$HERE/.venv/bin/pip" -q install faster-whisper numpy || exit 1
"$HERE/.venv/bin/python" "$HERE/scripts/make_sfx.py" || exit 1
echo "== ready ==  (run the scripts with $HERE/.venv/bin/python)"
