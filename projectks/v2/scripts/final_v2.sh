#!/bin/bash
# Khan Sir Accident v2 — full rebuild from code.
#   1) render all 3D shots (Blender 5.x bpy, Cycles CPU)   [skip with SKIP_RENDER=1; existing frames are never re-rendered]
#   2) SFX-only mix -> loudnorm -14 LUFS / -1.5 dBTP       [pass vo=path/to/vo.wav vo_offset=0 to mix the VO in]
#   3) composite 1080x1920 30 fps frames -> H.264, mux -> output/3dhub_Khan_Sir_Accident_v2.mp4
set -e
cd "$(dirname "$0")"
if [ -z "$SKIP_RENDER" ]; then
  python3 v2_drive.py -- only=s01,s07a,s07b,s07c,s05,s06,s04,s03
  python3 v2_after.py -- mode=night res=0.6 spp=8
  python3 v2_after.py -- mode=dawn res=0.6 spp=8
  python3 v2_after.py -- mode=sunrise res=0.6 spp=8
  python3 v2_map.py -- res=0.6667 spp=12
  python3 v2_info.py -- res=0.6667 spp=16
  python3 v2_court2.py -- res=0.6667 spp=12
fi
python3 v2_audio.py "$@"
ffmpeg -loglevel error -y -i ../audio/v2_mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 ../audio/v2_mix_final.wav
python3 v2_compose.py out=../renders/v2_noaudio.mp4
python3 v2_thumb.py 30
mkdir -p ../../output
OUT=${OUT:-../../output/3dhub_Khan_Sir_Accident_v2.mp4}
ffmpeg -loglevel error -y -i ../renders/v2_noaudio.mp4 -i ../audio/v2_mix_final.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate -show_entries format=duration,size "$OUT"
