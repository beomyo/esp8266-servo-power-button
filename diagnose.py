# LED 诊断固件：用板载 LED 显示执行到哪一步
# LED 在 GPIO2 (D4)，低电平点亮
import machine, time

LED_PIN = 2
led = machine.Pin(LED_PIN, machine.Pin.OUT)

def on():  led.value(0)
def off(): led.value(1)

def blink(n=1, t_on=0.12, t_off=0.12):
    for _ in range(n):
        on(); time.sleep(t_on); off(); time.sleep(t_off)

def report(msg):
    print(msg)

report("=== 诊断开始 ===")
report("复位原因: %d" % machine.reset_cause())

# --- 阶段 1: 3 次快闪 = "板子活着，程序在跑" ---
report("阶段1: 3次快闪 (板子活着)")
blink(3, 0.12, 0.12)
time.sleep(0.8)

# --- 阶段 2: 5 次慢闪 = 倒计时，每秒 1 次 ---
report("阶段2: 5次慢闪 = 倒计时5秒，现在舵机应保持待机")
for i in range(5):
    on(); time.sleep(0.5); off(); time.sleep(0.5)
    report("  倒计时 %d" % (i+1))

# --- 阶段 3: LED 常亮 1.5 秒 = 正在输出按压脉冲 ---
report("阶段3: LED常亮1.5秒 = 舵机应该转到30度")
pwm = machine.PWM(machine.Pin(4)); pwm.freq(50)
pwm.duty_ns(833000)   # 30度
on()
time.sleep(1.5)
pwm.duty_ns(500000)   # 回0度
time.sleep(0.4)
off()
pwm.duty_ns(0); pwm.deinit()

# --- 阶段 4: 2 次快闪 = 完成 ---
report("阶段4: 2次快闪 = 完成")
blink(2, 0.12, 0.12)
time.sleep(0.5)

# --- 阶段 5: 持续心跳 = 停在待机，每2秒闪一下 ---
report("阶段5: 每2秒闪一下 = 心跳，程序存活")
for _ in range(5):
    blink(1, 0.1, 0.1)
    time.sleep(1.9)

report("=== 诊断结束 ===")
off()
