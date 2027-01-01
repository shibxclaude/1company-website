#!/bin/bash
# 本机执行：把若干集排进远程渲染队列（混音 → 高清正片），一次只渲一集。用法：./出片.sh 2 3 …
cd "$(dirname "$0")"; ./同步.sh
for n in "$@"; do ssh -n 192.168.128.3 "cd ~/proj/1company-website/documentary/制作 && mkdir -p log && tmux new-session -d -s hd$n \"export LC_ALL=C.UTF-8; flock /tmp/yiling-hd.lock sh -c 'P=../样片/.venv/bin/python; nice \\\$P -W ignore 混音.py $n && nice \\\$P -u 正片.py $n --jobs 28' > log/hd$n.log 2>&1\""; sleep 2; done; ssh -n 192.168.128.3 'tmux ls'
