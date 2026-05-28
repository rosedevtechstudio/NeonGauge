# NeonGauge
A cyberpunk-inspired analog gauge built with an ESP32 and GC9A01 round TFT display using MicroPython. NeonGauge reads live potentiometer input and renders a smooth glowing needle over a fully custom RGB565 gauge face in real time using manual graphics rendering and trigonometry.

# ESP32 GC9A01 Neon Gauge

A MicroPython project that turns an ESP32 and a GC9A01 round TFT display into a smooth analog-style digital gauge controlled by a potentiometer.

The gauge uses:

- A custom RGB565 background image
- A neon-style triangular needle
- Real-time potentiometer input
- Manual graphics rendering with math and geometry

---

# Features

- Smooth animated needle
- Circular 240x240 TFT support
- Neon glow effect
- Adjustable gauge sweep angles
- Custom gauge face support
- Pure MicroPython

---

# Hardware Required

| Component | Description |
|---|---|
| ESP32 | ESP32 development board |
| GC9A01 Display | 240x240 round TFT display |
| B10K Potentiometer | Analog input control |
| Breadboard | Optional |
| Jumper Wires | Required |

---

# Wiring

## TFT Display

| TFT Pin | ESP32 Pin |
|---|---|
| CS | GPIO 15 |
| DC | GPIO 16 |
| RST | GPIO 17 |
| MOSI | GPIO 18 |
| SCK | GPIO 8 |
| VCC | 3.3V |
| GND | GND |

## Potentiometer

| Pot Pin | ESP32 |
|---|---|
| Left | GND |
| Middle | GPIO 9 |
| Right | 3.3V |

---

# Required Files

Upload these files to the ESP32:

```text
main.py
gc9a01.py
gauge.raw
```

---

# Installing MicroPython

Flash MicroPython to the ESP32 first.

Download firmware:

- https://micropython.org/download/esp32/

Flash example:

```bash
esptool.py --chip esp32 erase_flash

esptool.py --chip esp32 \
--baud 460800 \
write_flash -z 0x1000 firmware.bin
```

---

# Installing Dependencies

## Arch Linux

```bash
sudo pacman -S python-pip imagemagick ffmpeg
```

## Debian / Ubuntu

```bash
sudo apt install python3-pip imagemagick ffmpeg
```

Install mpremote:

```bash
pip install mpremote
```

---

# Converting Gauge Images to RAW

The gauge background image must be:

- 240x240
- RGB565
- RAW binary format

## One-Line Conversion Command

```bash
convert gauge.png -resize 240x240\! rgb:- | \
ffmpeg -f rawvideo -pix_fmt rgb24 -s 240x240 -i - \
-pix_fmt rgb565le -f rawvideo gauge.raw
```

---

# Uploading Files to ESP32

Using `mpremote`:

```bash
mpremote connect auto fs cp main.py :
mpremote connect auto fs cp gc9a01.py :
mpremote connect auto fs cp gauge.raw :
```

Then reboot:

```bash
mpremote reset
```

---

# Running the Project

Once rebooted, the ESP32 will:

1. Initialize the display
2. Load the gauge background
3. Read the potentiometer
4. Convert the potentiometer value into an angle
5. Draw the needle
6. Continuously update the display

---

# Main Concepts

## SPI Display Communication

The TFT display uses SPI for fast graphics communication.

```python
spi = SPI(
    1,
    baudrate=10000000,
    polarity=0,
    phase=0,
    sck=Pin(TFT_SCK),
    mosi=Pin(TFT_MOSI),
)
```

---

## Analog Potentiometer Input

The ESP32 reads analog values from the potentiometer.

```python
pot = ADC(Pin(POT_PIN))
pot.atten(ADC.ATTN_11DB)
pot.width(ADC.WIDTH_12BIT)
```

ADC range:

```text
0 -> 4095
```

---

## Mapping Values to Angles

The potentiometer value gets converted into a gauge angle.

```python
def map_value(value, in_min, in_max, out_min, out_max):
    return out_min + ((value - in_min) * (out_max - out_min)) / (in_max - in_min)
```

---

## Drawing the Gauge Background

The background image is loaded row-by-row from the raw file.

```python
tft.blit_buffer(row, 0, y, WIDTH, 1)
```

---

## Drawing the Needle

The needle is built using trigonometry and filled triangles.

The program calculates:

- Needle tip position
- Left base point
- Right base point

Then draws:

1. Glow layer
2. Main needle
3. Center circle

---

# Important Configuration

## Display Size

```python
WIDTH = 240
HEIGHT = 240
```

---

## Gauge Center

```python
CENTER_X = 120
CENTER_Y = 120
```

---

## Needle Size

```python
NEEDLE_LENGTH = 88
NEEDLE_HALF_WIDTH = 7
```

---

## ADC Range

```python
MIN_ADC = 0
MAX_ADC = 4095
```

---

## Gauge Sweep

```python
MIN_ANGLE = 125
MAX_ANGLE = 415
```

Adjust these values to change how wide the gauge rotates.

---

# Performance Notes

Currently the program redraws the entire background every frame.

This is simple and reliable, but not the fastest method.

Future optimizations could include:

- Sprite buffering
- Partial redraws
- DMA display transfers
- Double buffering

---

# Troubleshooting

## Display Shows Nothing

Check:

- SPI wiring
- Power connections
- Correct GPIO pins
- `gc9a01.py` uploaded correctly

---

## Needle Moves Backward

Swap:

```python
MIN_ANGLE
MAX_ANGLE
```

---

## Potentiometer Does Not Respond

Verify:

- Middle pin connected to GPIO 9
- Pot powered with 3.3V
- ADC pin supports analog input

---

## Corrupted Background Image

Make sure:

- Image is exactly 240x240
- Converted to RGB565
- Saved as `.raw`

---

# Project Summary

This project demonstrates:

- Analog sensor input
- SPI graphics communication
- Real-time rendering
- Trigonometry
- Custom graphics drawing
- Embedded UI design

Using only MicroPython and an ESP32.
