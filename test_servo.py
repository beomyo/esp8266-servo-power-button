# 舵机标定/测试脚本：不自动按压，只在 REPL 里手动测试角度
# 用法：mpremote connect /dev/ttyUSB0 fs cp test_servo.py :test_servo.py
#      然后 mpremote connect /dev/ttyUSB0 exec "exec(open('test_servo.py').read())"
# 或在 REPL 里 import test_servo
import time
import main as m

s = m.Servo(m.SERVO_PIN)

def go(deg, hold=0.5):
    print("->", deg, "°")
    s.angle(deg)
    time.sleep(hold)

if __name__ == "__main__":
    print("REST", m.REST_ANGLE, "PRESS", m.PRESS_ANGLE)
    go(m.REST_ANGLE, 1)
    go(m.PRESS_ANGLE, 1)     # 观察横杆是否刚好压到按键
    go(m.REST_ANGLE, 1)
    print("标定完成；如需微调改 main.py 的 REST_ANGLE/PRESS_ANGLE/MIN_US/MAX_US")
