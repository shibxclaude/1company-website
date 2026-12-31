#!/bin/bash
# 两路并行渲染 → 拼接 → 合成声音。改了画面请先删 work/seg
cd "$(dirname "$0")"; mkdir -p work/seg out; V=../documentary/样片/.venv/bin/python
C=$(ls -d ~/.claude/plugins/cache/cinetic/cinetic/*/skills/cinetic-studio/scripts | tail -1)
seg(){ [ -f work/seg/$1.mp4 ] || $V "$C/canvas_movie.py" film/index.html --movie work/seg/$1.mp4 --range $2 $3 --samples 1 --threads 1 --channel chrome; }
(seg 1 0 1152; seg 2a 1152 1926; seg 3 2700 4000) & (seg 2b 1926 2700; seg 4 4000 5400) & wait
for s in 1 2a 2b 3 4; do [ -f work/seg/$s.mp4 ] || exit 1; echo "file 'seg/$s.mp4'"; done > work/list.txt
ffmpeg -v error -y -f concat -safe 0 -i work/list.txt -i work/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -t 180 "out/一零科技-2027新年贺词.mp4" && echo DONE
