#!/usr/bin/env python3
"""
Streams the IR camera (CAM/DISP1) to a GMT020-02-7P (ST7789, 240x320) SPI TFT.
Runs forever; intended to be launched by the ir-display.service systemd unit.
"""

import time
import logging
from PIL import Image
from luma.core.interface.serial import spi
from luma.lcd.device import st7789
from picamera2 import Picamera2

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("ir_display")

# ---- Display setup: SPI0, CE0, DC=GPIO24, RST=GPIO25 ----
DISPLAY_WIDTH = 240
DISPLAY_HEIGHT = 320
ROTATE = 0          # 0/1/2/3 -> try these if the image is sideways/upside down

# ---- Camera setup ----
# Set this to whatever index/id `rpicam-hello --list-cameras` reports for
# the sensor on CAM/DISP1. It is often 1, but confirm on your unit.
CAMERA_INDEX = 1


def make_device():
    serial = spi(port=0, device=0, gpio_DC=24, gpio_RST=25, bus_speed_hz=40000000)
    return st7789(
        serial,
        width=DISPLAY_WIDTH,
        height=DISPLAY_HEIGHT,
        rotate=ROTATE,
        active_low=False,
    )


def make_camera():
    picam2 = Picamera2(camera_num=CAMERA_INDEX)
    config = picam2.create_video_configuration(
        main={"size": (DISPLAY_WIDTH, DISPLAY_HEIGHT), "format": "RGB888"}
    )
    picam2.configure(config)
    return picam2


def run():
    device = make_device()
    picam2 = make_camera()
    picam2.start()
    log.info("IR display loop started")

    try:
        while True:
            frame = picam2.capture_array()
            img = Image.fromarray(frame).convert("RGB")
            if img.size != (device.width, device.height):
                img = img.resize((device.width, device.height))
            device.display(img)
    finally:
        picam2.stop()


if __name__ == "__main__":
    # Keep retrying forever so a transient camera/display glitch doesn't
    # require manual intervention - systemd Restart=always backs this up too.
    while True:
        try:
            run()
        except Exception as e:
            log.exception("Crashed, retrying in 2s: %s", e)
            time.sleep(2)
