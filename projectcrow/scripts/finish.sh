#!/bin/bash
# voice final: compose, mix, loudness-normalise to -14 LUFS
set -e; cd /home/user/projectcrow
python3 scripts/crow_compose.py; python3 scripts/crow_audio.py vo=/home/user/projectcrow/audio/vo.wav
M=$(ffmpeg -hide_banner -i audio/crow_mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g(){ echo "$M" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
ffmpeg -v error -y -i renders/crow_noaudio.mp4 -i audio/crow_mix_raw.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),aresample=48000" -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart output/3dhub_CROW_ATM_final.mp4
echo DONE; ls -la output
