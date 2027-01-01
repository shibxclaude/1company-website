#!/bin/bash
# 同步到远程、抽样并取回样张。用法：./看.sh 取回目录 集号 [间隔 起 止]
cd "$(dirname "$0")"; O=$1; shift; N=$(printf %02d $1); ./同步.sh; mkdir -p $O; rm -f $O/e$N-*.jpg
ssh 192.168.128.3 "cd ~/proj/1company-website/documentary/制作 && LC_ALL=C.UTF-8 nice ../样片/.venv/bin/python -W ignore 样张.py $*" 2>&1 | grep -v frozen
for k in 1 2 3 4 5 6 7 8 9; do scp -q 192.168.128.3:proj/1company-website/documentary/制作/work/$N/样张-$k.jpg $O/e$N-$k.jpg 2>/dev/null || break; done; ls $O/e$N-*
