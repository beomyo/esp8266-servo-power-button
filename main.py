# ESP8266 + SG90 上电延时自动按压笔记本电源键
# 上电 -> 延时 BOOT_DELAY_S -> 横杆转 PRESS_ANGLE 保持 PRESS_HOLD_S -> 复位到 REST_ANGLE
# 每次真正上电只按一次（软复位/看门狗复位不会重复按）
import machine, time

# ---------------- 可调参数 ----------------
SERVO_PIN    = 4        # D2 / GPIO4
MIN_US       = 500      # 舵机 0° 脉宽(us)，常见 500~2500
MAX_US       = 2500     # 舵机 180° 脉宽(us)，若舵机是 1000~2000 请改这里
REST_ANGLE   = 0        # 待机角
PRESS_ANGLE  = 30       # 按压角（横杆转 30°）
BOOT_DELAY_S = 5        # 上电后延时几秒再按
PRESS_HOLD_S = 0.5      # 按压保持时间
HOLD_AT_REST = False    # 结束后断开舵机脉冲（松力、不发热、省电）
DETACH_DELAY_S = 1.0    # 回位后等多久再松力，留时间让横杆落回
FREQ         = 50       # 舵机 PWM 频率 50Hz
# ------------------------------------------

US_PER_DEG = (MAX_US - MIN_US) / 180.0
PERIOD_US  = 1000000 // FREQ
FLAG       = b"\x01\x00\x00\x00"


def us_for_deg(deg):
    deg = max(0.0, min(180.0, deg))
    return int(MIN_US + deg * US_PER_DEG)


class Servo:
    """用 machine.PWM 直接输出舵机脉宽。

    ESP8266 的 PWM 占空比分辨率是 10 位(0..1023)，按 50Hz/20ms 周期换算。
    """

    def __init__(self, pin_no):
        self.pin_no = pin_no
        self.pwm = None
        self._start()

    def _start(self):
        self.pwm = machine.PWM(machine.Pin(self.pin_no))
        self.pwm.freq(FREQ)

    def _write_us(self, us):
        if self.pwm is None:
            self._start()          # detach() 之后重新输出要先重建 PWM
        duty = int(us * 1023 / PERIOD_US)
        self.pwm.duty(max(0, min(1023, duty)))

    def angle(self, deg):
        self._write_us(us_for_deg(deg))

    def detach(self):
        """停止脉冲，舵机松力（省电、不发热）。"""
        if self.pwm is not None:
            self.pwm.deinit()
            self.pwm = None


def _already_pressed():
    return machine.RTC().memory() == FLAG


def _mark_pressed():
    machine.RTC().memory(FLAG)


def main():
    servo = Servo(SERVO_PIN)

    # 1) 只按一次：RTC RAM 在软复位/看门狗复位后保留，真正断电才清零
    #    先判断再动：软复位时根本不给舵机输出脉冲，横杆保持原位
    if _already_pressed():
        print("本次上电已按过，跳过 | 复位原因:", machine.reset_cause())
        return

    print("上电 | 复位原因:", machine.reset_cause())

    # 2) 立刻给出待机角，避免上电时信号悬空乱抖
    servo.angle(REST_ANGLE)
    print("待机 %d°，%d 秒后按压" % (REST_ANGLE, BOOT_DELAY_S))
    time.sleep(BOOT_DELAY_S)

    # 先立标记再动：万一舵机堵转把 ESP 拉到掉电重启，也不会陷入"反复戳电源键"
    _mark_pressed()

    print("按压：转到 %d° 保持 %.2fs" % (PRESS_ANGLE, PRESS_HOLD_S))
    servo.angle(PRESS_ANGLE)
    time.sleep(PRESS_HOLD_S)

    print("复位到 %d°" % REST_ANGLE)
    servo.angle(REST_ANGLE)
    time.sleep(DETACH_DELAY_S)

    if not HOLD_AT_REST:
        servo.detach()          # 断开脉冲：舵机松力，不嗡嗡响、不发热
        print("舵机已松力")
    print("完成")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # 出错也尽量把舵机放回待机角，避免机械结构卡在按压位
        try:
            Servo(SERVO_PIN).angle(REST_ANGLE)
        except Exception:
            pass
        print("ERROR:", e)
        raise
