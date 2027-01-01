#!/bin/bash
# 远程执行：核对成片规格、时长、帧数，并整片解码查错。用法：./验片.sh 2 3 …
cd "$(dirname "$0")"
one(){ f="out/hd/第$1集-正片-1080p.mp4"; [ -f "$f" ] || { echo "$1 没有成片"; return; }
 i=$(ffprobe -v error -select_streams v -show_entries stream=width,height,r_frame_rate,nb_frames,codec_name,bit_rate -show_entries format=duration -of csv=p=0 "$f" | tr '\n' ' ')
 a=$(ffprobe -v error -select_streams a -show_entries stream=codec_name,sample_rate,duration -of csv=p=0 "$f")
 e=$(nice ffmpeg -v error -threads 2 -i "$f" -f null - 2>&1 | wc -l); echo "$1 画面[$i] 声音[$a] 解码错误行=$e"; }
for n in "$@"; do one "$n" & done; wait
