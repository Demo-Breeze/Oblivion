
from time import sleep
from smbus2 import SMBus
from gpiozero import Button,LED
up,down,left,right = LED(5),LED(6),LED(13),LED(19)

ADDR = 0x4B
button = Button(17)  # internal pull-up, pressed = low

def read_adc(bus, ch):
    # single-ended, external reference, ADC on
    sel = ((ch >> 1) | ((ch & 1) << 2))  # chip's odd channel order
    return bus.read_byte_data(ADDR, 0x84 | (sel << 4))

def scale(raw, center, deadzone=0.08):
    v = (raw - center) / (center if raw < center else 255 - center)
    return 0.0 if abs(v) < deadzone else max(-1.0, min(1.0, v))

with SMBus(1) as bus:
    # don't touch the stick during startup
    cx = read_adc(bus, 0)
    cy = read_adc(bus, 1)

    while True:
        x = scale(read_adc(bus, 0), cx)
        y = -scale(read_adc(bus, 1), cy)
        up.value = y > 0.3
        down.value = y < -0.3
        left.value = x < -0.3
        right.value = x > 0.3
        if y == 0.00:
            y = abs(y)
        print(f"x={x:+.2f}  y={y:+.2f}  button={button.is_pressed}")
        sleep(0.05)
