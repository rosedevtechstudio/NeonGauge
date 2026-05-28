from machine import Pin, SPI, ADC
import time
import math
import gc9a01

# Pins
TFT_CS = 15
TFT_DC = 16
TFT_RST = 17
TFT_MOSI = 18
TFT_SCK = 8

POT_PIN = 9

# Display
WIDTH = 240
HEIGHT = 240

spi = SPI(
    1,
    baudrate=10000000,
    polarity=0,
    phase=0,
    sck=Pin(TFT_SCK),
    mosi=Pin(TFT_MOSI),
)

tft = gc9a01.GC9A01(
    spi,
    Pin(TFT_DC, Pin.OUT),
    Pin(TFT_CS, Pin.OUT),
    Pin(TFT_RST, Pin.OUT),
    None,
    0
)

# Potentiometer
pot = ADC(Pin(POT_PIN))
pot.atten(ADC.ATTN_11DB)
pot.width(ADC.WIDTH_12BIT)

# Gauge settings
GAUGE_FILE = "gauge.raw"

CENTER_X = 120
CENTER_Y = 120

NEEDLE_LENGTH = 88
NEEDLE_HALF_WIDTH = 7
CENTER_DOT_RADIUS = 7

MIN_ADC = 0
MAX_ADC = 4095

# wider sweep, lower on both sides
MIN_ANGLE = 125
MAX_ANGLE = 415

NEON_BLUE = 0x07FF
NEON_BLUE_DARK = 0x041F

# Helper
def map_value(value, in_min, in_max, out_min, out_max):
    return out_min + ((value - in_min) * (out_max - out_min)) / (in_max - in_min)


def draw_gauge():
    with open(GAUGE_FILE, "rb") as f:
        y = 0

        while y < HEIGHT:
            row = f.read(WIDTH * 2)

            if not row:
                break

            tft.blit_buffer(row, 0, y, WIDTH, 1)
            y += 1


def draw_filled_circle(cx, cy, radius, color):
    for yy in range(-radius, radius + 1):
        for xx in range(-radius, radius + 1):
            if xx * xx + yy * yy <= radius * radius:
                x = cx + xx
                y = cy + yy

                if 0 <= x < WIDTH and 0 <= y < HEIGHT:
                    tft.pixel(x, y, color)


def draw_filled_triangle(x0, y0, x1, y1, x2, y2, color):
    min_x = max(min(x0, x1, x2), 0)
    max_x = min(max(x0, x1, x2), WIDTH - 1)
    min_y = max(min(y0, y1, y2), 0)
    max_y = min(max(y0, y1, y2), HEIGHT - 1)

    def edge(ax, ay, bx, by, px, py):
        return (px - ax) * (by - ay) - (py - ay) * (bx - ax)

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            e0 = edge(x0, y0, x1, y1, x, y)
            e1 = edge(x1, y1, x2, y2, x, y)
            e2 = edge(x2, y2, x0, y0, x, y)

            if (e0 >= 0 and e1 >= 0 and e2 >= 0) or (e0 <= 0 and e1 <= 0 and e2 <= 0):
                tft.pixel(x, y, color)


def draw_needle(angle):
    r = math.radians(angle)

    tip_x = int(CENTER_X + math.cos(r) * NEEDLE_LENGTH)
    tip_y = int(CENTER_Y + math.sin(r) * NEEDLE_LENGTH)

    left_r = r + math.pi / 2
    right_r = r - math.pi / 2

    left_x = int(CENTER_X + math.cos(left_r) * NEEDLE_HALF_WIDTH)
    left_y = int(CENTER_Y + math.sin(left_r) * NEEDLE_HALF_WIDTH)

    right_x = int(CENTER_X + math.cos(right_r) * NEEDLE_HALF_WIDTH)
    right_y = int(CENTER_Y + math.sin(right_r) * NEEDLE_HALF_WIDTH)

    # glow layer
    draw_filled_triangle(
        tip_x,
        tip_y,
        left_x - 3,
        left_y,
        right_x + 3,
        right_y,
        NEON_BLUE_DARK
    )

    # main triangular needle
    draw_filled_triangle(
        tip_x,
        tip_y,
        left_x,
        left_y,
        right_x,
        right_y,
        NEON_BLUE
    )

    # center dot
    draw_filled_circle(CENTER_X, CENTER_Y, CENTER_DOT_RADIUS + 3, NEON_BLUE_DARK)
    draw_filled_circle(CENTER_X, CENTER_Y, CENTER_DOT_RADIUS, NEON_BLUE)


# Main
print("starting gauge")

last_angle = None

while True:
    value = pot.read()
    angle = map_value(value, MIN_ADC, MAX_ADC, MIN_ANGLE, MAX_ANGLE)

    if last_angle is None or abs(angle - last_angle) >= 2:
        print("pot:", value, "angle:", angle)

        draw_gauge()
        draw_needle(angle)

        last_angle = angle

    time.sleep(0.03)