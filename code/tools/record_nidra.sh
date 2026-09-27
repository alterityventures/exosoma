#!/bin/bash
# Yoga-nidra narrator capture — Mac mic, 48kHz/24-bit WAV (archive) + MP3 mirror.
# Usage: bash record_nidra.sh "session-name"
set -euo pipefail

NAME="${1:-narrator-$(date +%Y%m%d-%H%M)}"
OUT="$HOME/exosoma/data/narrator-recordings"
mkdir -p "$OUT"
WAV="$OUT/$NAME.wav"
MP3="$OUT/$NAME.mp3"

# 3s test capture first — check input level before committing 30 min
ffmpeg -y -f avfoundation -i ":0" -t 3 -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"

echo ""
read -r -p "Levels OK? (mean should sit around -30 to -22 dB; peaks below -6). Record? [Y/n] " ans
[[ "${ans:-Y}" =~ ^[Nn] ]] && exit 0

# Main capture: default input, 48kHz, 24-bit PCM
ffmpeg -y -f avfoundation -framedist 0 -i ":0" \
  -ar 48000 -ac 1 -c:a pcm_s24le "$WAV" </dev/tty 2>&1 | grep --line-buffered -E "time=|size=" &
FFPID=$!
echo "RECORDING (q to stop when focused). PID $FFPID"
wait $FFPID || true
# MP3 mirror for quick reference
ffmpeg -y -i "$WAV" -c:a libmp3lame -q:a 2 "$MP3" 2>/dev/null
echo "SAVED: $WAV ($(du -h "$WAV" | cut -f1)) and $MP3"