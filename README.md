
Claude finished the response
for a raspberry 5 which has a ir cam connected to it on cam/disp 1 tell me how to connect a tft screen of 7 pin 2.0tftspi gmt020-02-7p ver:1.3 to constantly show ir cam output the moment pi is turned on and only sleeps when pi sleeps and runs automatically


Orchestrated complete Pi5 IR camera-to-display pipeline with wiring, software libraries, and systemd autostart
Orchestrated complete Pi5 IR camera-to-display pipeline with wiring, software libraries, and systemd autostart
Nice — that back-of-panel marking confirms exactly what you have: a GMT020‑02, 240×320, ST7789V(W)-driver SPI panel, 7‑pin version (VCC, GND, SCL, SDA, RST, DC, CS — no separate backlight pin, so the backlight is wired straight to VCC and is on whenever the panel has power).

Good news: this connects over the GPIO SPI0 bus, completely separate from the CAM/DISP1 MIPI connector your IR camera uses — no conflict at all.

1. Wiring (Pi 5, 40-pin header, SPI0)
Display pin	Connect to	Physical pin
VCC	3.3V	Pin 1
GND	GND	Pin 6
SCL	GPIO11 (SPI0 SCLK)	Pin 23
SDA	GPIO10 (SPI0 MOSI)	Pin 19
RST	GPIO25	Pin 22
DC	GPIO24	Pin 18
CS	GPIO8 (SPI0 CE0)	Pin 24
Keep the wires short (under ~15cm) — this panel is 3.3V logic only, do not power it from 5V.

2. Enable SPI and check the camera index
bash
sudo raspi-config
# Interface Options → SPI → Enable → reboot
or add dtparam=spi=on to /boot/firmware/config.txt.

After reboot, confirm it's there:

bash
ls /dev/spidev0.0
Also check which camera index CAM/DISP1 actually is (it isn't always index 1):

bash
rpicam-hello --list-cameras
Note the index/id for your IR sensor — you'll need it in the script below.

3. Install the software stack
bash
sudo apt update
sudo apt install -y python3-pip python3-picamera2 python3-pil python3-numpy
pip3 install --break-system-packages luma.lcd luma.core spidev rpi-lgpio
rpi-lgpio is important — plain RPi.GPIO doesn't work reliably on the Pi 5's new GPIO chip, and rpi-lgpio is a drop-in fix that luma.lcd will use automatically.

Now let me create the display script and the autostart service for you.


Created 2 files
Created 2 files
4. Install and enable autostart
bash
# copy the script wherever you like — /home/pi/ is assumed by the service file
cp ir_display.py /home/pi/ir_display.py

sudo cp ir-display.service /etc/systemd/system/ir-display.service
sudo systemctl daemon-reload
sudo systemctl enable ir-display.service
sudo systemctl start ir-display.service
Check it's running / view logs:

bash
systemctl status ir-display.service
journalctl -u ir-display.service -f
multi-user.target means it starts as soon as the OS boots to a usable state — no desktop login needed, no user needing to open anything.

5. Notes on "sleep" behavior
This 7-pin panel has no separate backlight pin — VCC powers both the logic and backlight, so the screen is lit any time the Pi has power. There's nothing extra to control there.
The Pi 5 doesn't have a robust "sleep" state the way a laptop does (true suspend-to-RAM is still limited/experimental on it). Whatever mechanism you use to put the Pi to sleep (halting the CPU, systemctl suspend, etc.) will freeze the whole OS — including this Python process — and it resumes automatically exactly where it left off when the Pi wakes, with no extra code needed on your end.
Restart=always in the service, plus the retry loop in the script itself, means camera hiccups or SPI errors won't leave you with a frozen/blank screen — it'll recover on its own.
A couple of things worth double-checking on your specific board:

CAMERA_INDEX in the script — confirm with rpicam-hello --list-cameras that 1 really is CAM/DISP1 on your setup.
Orientation — if the image comes out rotated or mirrored, change ROTATE (0–3) in the script; that's a trial-and-error step since panel mounting varies.

Presented 2 files
Presented 2 files
Both files are ready above — copy them onto the Pi and follow the install steps in section 4.


Ir display
PY 

Ir display
SERVICE 

Want to be notified when Claude responds?





Claude is AI and can make mistakes. Please double-check cited sources.
