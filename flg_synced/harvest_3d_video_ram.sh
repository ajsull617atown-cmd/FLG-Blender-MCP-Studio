#!/usr/bin/env bash
set -euo pipefail
URL="${1:?Usage: harvest_3d_video_ram.sh <youtube_or_trailer_url>}"
TMP_RAM="${PREFIX:-/tmp}/tmp/flg_vid_ram_$$"
mkdir -p "$TMP_RAM"
trap 'rm -rf "$TMP_RAM"' EXIT
yt-dlp --no-playlist -f "bestvideo[height<=720][ext=mp4]/best[height<=720]" -o "$TMP_RAM/clip.%(ext)s" "$URL"
ffmpeg -loglevel error -i "$TMP_RAM"/clip.* -vf "fps=0.5" "$TMP_RAM/keyframe_%03d.jpg"
echo "[YT-DLP RAM HARVEST] Extracted $(ls -1 "$TMP_RAM"/keyframe_*.jpg 2>/dev/null | wc -l) keyframes in RAM -> Ready for silent_3d_observer.py (0 bytes left on flash)"
