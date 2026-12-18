#!/usr/bin/env bash
# 真实按压一次：清标记并软重启，板子随后自动跑 main.py
# 用法：摆好机械结构后执行，5 秒后按压一次
set -e
cd "$(dirname "$0")"
MPY=/root/esp-venv/bin/mpy
echo ">>> 清除标记并软重启，5 秒后按压..."
$MPY exec "import machine; machine.RTC().memory(b''); machine.reset()" || true
