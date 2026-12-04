"""The World Today — Friday 4 December 2026.

Draws a newspaper front page summing up the day's world news, using
only the Python standard library. Deterministic: the same bytes on
every run. Writes entry.png into MAKEFUN_OUTPUT_DIR, /output, or out/.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
GOLD = (201, 162, 39)
RED = (178, 34, 34)
TEAL = (14, 110, 110)
GREEN = (46, 125, 50)
BROWN = (121, 85, 72)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)
LIGHT = (238, 232, 216)

# A small 5x7 bitmap font, drawn from scratch for this page.
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is empty.
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": (" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    "(": ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ")": ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    "/": ("    #", "   # ", "   # ", "  #  ", " #   ", " #   ", "#    "),
    "%": ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "&": (" ##  ", "#  # ", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    "$": ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
}


def char_width(scale):
    return 6 * scale


def text_width(text, scale):
    return len(text) * char_width(scale) - scale


def wrap_text(text, scale, max_width):
    """Split text into lines that fit max_width pixels."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if text_width(trial, scale) <= max_width or not line:
                line = trial
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def frame(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, t=3):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d <= r * r:
                    self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "#":
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set(cx + col * scale + dx,
                                         y + row * scale + dy, color)
            cx += char_width(scale)
        return cx

    def centred(self, y, s, scale, color, cx=W // 2):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def lines(self, x, y, text, scale, color, max_width, gap=4):
        yy = y
        for line in wrap_text(text, scale, max_width):
            self.text(x, yy, line, scale, color)
            yy += 7 * scale + gap
        return yy


def png_bytes(canvas):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


# ---- small spot illustrations (simple geometric drawings) ----

def draw_chip(c, x, y, s):
    # A microchip: dark square, gold pins, green core.
    c.rect(x, y, s, s, INK)
    c.rect(x + 8, y + 8, s - 16, s - 16, (30, 90, 60))
    c.rect(x + 22, y + 22, s - 44, s - 44, GOLD)
    c.rect(x + 34, y + 34, s - 68, s - 68, INK)
    for i in range(5):
        px = x + 14 + i * (s - 28) // 4
        c.rect(px - 3, y - 10, 6, 10, GOLD)
        c.rect(px - 3, y + s, 6, 10, GOLD)
        c.rect(x - 10, px - 3, 10, 6, GOLD)
        c.rect(x + s, px - 3, 10, 6, GOLD)


def draw_train(c, x, y, s):
    c.rect(x, y, s, s * 3 // 4, RED)
    c.rect(x + 8, y + 8, s - 16, s // 4, (200, 230, 255))
    c.rect(x, y + s * 3 // 4, s, 8, INK)
    c.disc(x + s // 4, y + s * 3 // 4 + 12, 7, INK)
    c.disc(x + 3 * s // 4, y + s * 3 // 4 + 12, 7, INK)


def draw_parliament(c, x, y, s):
    c.rect(x, y, s, 10, BROWN)
    for i in range(4):
        px = x + 6 + i * (s - 12) // 3
        c.rect(px, y + 12, 8, s - 24, BROWN)
    c.rect(x, y + s - 12, s, 10, BROWN)
    c.rect(x + s // 2 - 4, y - 14, 8, 14, GOLD)


def draw_sun_waves(c, x, y, s):
    c.disc(x + s // 2, y + s // 3, s // 4, GOLD)
    for i in range(3):
        yy = y + 2 * s // 3 + i * 10
        c.rect(x + 4, yy, s - 8, 5, TEAL)


def draw_mountain(c, x, y, s):
    # One snow-capped peak above flood water.
    for r in range(s // 2):
        half = 4 + r // 2
        c.rect(x + s // 2 - half, y + r, half * 2 + 1, 1, (90, 140, 160))
    c.rect(x + s // 2 - 6, y + 2, 13, 8, WHITE)
    for i in range(2):
        yy = y + s // 2 + 6 + i * 12
        c.rect(x + 4, yy, s - 8, 5, TEAL)


def draw_chess(c, x, y, s):
    cell = s // 4
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                c.rect(x + col * cell, y + r * cell, cell, cell, INK)
            else:
                c.rect(x + col * cell, y + r * cell, cell, cell, WHITE)
    c.frame(x, y, s, s, INK, 3)


def draw_panel(c, x, y, w, h, accent, kicker, headline, body, icon):
    c.rect(x, y, w, h, WHITE)
    c.frame(x, y, w, h, INK, 2)
    c.rect(x, y, w, 26, accent)
    c.text(x + 10, y + 6, kicker, 2, WHITE)
    icon_x = x + w - 74
    icon(c, icon_x, y + 36, 56)
    c.lines(x + 12, y + 36, headline, 2, INK, w - 96, gap=2)
    c.lines(x + 12, y + 90, body, 2, INK, w - 24, gap=2)


def build():
    c = Canvas()
    # Masthead.
    c.rect(24, 24, 976, 124, NAVY)
    c.rect(24, 24, 976, 6, GOLD)
    c.rect(24, 142, 976, 6, GOLD)
    c.text(24 + (976 - text_width("THE WORLD TODAY", 7)) // 2, 36,
           "THE WORLD TODAY", 7, WHITE)
    c.centred(94, "FRIDAY 4 DECEMBER 2026", 3, GOLD)
    c.centred(120, "SIX STORIES FROM AROUND THE WORLD", 2, (200, 210, 230))

    # Lead story: the Nvidia Senate grilling.
    lx, ly, lw, lh = 24, 154, 976, 252
    c.rect(lx, ly, lw, lh, WHITE)
    c.frame(lx, ly, lw, lh, INK, 3)
    c.rect(lx, ly, lw, 30, RED)
    c.text(lx + 12, ly + 7, "WASHINGTON - THE LEAD STORY", 2, WHITE)
    c.lines(lx + 16, ly + 44,
            "SENATORS GRILL NVIDIA CHIEF OVER CHIPS REACHING CHINA",
            4, INK, 640, gap=6)
    c.lines(lx + 16, ly + 150,
            "JENSEN HUANG FACES 3 HOURS OF BIPARTISAN ATTACKS IN THE "
            "SENATE OVER SMUGGLED AI CHIPS AND HIS AFFAIR WITH A WOMAN "
            "SUSPECTED OF SPYING FOR CHINA. SENATORS CALL HIM A LIAR, "
            "VOW TO KEEP DIGGING, AND AUTHORISE A SUBPOENA FOR COMMERCE "
            "SECRETARY LUTNICK.",
            2, INK, 640, gap=4)
    draw_chip(c, lx + 700, ly + 70, 150)

    # Ticker strip.
    ty = 418
    c.rect(24, ty, 976, 30, GOLD)
    c.text(36, ty + 7,
           "ALSO: GAZA FORCE TO DEPLOY UP TO 500 TROOPS IN 60 DAYS, "
           "STARTING IN RAFAH", 2, INK)

    # Story grid: two columns, three rows.
    gx, gy = 24, 460
    cw, ch, gap = 484, 158, 8
    stories = [
        (RED, "BEIJING - PYONGYANG",
         "KIM HEADS HOME AFTER FIRST STATE VISIT TO CHINA",
         "KIM JONG UN CROSSES BACK INTO NORTH KOREA AT DAWN ON FRIDAY, "
         "SAYING THE TRIP TOOK TIES WITH XI JINPING TO A NEW STAGE.",
         draw_train),
        (NAVY, "NEW DELHI",
         "INDIA PASSES WOMEN'S QUOTA AND SEAT EXPANSION",
         "RAJYA SABHA VOTES 177-65 FOR 33% OF SEATS FOR WOMEN AND A LOK "
         "SABHA CAP RISE FROM 550 TO 850. STATES MUST STILL RATIFY IT.",
         draw_parliament),
        (TEAL, "GENEVA - CLIMATE",
         "STRONGEST EL NINO ON RECORD TO PEAK IN DEC-JAN",
         "THE UN WARNS PACIFIC SEAS ARE FORECAST 3.7C ABOVE NORMAL AND "
         "THE EVENT WILL RUN INTO 2027, MAKING NEXT YEAR EVEN WARMER.",
         draw_sun_waves),
        (BROWN, "KATHMANDU",
         "NEPAL DECLARES 3,915 MISSING DEAD AFTER AUGUST FLOODS",
         "THE TOLL FROM THE 26 AUGUST GLACIAL FLOOD RISES TO 5,366, "
         "LETTING FAMILIES CLAIM DEATH CERTIFICATES AT LAST.",
         draw_mountain),
        (GREEN, "GENEVA - SPORT",
         "SINDAROV STILL LEADS GUKESH 5-3 AFTER GAME 8 DRAW",
         "THE PAIR DRAW IN 41 MOVES IN GENEVA. SIX GAMES REMAIN AND "
         "GUKESH IS STILL SEEKING HIS FIRST WIN.",
         draw_chess),
    ]
    for i, (accent, kicker, headline, body, icon) in enumerate(stories):
        px = gx + (i % 2) * (cw + gap)
        py = gy + (i // 2) * (ch + gap)
        draw_panel(c, px, py, cw, ch, accent, kicker, headline, body, icon)

    # Sixth cell: the day in numbers.
    nx, ny = gx + cw + gap, gy + 2 * (ch + gap)
    c.rect(nx, ny, cw, ch, NAVY)
    c.frame(nx, ny, cw, ch, INK, 2)
    c.text(nx + 12, ny + 10, "THE DAY IN NUMBERS", 2, GOLD)
    numbers = [
        ("3 HOURS", "HUANG GRILLING IN THE SENATE"),
        ("177-65", "INDIA VOTE FOR WOMEN'S QUOTA"),
        ("5,366", "NEPAL FLOOD TOLL"),
        ("5-3", "SINDAROV LEADS GUKESH"),
        ("+3.7C", "PACIFIC SEAS ABOVE NORMAL"),
    ]
    yy = ny + 38
    for big, small in numbers:
        c.text(nx + 12, yy, big, 2, WHITE)
        c.text(nx + 130, yy + 1, small, 2, (200, 210, 230))
        yy += 22

    # Footer.
    c.centred(962, "AS REPORTED ON FRIDAY 4 DECEMBER 2026", 2, INK)
    c.centred(986, "THE WORLD TODAY", 2, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isdir(out_dir):
        out_dir = "out"
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
