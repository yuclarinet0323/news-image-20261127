#!/usr/bin/env python3
"""The World Today: 27 November 2026 in one image.

A deterministic newspaper front page drawn with the Python standard
library only. No network, no clock, no randomness: the same bytes come
out of every run. The picture is written to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png when the variable is not set).
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- colours
PAPER = (246, 242, 233)
INK = (22, 22, 26)
GREY = (96, 94, 90)
RULE = (38, 38, 42)
RED = (178, 32, 28)
DARKRED = (122, 20, 18)
ORANGE = (238, 122, 28)
YELLOW = (250, 196, 52)
SMOKE = (70, 68, 72)
SKY = (196, 216, 228)
STEEL = (128, 138, 148)
BLUE = (28, 74, 138)
TEAL = (18, 110, 104)
GOLD = (176, 132, 30)
WHITE = (255, 255, 255)
BLACK = (10, 10, 12)

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(xx, yy, c)


def frame(x, y, w, h, c, t=3):
    rect(x, y, w, t, c)
    rect(x, y + h - t, w, t, c)
    rect(x, y, t, h, c)
    rect(x + w - t, y, t, h, c)


def hline(x, y, w, c, t=2):
    rect(x, y, w, t, c)


def vline(x, y, h, c, t=2):
    rect(x, y, t, h, c)


def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                px(xx, yy, c)


def thick_line(x0, y0, x1, y1, c, t=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = t // 2
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        for yy in range(y - r, y + r + 1):
            for xx in range(x - r, x + r + 1):
                px(xx, yy, c)


def tri(cx, top, half, height, c):
    for row in range(height):
        spread = half * row // max(height, 1)
        for xx in range(cx - spread, cx + spread + 1):
            px(xx, top + row, c)


# ------------------------------------------------------------------- font
# A compact 5x7 bitmap font, drawn fresh for this entry.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10001", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c, bold=False):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    rect(cx + col * scale, y + row * scale, scale, scale, c)
                    if bold:
                        rect(cx + col * scale + 1, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def centered(y, s, scale, c, bold=False):
    x = (W - text_width(s, scale)) // 2
    draw_text(x, y, s, scale, c, bold)


def wrapped(x, y, s, scale, c, max_chars, leading):
    words = s.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for i, line in enumerate(lines):
        draw_text(x, y + i * leading, line, scale, c)
    return y + len(lines) * leading


# ------------------------------------------------------------- lead scene
def draw_refinery(x, y, w, h):
    """Burning refinery: sky, smoke, towers, tanks, flames, a drone."""
    rect(x, y, w, h, SKY)
    # distant smoke bank
    for cx, cy, r in ((x + 90, y + 40, 26), (x + 148, y + 28, 32),
                      (x + 214, y + 38, 27), (x + 424, y + 34, 23)):
        disc(cx, cy, r, SMOKE)
        disc(cx + 12, cy + 8, r - 10, (88, 86, 90))
    # ground
    rect(x, y + h - 46, w, 46, (84, 78, 66))
    # storage tanks
    for tx in (x + 26, x + 118):
        rect(tx, y + h - 96, 76, 50, STEEL)
        rect(tx, y + h - 102, 76, 8, (96, 104, 114))
        hline(tx, y + h - 78, 76, (96, 104, 114), 3)
    # distillation towers
    for tx, th in ((x + 250, 112), (x + 322, 138), (x + 402, 100)):
        rect(tx, y + h - 46 - th, 34, th, (104, 112, 122))
        for k in range(1, 5):
            hline(tx - 3, y + h - 46 - th + k * th // 5, 40, (80, 88, 98), 3)
        rect(tx + 4, y + h - 58 - th, 26, 12, (80, 88, 98))
    # pipework
    hline(x + 90, y + h - 62, 330, (70, 76, 84), 6)
    vline(x + 210, y + h - 96, 34, (70, 76, 84), 6)
    # flames on the tallest tower and one tank
    for cx, base, tall in ((x + 339, y + h - 46 - 138, 54),
                           (x + 64, y + h - 102, 36)):
        tri(cx, base - tall, 20, tall, ORANGE)
        tri(cx, base - tall + 16, 12, tall - 16, YELLOW)
        tri(cx, base - tall + 30, 6, tall - 30, RED)
    # rising smoke columns
    for cx, top in ((x + 339, y + 16), (x + 64, y + 58)):
        for k in range(4):
            disc(cx + k * 9, top + k * 18, 17 - k * 2, SMOKE)
    # incoming drone, upper right
    dx, dy = x + w - 118, y + 30
    rect(dx, dy, 52, 10, INK)
    thick_line(dx + 4, dy + 5, dx - 22, dy - 10, INK, 4)
    thick_line(dx + 48, dy + 5, dx + 74, dy - 10, INK, 4)
    disc(dx + 26, dy + 16, 6, RED)
    thick_line(dx + 26, dy + 22, dx + 10, dy + 44, RED, 3)


# ----------------------------------------------------------------- panels
def panel(x, y, w, h, tag, tag_colour, headline, body, max_chars=32):
    frame(x, y, w, h, RULE, 3)
    rect(x, y, w, 26, tag_colour)
    draw_text(x + 10, y + 6, tag, 2, WHITE, bold=True)
    yy = wrapped(x + 12, y + 36, headline, 3, INK, 24, 25)
    hline(x + 12, yy + 1, w - 24, RULE, 2)
    wrapped(x + 12, yy + 10, body, 2, (52, 52, 56), max_chars, 17)


def chip(x, y, w, big, small, colour):
    rect(x, y, w, 60, colour)
    draw_text(x + 10, y + 7, big, 3, WHITE, bold=True)
    draw_text(x + 10, y + 38, small, 2, WHITE)


# -------------------------------------------------------------------- page
def build():
    rect(0, 0, W, H, PAPER)
    # masthead
    hline(28, 24, W - 56, RULE, 5)
    centered(38, "THE WORLD TODAY", 11, INK, bold=True)
    hline(28, 128, W - 56, RULE, 3)
    draw_text(30, 140, "ONE IMAGE, THE WHOLE DAY", 2, GREY)
    date = "FRIDAY 27 NOVEMBER 2026"
    draw_text(W - 30 - text_width(date, 2), 140, date, 2, RED, bold=True)
    hline(28, 162, W - 56, RULE, 5)

    # lead story
    ly = 178
    draw_text(30, ly, "GULF WAR WIDENS", 4, RED, bold=True)
    draw_text(30, ly + 38, "HOUTHI PROJECTILE SETS", 6, INK, bold=True)
    draw_text(30, ly + 88, "JAZAN REFINERY ABLAZE", 6, INK, bold=True)
    wrapped(30, ly + 140,
            "A HOSTILE PROJECTILE STRUCK ARAMCO'S JAZAN PLANT, KILLING "
            "A NEPALI WORKER, INJURING SEVERAL OTHERS AND HALTING SOME "
            "WORK AT THE 400,000 BARREL-A-DAY PLANT. RIYADH HIT BACK.",
            2, (52, 52, 56), 58, 18)
    draw_refinery(30, ly + 202, 620, 198)
    frame(30, ly + 202, 620, 198, RULE, 3)
    # chips beside the picture
    chip(668, ly + 202, 326, "50 TARGETS HIT", "COALITION STRIKES IN YEMEN", DARKRED)
    chip(668, ly + 272, 326, "SANAA + HODEIDAH", "AND SAADA ALSO HIT", RED)
    chip(668, ly + 342, 326, "19 CIVILIANS DEAD", "HOUTHI MINISTRY COUNT", INK)

    # panels row one
    py = ly + 416
    panel(30, py, 482, 168, "KUWAIT ATTACK", DARKRED,
          "DRONES KILL TWO ITALIAN TECHNICIANS",
          "RHEINMETALL TECHNICIANS DIED AS DRONES HIT AN AIR-DEFENCE "
          "STATION. IRAN DENIES ANY ROLE AND OFFERS A JOINT PROBE.")
    panel(512, py, 482, 168, "WASHINGTON", BLUE,
          "TRUMP: VICTORY AT HAND OVER IRAN",
          "TRUMP TOLD US TROOPS VICTORY COMES WHEN HE WANTS IT, GAVE "
          "TEHRAN A CHANCE OF A DEAL, AND DOWNPLAYED FOREIGN HELP.")

    # panels row two
    py2 = py + 182
    panel(30, py2, 482, 168, "DHAKA UNREST", TEAL,
          "GARMENT WORKERS REJECT WAGE RISE",
          "A 36 PERCENT RISE TO 17,000 TAKA WAS REJECTED AS TOO "
          "LITTLE. HIGHWAYS BLOCKED, ABOUT 400 FACTORIES CLOSED.")
    panel(512, py2, 482, 168, "TRADE AND EUROPE", GOLD,
          "PARTNERS REJECT US TARIFF CASE",
          "CHINA, JAPAN AND THE EU DISPUTED NEW US TARIFFS ON 14 "
          "PARTNERS. LEADERS CHOSE SPAIN'S DE COS TO LEAD THE ECB "
          "FROM FEBRUARY.")

    # ticker
    ty = py2 + 182
    rect(0, ty, W, H - ty, BLACK)
    draw_text(30, ty + 10, "ALSO TODAY", 2, YELLOW, bold=True)
    wrapped(30, ty + 32,
            "UK NET MIGRATION FALLS TO 77,000, LOWEST SINCE 1997 - "
            "GUINEA-BISSAU JUNTA DELAYS CIVILIAN RULE TO 2028 - "
            "UN SEES ZERO GROWTH IN MARITIME TRADE",
            2, WHITE, 86, 17)


def png_bytes():
    raw = bytearray()
    row = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * row:(y + 1) * row]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(png_bytes())


if __name__ == "__main__":
    main()
