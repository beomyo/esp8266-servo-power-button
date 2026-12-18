# 部署与测试记录

## 已完成（2026-12-18）

| 步骤 | 结果 |
|---|---|
| 设备转发进 WSL | CH340 `1a86:7523` BUSID `4-1` → `/dev/ttyUSB0` |
| 擦除出厂 AT 固件 | `esptool erase_flash` 成功 |
| 烧录 MicroPython | v1.29.0 (2026-08-24) ESP8266_GENERIC，4MB flash 识别正常 |
| 上传程序 | `main.py`、`test_servo.py` 已写入板子文件系统 |
| PWM 验证 | D2/GPIO4，50Hz，duty 25 = 500us = 0° |
| 端到端测试 | 首次上电 6.00s（5s 延时 + 0.5s 按压 + 0.3s 复位） |
| 重复触发测试 | 已按过标记存在时 0.00s 直接跳过 |
| RTC 标记持久性 | 软复位后 `b'\xaa\xaa\xaa\xaa'` 保留，机制有效 |

## 烧录/部署命令（复现用）

```bash
# 设备不在时先 attach
"/mnt/c/Program Files/usbipd-win/usbipd.exe" attach --wsl --busid 4-1

# 刷固件（会擦除一切）
/root/esp-venv/bin/esptool -p /dev/ttyUSB0 erase_flash
/root/esp-venv/bin/esptool -p /dev/ttyUSB0 --baud 460800 \
    write_flash --flash_size=detect 0 ~/esp-fw/ESP8266_GENERIC-20260824-v1.29.0.bin

# 传文件（mpremote 在本机 CH340 上会因 DTR/RTS 触发自动复位而失败，
# 用自带的小工具 /root/esp-venv/bin/mpy，它以 DTR=RTS=False 打开串口）
/root/esp-venv/bin/mpy put main.py main.py
/root/esp-venv/bin/mpy put test_servo.py test_servo.py
/root/esp-venv/bin/mpy exec "import test_servo"
/root/esp-venv/bin/mpy ls
```

## 已知环境问题

- **mpremote 连不上**：本机 Linux 下 pyserial 打开端口默认拉高 DTR/RTS，
  经 CH340 自动复位电路把 ESP 按在复位/下载模式。`/root/esp-venv/bin/mpy`
  以 `dtr=False, rts=False` 打开端口后正常，用法与 mpremote 的 `exec/put/ls/reset` 类似。
- **usbip 偶尔 `urb->status -104`**：WSL+usbipd 下 CH340 的常见现象，
  esptool 能容忍，纯串口交互时若报错就 `usbipd detach/attach` 一次。

## 当前板子状态

MicroPython 已就位，`main.py` 为最终版参数（REST 0° / PRESS 30° / 延时 5s / 保持 0.5s），
RTC 标记已预置为"已按压"——**现在程序因软复位重启不会动**，
真正断电再上电时会正常按压一次。

重新测试一次完整按压：断电重插 USB，或在 REPL 执行
`import machine; machine.RTC().memory(b''); machine.reset()`
