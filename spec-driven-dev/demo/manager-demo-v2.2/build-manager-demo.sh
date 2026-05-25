#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
DEMO_DIR="$ROOT/spec-driven-dev/demo/manager-demo-v2.2"
FRAME_DIR="$DEMO_DIR/frames"
SEGMENT_DIR="$DEMO_DIR/segments"
PROTOTYPE="$ROOT/spec-driven-dev/prototype/business-service-workbench-v2.2.html"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
WIDTH=1920
HEIGHT=1080
FPS=25

mkdir -p "$FRAME_DIR" "$SEGMENT_DIR"
rm -f "$FRAME_DIR"/*.png "$SEGMENT_DIR"/*.mp4 "$DEMO_DIR"/concat.txt

capture_html() {
  local label="$1"
  local url="$2"
  local out="$FRAME_DIR/$label.png"
  "$CHROME" --headless --disable-gpu --no-sandbox \
    --run-all-compositor-stages-before-draw \
    --window-size="${WIDTH},${HEIGHT}" \
    --screenshot="$out" "$url" >/dev/null 2>&1
  echo "captured $label"
}

file_url() {
  python3 - "$1" <<'PY'
from pathlib import Path
import sys
print(Path(sys.argv[1]).resolve().as_uri())
PY
}

capture_html "00-cover" "$(file_url "$DEMO_DIR/cover.html")"
capture_html "01-dashboard" "$(file_url "$PROTOTYPE")?view=dashboard"
capture_html "02-customers" "$(file_url "$PROTOTYPE")?view=customers"
capture_html "03-orders" "$(file_url "$PROTOTYPE")?view=orders"
capture_html "04-materials" "$(file_url "$PROTOTYPE")?view=materials"
capture_html "05-assistant" "$(file_url "$PROTOTYPE")?view=assistant"
capture_html "06-portal" "$(file_url "$PROTOTYPE")?view=portal"
capture_html "07-reports" "$(file_url "$PROTOTYPE")?view=reports"
capture_html "08-closing" "$(file_url "$DEMO_DIR/closing.html")"

say -v Tingting -f "$DEMO_DIR/narration.txt" -o "$DEMO_DIR/narration.aiff"
ffmpeg -y -hide_banner -loglevel error -i "$DEMO_DIR/narration.aiff" -ac 2 -ar 44100 "$DEMO_DIR/narration.wav"
ffmpeg -y -hide_banner -loglevel error \
  -i "$DEMO_DIR/narration.wav" \
  -af "loudnorm=I=-16:LRA=11:TP=-1.5" \
  -ac 2 -ar 44100 -c:a libmp3lame -b:a 192k "$DEMO_DIR/narration-check.mp3"

AUDIO_DURATION="$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$DEMO_DIR/narration.wav")"
TARGET_DURATION="$(awk -v d="$AUDIO_DURATION" 'BEGIN { printf "%.3f", d + 1.2 }')"
echo "audio duration: $AUDIO_DURATION"
echo "target video duration: $TARGET_DURATION"

labels=(00-cover 01-dashboard 02-customers 03-orders 04-materials 05-assistant 06-portal 07-reports 08-closing)
weights=(7 10 8 9 12 11 9 9 8)
total_weight=83

for i in "${!labels[@]}"; do
  label="${labels[$i]}"
  weight="${weights[$i]}"
  duration="$(awk -v target="$TARGET_DURATION" -v w="$weight" -v total="$total_weight" 'BEGIN { printf "%.3f", target * w / total }')"
  fade_start="$(awk -v d="$duration" 'BEGIN { v=d-0.25; if (v < 0) v=0; printf "%.3f", v }')"
  segment="$SEGMENT_DIR/${label}.mp4"
  ffmpeg -y -hide_banner -loglevel error \
    -loop 1 -t "$duration" -i "$FRAME_DIR/${label}.png" \
    -vf "scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=increase,crop=${WIDTH}:${HEIGHT},fade=t=in:st=0:d=0.20,fade=t=out:st=${fade_start}:d=0.25,format=yuv420p" \
    -r "$FPS" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p "$segment"
  printf "file '%s'\n" "$segment" >> "$DEMO_DIR/concat.txt"
  echo "segment $label ${duration}s"
done

ffmpeg -y -hide_banner -loglevel error \
  -f concat -safe 0 -i "$DEMO_DIR/concat.txt" \
  -c copy "$DEMO_DIR/silent-demo.mp4"

ffmpeg -y -hide_banner -loglevel error \
  -i "$DEMO_DIR/silent-demo.mp4" \
  -i "$DEMO_DIR/narration-check.mp3" \
  -map 0:v:0 -map 1:a:0 \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -profile:v main -level 4.0 \
  -c:a aac -profile:a aac_low -b:a 192k -ac 2 -ar 44100 \
  -shortest -movflags +faststart "$DEMO_DIR/manager-demo-v2.2-voice-fixed.mp4"

cp "$DEMO_DIR/manager-demo-v2.2-voice-fixed.mp4" "$DEMO_DIR/manager-demo-v2.2.mp4"

ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -show_entries format=duration,size -of default=nw=1 "$DEMO_DIR/manager-demo-v2.2.mp4"
