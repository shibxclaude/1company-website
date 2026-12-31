#!/bin/bash
# 在独立、限内存的隔间里运行重活：超限只结束它自己，不会连累终端和 Claude。用法：稳跑.sh [内存上限，默认 1300M] 命令…
M=1300M; [[ $1 =~ ^[0-9]+[MG]$ ]] && { M=$1; shift; }
exec systemd-run --user --scope -q --collect -p MemoryMax=$M -p MemorySwapMax=200M nice "$@"
