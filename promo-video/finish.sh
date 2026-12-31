#!/bin/bash
# 拼接分段、合入声音、输出成片与封面
cd "$(dirname "$0")"; set -e; O="out/一零科技宣传片.mp4"
nice -n 5 ffmpeg -v error -y -f concat -i work/seg/list.txt -i work/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -maxrate 24M -bufsize 48M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -t 62 -movflags +faststart "$O"
ffmpeg -v error -y -ss 47.2 -i "$O" -frames:v 1 -q:v 2 out/封面.jpg
