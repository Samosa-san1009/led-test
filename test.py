import time
from gpiozero import OutputDevice, RGBLED

# GPIO Pin allocations (BCM numbering)
RED_PIN = 26
GREEN_PIN = 16
BLUE_PIN = 20

def detect_led_type():
    """
    Tests whether the RGB LED is Common Cathode or Common Anode.
    
    Logic:
    - Common Cathode needs HIGH (3.3V) on Red/Green/Blue pins to light up.
    - Common Anode needs LOW (0V) on Red/Green/Blue pins to light up.
    """
    print("\n--- Step 1: Detecting LED Type ---")
    print("Wiring check: Ensure Red/Green/Blue are on GPIO 26, 16, 20 with resistors.")
    
    red = OutputDevice(RED_PIN)
    
    # First test: Set GPIO to LOW (0V)
    red.off()
    print("Setting Red GPIO to LOW (0V)...")
    ans_low = input("Is the RED LED lit up right now? (y/n): ").strip().lower()
    
    # Second test: Set GPIO to HIGH (3.3V)
    red.on()
    print("Setting Red GPIO to HIGH (3.3V)...")
    ans_high = input("Is the RED LED lit up right now? (y/n): ").strip().lower()
    
    red.close()
    
    if ans_high == 'y' and ans_low == 'n':
        print("\n[RESULT] Your LED is COMMON CATHODE.")
        print("-> Ensure the longest leg is connected to GND.")
        return False  # active_high = True in gpiozero (default for Cathode)
    elif ans_low == 'y' and ans_high == 'n':
        print("\n[RESULT] Your LED is COMMON ANODE.")
        print("-> Ensure the longest leg is connected to 3.3V.")
        return True   # active_high = False / active_low = True for Anode
    else:
        print("\n[ERROR] Could not determine LED type.")
        print("Check your common pin connection (GND for Cathode, 3.3V for Anode) and wiring.")
        return None

def test_colors(is_common_anode):
    """Cycle through standard colors and primary color mixes."""
    print("\n--- Step 2: Testing Colors ---")
    
    # Initialize RGBLED with active_high set based on cathode/anode result
    # active_high=False tells gpiozero it's a Common Anode LED
    led = RGBLED(
        red=RED_PIN,
        green=GREEN_PIN,
        blue=BLUE_PIN,
        active_high=not is_common_anode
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
        print(f"Displaying: {name}")
        led.color = rgb
        time.sleep(1.5)
        
    print("Dimming/Fading Test...")
    for i in range(100, -1, -5):
        val = i / 100.0
        led.color = (val, val, val)  # Dim white
        time.sleep(0.05)
        
    led.off()
    led.close()
    print("Color test completed!")

if __name__ == "__main__":
    is_anode = detect_led_type()
    if is_anode is not None:
        input("\nPress ENTER to begin color testing...")
        test_colors(is_anode)