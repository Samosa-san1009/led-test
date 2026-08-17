#!/usr/bin/env python3
"""
rgb_led_test.py -- Interactive PWM test for a multicolor (RGB) LED on a
Raspberry Pi 5.

WHAT THIS SCRIPT DOES
  1. Voltage check   - reads whether the LED's COMMON leg is sitting at
                        ~3.3V or ~0V, using a spare GPIO pin as a digital
                        input.
  2. Type detection  - figures out whether the LED is COMMON CATHODE or
                        COMMON ANODE by briefly pulsing the red channel
                        both ways and asking you which one lit up.
  3. Color cycle     - PWM-drives RED, GREEN, BLUE, then WHITE, waiting
                        for you to type "y" before moving to the next
                        color.

PINS USED (physical/BOARD numbering)
  These were chosen specifically to avoid 1, 6, 23, 19, 22, 18, 24,
  which are already in use elsewhere on this Pi.

    Physical pin 29  (BCM GPIO5)   -> Sense pin (common leg voltage check)
    Physical pin 11  (BCM GPIO17)  -> Red
    Physical pin 13  (BCM GPIO27)  -> Green
    Physical pin 15  (BCM GPIO22)  -> Blue
    Physical pin 9 / 14 / 20, etc. -> any free GND pin, for the LED's
                                       common leg during steps 2 and 3
                                       (common cathode) or a free 3V3
                                       pin (physical 1 or 17) for
                                       common anode -- NOT the sense pin
                                       itself, see notes below.

WIRING NOTES / SAFETY
  - Each color leg needs its own current-limiting resistor (typically
    150-330 ohm for a bare LED at 3.3V logic levels). Don't skip this.
  - GPIO pins on a Pi can only safely see 0V-3.3V. Before connecting the
    LED's common leg to the sense pin (physical 29) in Step 1, check
    with a multimeter that the leg never sees more than 3.3V (e.g. it
    isn't wired to the 5V rail). If in doubt, measure first -- a 5V
    common leg wired into a GPIO pin can damage the Pi.
  - During Step 1, only the common leg needs to be wired to the sense
    pin. Leave R/G/B legs disconnected until Step 2/3 so you're not
    guessing what's lighting up.

REQUIREMENTS (on the Pi, not here)
    sudo apt install python3-lgpio
    pip install gpiozero
"""

import sys
import time

from gpiozero import Device, DigitalInputDevice, RGBLED

try:
    from gpiozero.pins.lgpio import LGPIOFactory
    Device.pin_factory = LGPIOFactory()
except Exception as e:
    print(f"Warning: could not force lgpio pin factory ({e}); "
          f"falling back to gpiozero's default.")

# --- Pin configuration (BCM numbers) ---------------------------------
SENSE_PIN = 5    # physical pin 29
RED_PIN = 17     # physical pin 11
GREEN_PIN = 27   # physical pin 13
BLUE_PIN = 22    # physical pin 15


def ask_yes(prompt):
    """Blocks until the user types y/n, returns True/False."""
    while True:
        ans = input(f"{prompt} [y/n]: ").strip().lower()
        if ans in ("y", "yes"):
            return True
        if ans in ("n", "no"):
            return False
        print("Please answer y or n.")


def detect_voltage():
    print("\n=== STEP 1: Voltage check on the LED's common leg ===")
    print("Connect ONLY the LED's common leg to physical pin 29 (BCM GPIO5).")
    print("Leave the red/green/blue legs disconnected for now.")
    print("(Reminder: verify with a multimeter first that this leg never")
    print(" exceeds 3.3V before wiring it to a GPIO pin.)")
    input("Press Enter once it's connected...")

    sense = DigitalInputDevice(SENSE_PIN, pull_up=False)
    time.sleep(0.2)
    reading = sense.value
    sense.close()

    if reading:
        print("Reading: HIGH (~3.3V) on the common leg.")
    else:
        print("Reading: LOW (~0V, or nothing connected) on the common leg.")

    print("Note: this only distinguishes 0V from 3.3V. It cannot see 5V or")
    print("higher -- if you haven't already checked with a multimeter, do")
    print("that before trusting this reading.")
    return reading


def detect_type_interactively():
    print("\n=== STEP 2: Common Cathode vs Common Anode ===")
    print("Now wire up all three color legs (through resistors) to:")
    print(f"  Red   -> physical pin 11 (BCM GPIO{RED_PIN})")
    print(f"  Green -> physical pin 13 (BCM GPIO{GREEN_PIN})")
    print(f"  Blue  -> physical pin 15 (BCM GPIO{BLUE_PIN})")
    print("Keep the common leg wired to GND for Test A, then move it to a")
    print("3V3 pin for Test B if Test A doesn't light up.")
    input("Press Enter when the common leg is on a GND pin (Test A)...")

    print("\nTest A: driving RED HIGH, common assumed at GND (common cathode)")
    led = RGBLED(red=RED_PIN, green=GREEN_PIN, blue=BLUE_PIN,
                 active_high=True, pwm=True)
    led.red = 1
    time.sleep(1.5)
    a_lit = ask_yes("Did the LED light up red just now?")
    led.red = 0
    led.close()

    if a_lit:
        print("=> Detected COMMON CATHODE (active_high=True)")
        return True

    input("\nNow move the common leg to a 3V3 pin (e.g. physical pin 17) "
          "for Test B, then press Enter...")

    print("Test B: driving RED LOW, common assumed at 3V3 (common anode)")
    led = RGBLED(red=RED_PIN, green=GREEN_PIN, blue=BLUE_PIN,
                 active_high=False, pwm=True)
    led.red = 1  # gpiozero inverts this internally when active_high=False
    time.sleep(1.5)
    b_lit = ask_yes("Did the LED light up red just now?")
    led.red = 0
    led.close()

    if b_lit:
        print("=> Detected COMMON ANODE (active_high=False)")
        return False

    print("\nLED didn't light in either test. Check resistors, connections,")
    print("and that the LED itself isn't blown, then re-run this script.")
    sys.exit(1)


def color_cycle(active_high):
    led = RGBLED(red=RED_PIN, green=GREEN_PIN, blue=BLUE_PIN,
                 active_high=active_high, pwm=True)
    colors = [
        ("RED", (1, 0, 0)),
        ("GREEN", (0, 1, 0)),
        ("BLUE", (0, 0, 1)),
        ("WHITE", (1, 1, 1)),
    ]

    print("\n=== STEP 3: Color cycle ===")
    for name, rgb in colors:
        led.color = rgb
        print(f"\nShowing {name} now.")
        while not ask_yes("Looks right? Enter y to continue"):
            pass

    led.off()
    led.close()
    print("\nAll colors tested. LED turned off. Done.")


if __name__ == "__main__":
    try:
        detect_voltage()
        active_high = detect_type_interactively()
        color_cycle(active_high)
    except KeyboardInterrupt:
        print("\nInterrupted, exiting.")
