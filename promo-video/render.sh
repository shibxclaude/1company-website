#!/bin/bash
# 分段渲染（已完成的段自动跳过）→ 拼接 → 合入声音
cd "$(dirname "$0")"; mkdir -p work/seg out; set -o pipefail
render(){ local a=$1 b=$2 s=$3 o=work/seg/$(printf %04d $1).mkv; [ -f $o ] && return
 nice -n 10 work/film $a $b 1 1 $s | nice -n 10 ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x804 -r 24 -i - \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,pad=1920:1080:0:138:black" -c:v libx264 -preset veryfast -crf 11 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv $o.part.mkv && mv $o.part.mkv $o && echo "$(date +%T) $a-$b"; }
for x in "0 121 4" "121 217 4" "217 314 4" "314 399 4" "399 484 4" "484 570 8" "570 655 4" "655 740 4" "740 783 8" "783 826 5" "826 996 1" "996 1082 4" "1082 1167 6" "1167 1252 4" "1252 1488 1"; do render $x || exit 1; done
ls work/seg/????.mkv | sed "s#work/seg/\(.*\)#file '\1'#" > work/seg/list.txt; echo SEGMENTS_DONE
