#!/bin/bash
# 远程执行：从成片里按间隔抽帧拼图，核对最终画面。用法：./成片样张.sh 集号 [间隔=12 起始=5]  → work/NN/成片样张.jpg
cd "$(dirname "$0")"; n=$1; d=${2:-12}; s=${3:-5}; f="out/hd/第$n集-正片-1080p.mp4"; N=$(printf %02d $n); o=work/$N/cz; rm -rf $o; mkdir -p $o
L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" | cut -d. -f1)
seq $s $d $((L-1)) | xargs -P 6 -I{} sh -c 'nice ffmpeg -v error -threads 1 -ss {} -i "$0" -frames:v 1 -vf scale=384:-1 "$1/$(printf %05d {}).jpg"' "$f" $o
ffmpeg -v error -y -pattern_type glob -i "$o/*.jpg" -vf "tile=8x12" -frames:v 1 -q:v 3 work/$N/成片样张.jpg; echo "$n 抽了 $(ls $o | wc -l) 帧"
