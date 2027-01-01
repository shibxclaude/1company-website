#!/bin/bash
# 把腾讯云密钥存到本机，仅本用户可读。输入时不显示。请在单独的终端窗口运行，不要在 Claude 对话里运行。
[ -t 0 ] || { echo "请在单独的终端窗口里运行"; exit 1; }
read -rsp "粘贴 SecretId（不会显示），回车：" a; echo; read -rsp "粘贴 SecretKey（不会显示），回车：" b; echo
a=${a//[[:space:]]/}; b=${b//[[:space:]]/}
[[ $a == AKID* && ${#b} -ge 20 ]] || { echo "格式不对：SecretId 应以 AKID 开头。没有保存，请重新运行。"; exit 1; }
umask 077; mkdir -p ~/.config/yiling; printf 'ID=%s\nKEY=%s\n' "$a" "$b" > ~/.config/yiling/tencent.env; chmod 600 ~/.config/yiling/tencent.env
echo "已保存。回到 Claude 说一声“密钥存好了”。"
