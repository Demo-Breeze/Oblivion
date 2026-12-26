#!/usr/bin/env python3
"""Dino game for a 16x2 HD44780 LCD on a Raspberry Pi 5 (gpiozero).

The dino runs along the bottom row of the screen.
Jump over the cacti. After landing, the dino needs a moment before it can
jump again, so holding the key won't keep it in the air.
Your score goes up every frame and the game gets faster as it does.

Jump: press the button, Space or Enter.  Quit: Ctrl+C.
Run it from a terminal so it can read the keyboard.
"""
import random
import select
import sys
import termios
import tty
from time import sleep, monotonic

from gpiozero import Button, OutputDevice

# ---- Wiring (BCM GPIO numbers, not physical pin numbers) ----
PIN_RS = 25                   # register select: command (low) or character (high)
PIN_E = 24                    # enable: the LCD reads the data pins when this pulses
PIN_DATA = (23, 18, 15, 14)   # LCD D4, D5, D6, D7 (4-bit mode)

PIN_BUTTON = 17               # push button between this pin and GND

# ---- Game settings ----
WIDTH = 16                    # characters per row on the LCD
DINO_COL = 1                  # column where the dino stays
JUMP_TICKS = 4                # how many frames a jump lasts
COOLDOWN_TICKS = 2            # frames on the ground before the next jump


class LCD:
    """Minimal driver for an HD44780 LCD in 4-bit mode."""

    def __init__(self):
        self.rs = OutputDevice(PIN_RS)
        self.e = OutputDevice(PIN_E)
        self.data = [OutputDevice(p) for p in PIN_DATA]

        # Start-up sequence from the datasheet: wait for power to settle,
        # send 0x3 three times to reset, then 0x2 to select 4-bit mode.
        sleep(0.05)
        for nibble in (0x3, 0x3, 0x3, 0x2):
            self._nibble(nibble)
            sleep(0.005)
        # 0x28 = 4-bit, 2 lines; 0x0C = display on, no cursor;
        # 0x06 = move right after each character
        for cmd in (0x28, 0x0C, 0x06):
            self.command(cmd)
        self.clear()

    def _nibble(self, value):
        """Put 4 bits on D4-D7 and pulse E so the LCD reads them."""
        for bit, pin in enumerate(self.data):
            pin.value = (value >> bit) & 1
        self.e.on()
        sleep(0.000002)
        self.e.off()
        sleep(0.00005)        # give the LCD time to process

    def _byte(self, value, is_char):
        """Send 8 bits as two halves, high half first."""
        self.rs.value = is_char
        self._nibble(value >> 4)
        self._nibble(value & 0x0F)

    def command(self, value):
        """Send an instruction, such as clear or move the cursor."""
        self._byte(value, False)

    def clear(self):
        self.command(0x01)
        sleep(0.002)          # clearing is slower than other commands

    def write(self, row, text):
        """Write a full row (0 = top, 1 = bottom), padded with spaces."""
        # 0x80 sets the cursor address; the second row starts at 0x40
        self.command(0x80 + 0x40 * row)
        for ch in text[:WIDTH].ljust(WIDTH):
            self._byte(ord(ch), True)

    def create_char(self, slot, rows):
        """Store a custom 5x8 character in one of the LCD's 8 slots."""
        self.command(0x40 + slot * 8)
        for r in rows:
            self._byte(r, True)


# ---- Button ----
# gpiozero turns on the internal pull-up, so no resistor is needed.
button = Button(PIN_BUTTON, bounce_time=0.02)
button_hit = False            # set by a press, cleared when the game reads it


def on_button():
    """gpiozero calls this once per press (holding doesn't repeat it)."""
    global button_hit
    button_hit = True


button.when_pressed = on_button


def key_pressed():
    """True if the button, Space or Enter was pressed since the last check.

    select() with a timeout of 0 checks for input without pausing the game.
    All waiting keys are read, so old presses don't pile up.
    """
    global button_hit
    hit = button_hit
    button_hit = False
    while select.select([sys.stdin], [], [], 0)[0]:
        if sys.stdin.read(1) in (" ", "\n"):
            hit = True
    return hit


# ---- Custom characters ----
# Each number is one row of 5 pixels (1 = lit), listed top to bottom.
# The two dino frames differ in the bottom row, which animates the legs.
DINO_A = [0b00111, 0b00101, 0b00111, 0b10110, 0b11111, 0b01110, 0b01010, 0b01000]
DINO_B = [0b00111, 0b00101, 0b00111, 0b10110, 0b11111, 0b01110, 0b01010, 0b00010]
CACTUS = [0b00100, 0b00101, 0b10101, 0b10101, 0b10111, 0b11100, 0b00100, 0b00100]


def wait_for_jump():
    """Pause until Space or Enter is pressed."""
    key_pressed()             # throw away keys typed during the last game
    while not key_pressed():
        sleep(0.02)


def play(lcd):
    """Run one game and return the final score."""
    obstacles = []            # columns that hold a cactus
    jump = 0                  # frames left in the air (0 = on the ground)
    cooldown = 0              # frames to wait after landing
    score = 0
    tick = 0.25               # seconds per frame (smaller = faster)
    gap = 0                   # frames since the last new obstacle

    while True:
        # Move everything one column left, dropping what leaves the screen.
        # A new cactus needs a minimum gap: time to jump, land and recover.
        obstacles = [x - 1 for x in obstacles if x > 0]
        gap += 1
        if gap >= JUMP_TICKS + COOLDOWN_TICKS + 1 and random.random() < 0.3:
            obstacles.append(WIDTH - 1)
            gap = 0

        # Keep checking the keyboard for the whole frame, so no press is missed.
        # Presses made in the air or during the cooldown are ignored.
        end = monotonic() + tick
        wants_jump = False
        while monotonic() < end:
            wants_jump = key_pressed() or wants_jump
            sleep(0.01)
        if jump == 0:
            if cooldown:
                cooldown -= 1
            elif wants_jump:
                jump = JUMP_TICKS

        # Build both rows as lists of characters, then send them to the LCD.
        # \x02 is the cactus (custom character slot 2).
        sky = [" "] * WIDTH
        ground = [" "] * WIDTH
        text = str(score)
        sky[WIDTH - len(text):] = text
        for x in obstacles:
            ground[x] = "\x02"
        dino = chr(score % 2)
        if jump:
            sky[DINO_COL] = dino
        else:
            ground[DINO_COL] = dino

        lcd.write(0, "".join(sky))
        lcd.write(1, "".join(ground))

        # Collision: a cactus reached the dino while it was on the ground
        if jump == 0 and DINO_COL in obstacles:
            return score

        if jump:
            jump -= 1
            if jump == 0:
                cooldown = COOLDOWN_TICKS   # just landed
        score += 1
        tick = max(0.1, 0.25 - score * 0.0007)   # speed up, to a limit


def main():
    if not sys.stdin.isatty():
        sys.exit("Please run this from a terminal: python3 dino.py")

    lcd = LCD()
    # Slots: 0 and 1 = dino frames, 2 = cactus
    for slot, pattern in enumerate((DINO_A, DINO_B, CACTUS)):
        lcd.create_char(slot, pattern)

    # cbreak mode delivers each key immediately, without waiting for Enter.
    # The old settings are saved so the terminal can be restored on exit.
    old = termios.tcgetattr(sys.stdin)
    tty.setcbreak(sys.stdin.fileno())

    best = 0                  # best score since the script started
    try:
        lcd.write(0, "   DINO  RUN")
        lcd.write(1, " Jump to start")
        while True:
            wait_for_jump()
            lcd.clear()
            score = play(lcd)
            best = max(best, score)
            sleep(1)          # show the crash for a moment
            lcd.write(0, f"GAME OVER  {score}")
            lcd.write(1, f"Best: {best}")
            sleep(0.5)
    except KeyboardInterrupt:
        pass                  # Ctrl+C quits quietly
    finally:
        lcd.clear()
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old)


if __name__ == "__main__":
    main()