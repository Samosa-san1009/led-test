import time
from gpiozero import OutputDevice, RGBLED

# GPIO Pin allocations (BCM numbering)
RED_PIN = 26
GREEN_PIN = 16
BLUE_PIN = 20


def detect_led_type():
    """
    Manually tests whether the RGB LED is Common Cathode or Common Anode.

    Logic:
    - Common Cathode needs HIGH (3.3V) on Red/Green/Blue pins to light up.
    - Common Anode needs LOW (0V) on Red/Green/Blue pins to light up.

    You look at the LED yourself and answer y/n for each state.
    """
    print("\n--- Step 1: Detecting LED Type (manual) ---")
    print("Wiring check: Ensure Red/Green/Blue are on GPIO 26, 16, 20 with resistors.")

    red = OutputDevice(RED_PIN)

    # First test: Set GPIO to LOW (0V)
    red.off()
    print("\nSetting Red GPIO to LOW (0V)...")
    ans_low = input("Is the RED LED lit up right now? (y/n): ").strip().lower()

    # Second test: Set GPIO to HIGH (3.3V)
    red.on()
    print("\nSetting Red GPIO to HIGH (3.3V)...")
    ans_high = input("Is the RED LED lit up right now? (y/n): ").strip().lower()

    red.close()

    if ans_high == 'y' and ans_low == 'n':
        print("\n[RESULT] Your LED is COMMON CATHODE.")
        print("-> Longest leg (common pin) should be connected to GND.")
        return False  # is_common_anode = False
    elif ans_low == 'y' and ans_high == 'n':
        print("\n[RESULT] Your LED is COMMON ANODE.")
        print("-> Longest leg (common pin) should be connected to 3.3V.")
        return True   # is_common_anode = True
    else:
        print("\n[ERROR] Could not determine LED type from those answers.")
        print("Check your common pin connection (GND for Cathode, 3.3V for Anode) and wiring.")
        return None


def test_colors(is_common_anode):
    """
    Cycle through standard colors and primary color mixes using PWM.
    Waits for manual 'yes' confirmation after each color before moving on.
    """
    print("\n--- Step 2: Testing Colors (PWM, manual step-through) ---")

    # RGBLED uses PWM (via PWMOutputDevice) by default when pwm=True,
    # which lets .color accept fractional values (0.0-1.0) for brightness mixing.
    # active_high=False tells gpiozero to invert logic for Common Anode LEDs.
    led = RGBLED(
        red=RED_PIN,
        green=GREEN_PIN,
        blue=BLUE_PIN,
        active_high=not is_common_anode,
        pwm=True
    )

    colors = [
        ("Red", (1, 0, 0)),
        ("Green", (0, 1, 0)),
        ("Blue", (0, 0, 1)),
        ("Yellow", (1, 1, 0)),
        ("Cyan", (0, 1, 1)),
        ("Magenta", (1, 0, 1)),
        ("White", (1, 1, 1)),
    ]

    for name, rgb in colors:
        led.color = rgb
        print(f"\nDisplaying: {name}  (RGB={rgb})")
        while True:
            ans = input(f"Did you see {name} correctly? Press ENTER/y to continue, 'r' to repeat: ").strip().lower()
            if ans in ('', 'y', 'yes'):
                break
            elif ans == 'r':
                led.color = rgb  # re-apply in case it changed
                continue
            else:
                break

    led.off()
    led.close()
    print("\nColor test completed! (Ended on White)")


if __name__ == "__main__":
    is_anode = detect_led_type()
    if is_anode is not None:
        input("\nPress ENTER to begin manual color testing...")
        test_colors(is_anode)
