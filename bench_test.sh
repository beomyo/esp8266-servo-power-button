#!/usr/bin/env bash
# 台面测试：清标记 -> 完整跑一次 main.py -> 打印耗时
# 舵机会真实转动，请确保周围安全、不要装横杆时先空转
set -e
cd "$(dirname "$0")"
MPY=/root/esp-venv/bin/mpy
echo ">>> 清除'已按压'标记，模拟首次上电"
$MPY exec "import machine; machine.RTC().memory(b'')"
echo ">>> 开始执行 main.py（下面应看到 0° -> 30° -> 0°）"
$MPY exec "
import machine, time, main
t0=time.time(); main.main(); print('总耗时 %.2fs' % (time.time()-t0))
print('标记已写入:', machine.RTC().memory()==b'\x01\x00\x00\x00')
"
echo ">>> 再跑一次（应立刻 skip，耗时应为 0）"
$MPY exec "
import machine, time, main
t0=time.time(); main.main(); print('二次耗时 %.2fs' % (time.time()-t0))
"
