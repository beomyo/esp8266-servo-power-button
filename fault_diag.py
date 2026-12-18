# ============================================================
#  舵机故障 LED 诊断固件 —— 无需电脑，接 5V 电源即自动运行
#  板载 LED = GPIO2(D4)，低电平点亮   舵机信号 = D2(GPIO4)
#
#  ── 灯语（一圈约 12 秒，无限循环）──
#   ① 开机 2 次快闪                  = 固件启动正常
#   ② 灭 2 秒                        = 舵机在 0°(待机)
#   ③ 【灯常亮 5 秒】                = 舵机在 90°，正在通电保持
#        ★ 这 5 秒用手拧舵盘 ★
#        · 拧不动 / 有劲  → 舵机有电，硬件正常 ✓
#        · 轻松拧动无阻力 → 舵机没通电（VCC/GND 或舵机坏）✗
#   ④ 灯亮 1 次短闪后灭 2 秒         = 舵机在 180°
#
#  ── 判断"供电崩溃"（最常见的真故障）──
#   正常：开机只闪 2 次，之后一直按上面循环。
#   异常：灯突然又"闪 2 次"或不断重启 → 舵机转动把板子拉掉电。
#          → 必须换独立 5V/1A 电源 + 共地。
# ============================================================
import machine, time

LED, SIG = 2, 4
led = machine.Pin(LED, machine.Pin.OUT)

def blink(n, t=0.09):
    for _ in range(n):
        led.value(0); time.sleep(t)
        led.value(1); time.sleep(t)

def hold(pwm, deg, secs, solid):
    pwm.duty_ns(int((500 + deg * 2000.0 / 180.0) * 1000))
    led.value(0 if solid else 1)
    time.sleep(secs)

led.value(1)
print('BOOT')
blink(2)                 # ① 开机 2 次快闪
time.sleep(0.6)

pwm = machine.PWM(machine.Pin(SIG)); pwm.freq(50)
print('LOOP')
try:
    while True:
        hold(pwm, 0, 2.0, False)          # ② 0° 灯灭 2s
        hold(pwm, 90, 5.0, True)          # ③ 90° 灯常亮 5s ★用力窗口★
        led.value(1)
        hold(pwm, 180, 2.0, False)        # ④ 180°
        blink(1, 0.06); time.sleep(1.0)   # ④ 标记一次短闪
        print('.')
except Exception as e:
    print('ERR', repr(e))
    try: pwm.duty_ns(0); pwm.deinit()
    except Exception: pass
    led.value(1)
    raise
