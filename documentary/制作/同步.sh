#!/bin/bash
# 把画面与脚本同步到远程渲染机（不传私密文件与密钥）。用法：./同步.sh
cd "$(dirname "$0")"; exec rsync -a --exclude=work --exclude=out --exclude=__pycache__ ./ 192.168.128.3:proj/1company-website/documentary/制作/
