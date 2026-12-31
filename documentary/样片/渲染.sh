#!/bin/bash
# 两路并行分段渲染 → 拼接 → 合成声音。已有分段会跳过；改了 film.js 请先删 work/seg
cd "$(dirname "$0")"; mkdir -p work/seg out
C=$(ls -d ~/.claude/plugins/cache/cinetic/cinetic/*/skills/cinetic-studio/scripts | tail -1)
seg(){ [ -f work/seg/$1.mp4 ] || .venv/bin/python "$C/canvas_movie.py" film/index.html --movie work/seg/$1.mp4 --range $2 $3 --samples $4 --threads 1 --channel chrome; }
(seg 1 0 210 2; seg 2 210 1300 1; seg 3 1300 2380 1; seg 5 3560 4300 1) & (seg 4a 2380 2960 2; seg 4b 2960 3560 2; seg 6 4300 5340 1) & wait
ls work/seg/{1,2,3,4a,4b,5,6}.mp4 >/dev/null || exit 1
for s in 1 2 3 4a 4b 5 6; do echo "file 'seg/$s.mp4'"; done > work/list.txt
ffmpeg -v error -y -f concat -safe 0 -i work/list.txt -i work/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -t 178 "out/一与零-第1集开头-样片.mp4" && echo DONE
