"""Pixel art of the cat's other rooms: the tuna shop, the clan bank, the trivia quiz, the Catsino's tables, a Grind
Night and a tuna gift. Needs numpy and Pillow.

    python rooms.py <outdir> [name ...]      writes <name>.gif (NAMES lists them)

The cat, the sheet and the palette are the fishing window's (../fishing/scenes.py). Pictures are 192x80 blown up five
times, except the `quiz-<mood>` portraits (60x60, four times, for Discord's small corner picture) and the `gift-<size>`
scenes (128x72, three times). Every one has a `-winter` twin with hats and lights, shown 1 December to 6 January.
The vault has ten pictures, BANK_LEVELS from nothing to all gold. The bot names the files (tt-CAT-bot:
ttbot/room_art_rules.py and the feature that shows each).
A published file is never redrawn under the same name: Discord keeps the copy it fetched for a link. A redrawn one is
listed in REDRAWN and written as <name>-2.gif.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "fishing"))
from scenes import BAYER, FUR, H, W, ZOOM, Layer, bands, cat, rgb, sparkle, whiskers  # noqa: E402

FRAMES, MS = 8, 160
INK = "2a1a1c"
C = FUR["fish"]
LABELS = ("3f7ab8", "c8452f", "e0a52a", "3f8f5a", "7a4a9c")  # tuna can labels
WINTER = False  # set by `write` while it draws the December set: hats and lights
BANK_LEVELS = ("empty", "few", "small", "pile", "stacks", "coins", "treasure", "trophies", "palace", "golden")


def can(d, x, y, label, lid="e8f0f4"):
    """A tuna can 9 wide and 7 high; (x, y) is its top left corner."""
    d.rectangle((x, y + 1, x + 8, y + 6), fill=rgb("a9b6c0"))
    d.line([(x, y + 1), (x + 8, y + 1)], fill=rgb("7d8a96"))
    d.line([(x + 1, y), (x + 7, y)], fill=rgb(lid))
    d.rectangle((x, y + 3, x + 8, y + 4), fill=rgb(label))
    d.point((x + 2, y + 3), fill=rgb("ffffff"))
    d.line([(x, y + 6), (x + 8, y + 6)], fill=rgb("4a525c"))
    d.line([(x, y + 1), (x, y + 6)], fill=rgb("7d8a96"))


# 5x7 letters for the shop's counter
LETTERS = {
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "N": ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
}


def word(d, text, x, y, c, shadow):
    for i, letter in enumerate(text):
        for row, bits in enumerate(LETTERS[letter]):
            for col, bit in enumerate(bits):
                if bit == "1":
                    px, py = x + i * 7 + col, y + row
                    d.point((px + 1, py + 1), fill=rgb(shadow))
                    d.point((px, py), fill=rgb(c))


def santa(im, x, hy, k=1.0):
    """The December hat on a head whose middle is (x, hy)."""
    if not WINTER:
        return
    T = Layer()
    T.p([(x - 13 * k, hy - 10 * k), (x - 5 * k, hy - 21 * k), (x + 6 * k, hy - 23 * k), (x + 19 * k, hy - 16 * k),
         (x + 11 * k, hy - 16 * k), (x + 13 * k, hy - 10 * k)], "d8322e")
    T.r(x - 14 * k, hy - 12 * k, x + 14 * k, hy - 8 * k, "f8f8ff")
    T.e(x + 16 * k, hy - 19 * k, x + 23 * k, hy - 12 * k, "f8f8ff")
    T.onto(im, INK)


def lights(im, t):
    """A string of coloured bulbs along the top, December only."""
    if not WINTER:
        return
    d = ImageDraw.Draw(im)
    for x in range(0, W, 24):
        d.arc((x, -8, x + 24, 5), 0, 180, fill=rgb("1e4a2a"))
    for i, x in enumerate(range(6, W, 12)):
        y = 4 if i % 2 == 0 else 3
        on = (i + t // 2) % 3
        d.ellipse((x - 1, y, x + 2, y + 3), fill=rgb(("ff5a5a", "ffd23f", "6ae0ff", "7aff8a")[(i + on) % 4]))


def arm(L, *pts):
    """The leg from the body out to a paw, through `pts`. Draw it on the paw's layer, before the paw."""
    L.l(list(pts), C["mask"], 5)
    for x, y in pts[1:-1]:  # a round elbow
        L.e(x - 2, y - 2, x + 2, y + 2, C["mask"])


def paw(L, x, y):
    L.e(x - 5, y - 3, x + 5, y + 3, C["mask"])
    L.r(x - 3, y - 3, x + 3, y - 3, C["mask2"])
    L.px([(x - 2, y + 2), (x + 2, y + 2)], C["line"])


def shop(t, mood="open"):
    im = Image.new("RGB", (W, H))
    im = bands(im, ["8a5a36", "95623a", "a36c40", "9a6640"], 0, H, 0.6)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 16):  # planks
        d.line([(x, 0), (x, H)], fill=rgb("704526"))
    # the shelves, both sides, full of cans
    for x0, x1, shift in ((4, 62, 0), (130, 188, 2)):
        d.rectangle((x0, 13, x1, 56), fill=rgb("5a3820"))
        for row, y in enumerate((26, 41, 56)):
            for n in range(5):
                x = x0 + 3 + n * 11
                label = LABELS[(n + row * 2 + shift) % len(LABELS)]
                can(d, x, y - 7, label)
                if (n + row + shift) % 3 != 1:
                    can(d, x, y - 13, label)
            d.rectangle((x0 - 2, y, x1 + 2, y + 2), fill=rgb("c89560"))
            d.line([(x0 - 2, y + 2), (x1 + 2, y + 2)], fill=rgb("6a4228"))
            for n in (1, 3):  # price tags
                d.rectangle((x0 + 7 + n * 11, y + 1, x0 + 12 + n * 11, y + 4), fill=rgb("f4e6d0"))
                d.line([(x0 + 9 + n * 11, y + 3), (x0 + 10 + n * 11, y + 3)], fill=rgb("c8452f"))
    glint = ((17, 15), (47, 30), (145, 45), (178, 17))[t // 2 % 4]
    if t % 2 == 0:
        sparkle(d, glint[0], glint[1], "ffffff", 2)
    # the awning
    for i, x in enumerate(range(0, W, 12)):
        c = "d8432f" if i % 2 == 0 else "f4e6d0"
        d.rectangle((x, 0, x + 11, 8), fill=rgb(c))
        d.ellipse((x, 4, x + 11, 12), fill=rgb(c))
        d.arc((x, 4, x + 11, 12), 0, 180, fill=rgb("8a2a1e" if i % 2 == 0 else "c4b09a"))
    d.line([(0, 1), (W, 1)], fill=rgb("a82a22"))
    # the shopkeeper, in a paper cap
    K, hy = cat(96, 70, "fish", t, tail=0, face={"thanks": "happy", "broke": "sad"}.get(mood))
    K.onto(im, C["line"])
    whiskers(im, 96, hy, "fish")
    if WINTER:
        santa(im, 96, hy)
    else:
        P = Layer()
        P.p([(86, hy - 11), (90, hy - 19), (102, hy - 19), (106, hy - 11)], "ffffff")
        P.r(87, hy - 13, 105, hy - 12, "3f7ab8")
        P.onto(im, INK)
    # a bow tie
    B = Layer()
    B.p([(89, hy + 12), (96, hy + 15), (89, hy + 18)], "3f7ab8")
    B.p([(103, hy + 12), (96, hy + 15), (103, hy + 18)], "3f7ab8")
    B.r(95, hy + 14, 97, hy + 16, "2a5a8a")
    B.onto(im, INK)
    # the counter
    T = Layer()
    T.r(0, 57, W, H, "7a4a2c")
    T.r(0, 57, W, 61, "d8a870")
    T.r(0, 62, W, 63, "5a3418")
    for x in (6, 52, 140):
        T.r(x, 67, x + 36, 76, "8a5a36")
    T.r(62, 65, 130, 78, "3a2416")
    T.onto(im, INK)
    d = ImageDraw.Draw(im)
    d.line([(0, 57), (W, 57)], fill=rgb("f0cc90"))
    d.rectangle((63, 66, 129, 77), outline=rgb("e0a52a"))
    word(d, "TUNA", 83, 68, "ffd23f", "7a4a1c")
    for x in (69, 116):  # two cans beside the word
        can(d, x, 68, "3f7ab8")
    # what stands on the counter: a can pyramid, a bell and the till
    for x, y in ((12, 50), (21, 50), (30, 50), (16, 43), (25, 43)):
        can(d, x, y, LABELS[x % 3])
    tap = t in (2, 3) and mood == "open"
    A = Layer()
    A.d.chord((60, 50, 74, 64), 180, 360, fill=rgb("f2c14e") + (255,))
    A.r(59, 57, 75, 58, "b8862a")
    A.r(66, 47 + tap, 68, 50, "b8862a")
    A.r(136, 46, 164, 57, "c8452f")
    A.r(139, 38, 158, 45, "8a2a1e")
    A.r(141, 40, 156, 43, "cfeedd")
    for y in (49, 53):
        for x in range(140, 156, 5):
            A.r(x, y, x + 2, y + 1, "f4e6d0")
    A.r(165, 50, 168, 52, "d8b07a")
    A.onto(im, INK)
    d = ImageDraw.Draw(im)
    d.line([(63, 53), (65, 51)], fill=rgb("fff3b0"))
    d.line([(144, 41), (147, 41)], fill=rgb("2a5a3a"))
    d.line([(150, 41), (152, 41)], fill=rgb("2a5a3a"))
    if mood == "thanks":  # the purchase, bagged, and hearts going up
        B = Layer()
        B.p([(113, 41), (131, 41), (134, 60), (110, 60)], "d8b07a")
        B.r(113, 41, 131, 43, "b8905a")
        B.onto(im, INK)
        d = ImageDraw.Draw(im)
        d.ellipse((117, 49, 126, 55), fill=rgb("3f7ab8"))
        d.polygon([(125, 52), (130, 48), (130, 56)], fill=rgb("3f7ab8"))
        d.point((119, 51), fill=rgb("ffffff"))
        for i, x in enumerate((72, 118, 80)):
            y = 40 - (t + i * 3) % 8 * 3
            heart(d, x + (t + i) % 2, y, "ff5a7a")
    if mood == "broke":  # a moth where the money should be
        d = ImageDraw.Draw(im)
        mx, my = 70 + (0, 2, 3, 2, 0, -2, -3, -2)[t % 8], 24 + (0, -2, 0, 2, 0, -2, 0, 2)[t % 8]
        wing = 3 if t % 2 else 1
        for side in (-1, 1):
            d.polygon([(mx, my), (mx + side * 5, my - wing), (mx + side * 4, my + 2)], fill=rgb("cfc4b0"), outline=rgb(INK))
        d.line([(mx, my - 2), (mx, my + 2)], fill=rgb("4a3a2a"))
    # paws on the counter: the left one taps the bell
    F = Layer()
    if tap:  # the arm reaching over
        F.l([(86, 57), (78, 49), (70, 46)], C["mask"], 5)
    paw(F, 68 if tap else 82, 46 if tap else 58)
    paw(F, 110, 58)
    F.onto(im, INK)
    if t in (3, 4) and mood == "open":
        d = ImageDraw.Draw(im)
        for a, b in (((58, 47), (54, 44)), ((76, 47), (80, 44)), ((57, 53), (52, 53))):
            d.line([a, b], fill=rgb("fff3b0"))
    lights(im, t)
    return im


def heart(d, x, y, c):
    d.ellipse((x - 3, y - 2, x, y + 1), fill=rgb(c))
    d.ellipse((x, y - 2, x + 3, y + 1), fill=rgb(c))
    d.polygon([(x - 3, y), (x + 3, y), (x, y + 4)], fill=rgb(c))


def zed(d, x, y, s, c):
    for dx, dy, col in ((1, 1, INK), (0, 0, c)):
        d.line([(x + dx, y + dy), (x + s + dx, y + dy)], fill=rgb(col))
        d.line([(x + s + dx, y + dy), (x + dx, y + s + dy)], fill=rgb(col))
        d.line([(x + dx, y + s + dy), (x + s + dx, y + s + dy)], fill=rgb(col))


def sleeping_cat(im, x, base, t, crown=False, snore=-1):
    """The same Siamese curled up and asleep; (x, base) is the middle of what it lies on."""
    breathe = 1 if t % 8 in (4, 5, 6, 7) else 0
    B = Layer()
    B.e(x - 12, base - 20 - breathe, x + 28, base, C["fur"])
    B.e(x + 8, base - 16 - breathe, x + 28, base, C["shade"])
    B.e(x + 7, base - 17 - breathe, x + 25, base - 3, C["fur"])
    B.onto(im, C["line"])
    hx = x - 9
    K, hy = cat(hx, base - 13 + 33 - breathe, "fish", t, body=False, tail=0)
    for s in (-1, 1):  # shut eyes over the open ones
        ex = hx + s * 10
        K.e(ex - 6, hy - 4, ex + 5, hy + 6, C["mask2"])
        K.l([(ex - 4, hy + 1), (ex - 2, hy + 3), (ex + 1, hy + 3), (ex + 3, hy + 1)], C["fur"], 1)
    K.onto(im, C["line"])
    whiskers(im, hx, hy, "fish")
    if not crown:
        santa(im, hx, hy)
    if crown:
        R = Layer()
        R.p([(hx - 8, hy - 8), (hx - 9, hy - 18), (hx - 4, hy - 13), (hx, hy - 20), (hx + 4, hy - 13), (hx + 9, hy - 18), (hx + 8, hy - 8)], "ffd23f")
        R.r(hx - 8, hy - 10, hx + 8, hy - 8, "e0a52a")
        R.r(hx - 1, hy - 13, hx + 1, hy - 11, "d8432f")
        R.px([(hx - 5, hy - 9), (hx + 5, hy - 9)], "8fe8ff")
        R.onto(im, INK)
    T = Layer()
    tip = 1 if t % 8 in (1, 2) else 0
    pts = [(x + 26, base - 9), (x + 27, base - 3), (x + 18, base - 1), (x + 4, base - 1 - tip)]
    T.l(pts, C["mask"], 5)
    T.e(x + 1, base - 4 - tip, x + 6, base + 1 - tip, C["mask"])
    paw(T, hx - 7, base - 1)
    paw(T, hx + 7, base - 1)
    T.onto(im, C["line"])
    d = ImageDraw.Draw(im)
    for i in range(3):  # Z z z
        step = (t + i * 8 / 3) % 8
        zed(d, int(hx + snore * (24 + step * 1.5)), int(base - 23 - step * 1.6), 2 + int(step // 3), "e8f4ff")


def pile(d, cx, floor, rows, labels=LABELS, lid="e8f0f4"):
    """Cans stacked in rows (widest first), centred on `cx`; returns the top of the stack and the cans' corners."""
    corners = []
    for r, n in enumerate(rows):
        x0 = cx - n * 10 // 2
        y = floor - 7 * (r + 1)
        for i in range(n):
            can(d, x0 + i * 10, y, labels[(i + r * 3) % len(labels)], lid)
            corners.append((x0 + i * 10, y))
    return floor - 7 * len(rows), corners


def coin(d, x, y):
    d.ellipse((x, y, x + 5, y + 3), fill=rgb("ffd23f"), outline=rgb("9a6a10"))
    d.point((x + 2, y + 1), fill=rgb("fff3b0"))


def coins(d, cx, floor, half, high, seed=3):
    """A mound of gold coins `half` wide to each side of `cx` and `high` tall."""
    rng = np.random.default_rng(seed)
    for row in range(high // 2 + 1):
        y = floor - 3 - row * 2
        w = max(int(half * (1 - row / (high / 2 + 1))), 2)
        for x in range(cx - w, cx + w - 2, 4):
            coin(d, x + int(rng.integers(-1, 2)), y + int(rng.integers(0, 2)))


GEMS = {"ruby": ("d8324a", "ff9aa8"), "sapphire": ("2f7ae0", "9ad0ff"), "emerald": ("1f9a5a", "8ff0b0"), "diamond": ("9fdcf0", "ffffff")}


def gem(d, x, y, kind, r=3):
    body, shine = GEMS[kind]
    d.polygon([(x - r, y), (x - r // 2, y - r + 1), (x + r // 2, y - r + 1), (x + r, y), (x, y + r)], fill=rgb(body), outline=rgb(INK))
    d.line([(x - r // 2, y - 1), (x, y - 1)], fill=rgb(shine))


def chest(im, x, y):
    """An open treasure chest, 26 wide; (x, y) is the top left corner of its box."""
    T = Layer()
    T.p([(x, y), (x + 2, y - 11), (x + 24, y - 11), (x + 26, y)], "6a3a1c")
    T.r(x + 3, y - 9, x + 23, y - 3, "3a1e0e")
    T.r(x, y, x + 26, y + 13, "8a5230")
    T.onto(im, INK)
    d = ImageDraw.Draw(im)
    for i in range(14):  # what spills over the edge
        coin(d, x + 1 + (i * 7) % 20, y - 4 + (i * 3) % 5)
    gem(d, x + 8, y - 3, "ruby")
    gem(d, x + 18, y - 4, "emerald")
    T = Layer()
    T.r(x, y + 1, x + 26, y + 3, "e0a52a")
    for bx in (x + 2, x + 22):
        T.r(bx, y + 1, bx + 2, y + 13, "e0a52a")
    T.r(x + 11, y + 3, x + 15, y + 8, "ffd23f")
    T.r(x + 13, y + 5, x + 13, y + 6, INK)
    T.onto(im)


def bar(d, x, y):
    """A gold bar 12 wide and 6 high."""
    d.polygon([(x + 2, y), (x + 9, y), (x + 11, y + 5), (x, y + 5)], fill=rgb("f2b630"), outline=rgb("7a4a10"))
    d.line([(x + 3, y + 1), (x + 8, y + 1)], fill=rgb("fff0a0"))


def bars(d, x, floor, rows):
    for r in range(rows):
        for i in range(rows - r):
            bar(d, x + r * 6 + i * 12, floor - 6 * (r + 1))


def fish_statue(im, x, y):
    """A golden fish on a stone plinth; (x, y) is the middle of the plinth's top."""
    T = Layer()
    T.r(x - 9, y, x + 9, y + 3, "c4d0dc")
    T.r(x - 7, y + 4, x + 7, y + 16, "8a9aac")
    T.r(x - 10, y + 17, x + 10, y + 19, "c4d0dc")
    T.r(x - 1, y - 4, x + 1, y - 1, "b8862a")
    T.e(x - 8, y - 16, x + 7, y - 4, "ffd23f")
    T.p([(x + 5, y - 10), (x + 12, y - 16), (x + 12, y - 4)], "f2b630")
    T.p([(x - 3, y - 15), (x + 2, y - 20), (x + 4, y - 15)], "f2b630")
    T.r(x - 5, y - 12, x - 4, y - 11, INK)
    T.l([(x - 1, y - 14), (x + 1, y - 10), (x - 1, y - 6)], "b8862a")
    T.onto(im, INK)


def cup(im, x, y):
    """A trophy cup on a shelf; (x, y) is the middle of the shelf's top."""
    T = Layer()
    T.r(x - 12, y, x + 12, y + 2, "c89560")
    T.r(x - 10, y + 3, x - 8, y + 6, "6a4228")
    T.r(x + 8, y + 3, x + 10, y + 6, "6a4228")
    T.d.arc((x - 11, y - 17, x - 3, y - 9), 60, 300, fill=rgb("e0a52a") + (255,), width=2)
    T.d.arc((x + 3, y - 17, x + 11, y - 9), 240, 120, fill=rgb("e0a52a") + (255,), width=2)
    T.d.chord((x - 7, y - 25, x + 7, y - 8), 0, 180, fill=rgb("ffd23f") + (255,))
    T.r(x - 7, y - 18, x + 7, y - 16, "ffd23f")
    T.r(x - 1, y - 8, x + 1, y - 4, "e0a52a")
    T.r(x - 5, y - 3, x + 5, y - 1, "f2b630")
    T.l([(x - 4, y - 15), (x - 4, y - 12)], "fff3b0")
    T.onto(im, INK)


def chandelier(im, x, t):
    T = Layer()
    T.l([(x, 0), (x, 8)], "e0a52a")
    T.d.arc((x - 13, 0, x + 13, 16), 0, 180, fill=rgb("ffd23f") + (255,), width=2)
    T.r(x - 2, 8, x + 2, 17, "f2b630")
    for dx in (-13, -7, 7, 13):
        yy = 7 if abs(dx) == 13 else 12
        T.r(x + dx - 1, yy - 3, x + dx + 1, yy, "f4f0e0")
        T.r(x + dx, yy - 6 + (t + dx) % 2, x + dx, yy - 4, "ffe066")
    T.onto(im, INK)
    d = ImageDraw.Draw(im)
    for dx, yy in ((-10, 18), (-4, 21), (0, 23), (4, 21), (10, 18)):
        d.point((x + dx, yy), fill=rgb("dff6ff" if (t + dx) % 4 < 2 else "9fdcf0"))
        d.point((x + dx, yy - 1), fill=rgb("9fdcf0"))


def portrait(im, x, y):
    """A framed painting of the founder: the same cat, very small and very serious."""
    d = ImageDraw.Draw(im)
    d.rectangle((x, y, x + 23, y + 25), fill=rgb("e0a52a"), outline=rgb(INK))
    d.rectangle((x + 2, y + 2, x + 21, y + 23), fill=rgb("2a5a6a"), outline=rgb("fff0a0"))
    cx = x + 12
    for side in (-1, 1):
        d.polygon([(cx + side * 8, y + 12), (cx + side * 7, y + 5), (cx + side * 2, y + 9)], fill=rgb(C["mask"]))
    d.ellipse((cx - 8, y + 8, cx + 8, y + 19), fill=rgb(C["fur"]))
    d.ellipse((cx - 4, y + 11, cx + 4, y + 18), fill=rgb(C["mask"]))
    for side in (-1, 1):
        d.rectangle((cx + side * 4 - 1, y + 12, cx + side * 4, y + 13), fill=rgb(C["eye"]))
    d.polygon([(cx - 7, y + 23), (cx - 4, y + 19), (cx + 4, y + 19), (cx + 7, y + 23)], fill=rgb("8a2a3a"))


def walls(kind):
    """The room itself: a stone vault, a velvet hall or a room of gold."""
    base, seam, floor, edge, board, light = {
        "stone": (["2a3248", "333d56", "3c4762", "354058"], "222a3c", "5a4a42", "8a7464", "44362f", (30, 24, 8)),
        "velvet": (["4a1830", "5a1e3a", "6a2644", "5e203c"], "3a1024", "4a3428", "c89a3c", "34241a", (30, 22, 10)),
        "gold": (["8a5a10", "a87218", "c08a20", "b07c1c"], "6a420a", "7a1c2c", "ffd23f", "5a1220", (34, 30, 16)),
    }[kind]
    im = Image.new("RGB", (W, H))
    im = bands(im, base, 0, 66, 0.7)
    d = ImageDraw.Draw(im)
    if kind == "velvet":  # folds, and two gold pillars
        for x in range(4, W, 10):
            d.line([(x, 0), (x, 66)], fill=rgb(seam), width=2)
        for x in (57, 186):
            d.rectangle((x, 0, x + 5, 66), fill=rgb("c89a3c"))
            d.line([(x + 1, 0), (x + 1, 66)], fill=rgb("fff0a0"))
    else:
        for row, y in enumerate(range(0, 66, 11)):  # blocks
            d.line([(0, y), (W, y)], fill=rgb(seam))
            for x in range((row % 2) * 12, W, 24):
                d.line([(x, y), (x, y + 11)], fill=rgb(seam))
                if kind == "gold":
                    d.line([(x + 2, y + 2), (x + 7, y + 2)], fill=rgb("ffe680"))
    d.rectangle((0, 66, W, H), fill=rgb(floor))
    d.line([(0, 66), (W, 66)], fill=rgb(edge))
    for x in range(-20, W, 28):
        d.line([(x + 20, 67), (x, H)], fill=rgb(board))
    a = np.asarray(im).astype(int)  # a lamp over the pile
    ys, xs = np.mgrid[0:H, 0:W]
    m = (np.abs(xs - 120) < 14 + ys * 0.55) & (BAYER[ys % 4, xs % 4] < 0.45)
    a[m] += light
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def door(im, golden):
    """The round door, swung open."""
    ring, plate, inner, rivet, hub, spoke = (("9a6a10", "f2b630", "c89420", "fff3b0", "7a4a10", "fff0a0") if golden
                                             else ("5c6b7c", "8a9aac", "6e7e90", "c4d0dc", "3a4654", "d8a840"))
    D = Layer()
    D.e(0, 6, 54, 74, ring)
    D.e(3, 10, 51, 70, plate)
    D.e(8, 16, 46, 64, inner)
    for x, y in ((27, 13), (27, 67), (6, 40), (48, 40), (12, 21), (42, 21), (12, 59), (42, 59)):
        D.r(x - 1, y - 1, x + 1, y + 1, rivet)
    D.e(15, 28, 39, 52, hub)
    D.e(18, 31, 36, 49, inner)
    for a, b in (((27, 26), (27, 54)), ((13, 40), (41, 40)), ((17, 30), (37, 50)), ((37, 30), (17, 50))):
        D.l([a, b], spoke, 2)
    D.e(23, 36, 31, 44, "f2c14e")
    D.onto(im, "141a26")
    d = ImageDraw.Draw(im)
    d.arc((5, 12, 49, 68), 150, 230, fill=rgb("fff8d0" if golden else "cfdcea"), width=2)


def bank(level, t):
    n = BANK_LEVELS.index(level)
    im = walls("gold" if level == "golden" else "velvet" if level == "palace" else "stone")
    door(im, level == "golden")
    cx, floor = 120, 77
    d = ImageDraw.Draw(im)
    if n <= 1:  # nothing, or next to nothing
        for i in range(0, 17, 4):  # a cobweb in the corner
            d.line([(W - 1, i), (W - 1 - (16 - i), 0)], fill=rgb("7d8aa0"))
        d.line([(W - 1, 0), (W - 18, 16)], fill=rgb("7d8aa0"))
        for r in (7, 13):
            d.arc((W - 1 - r, -r, W - 1 + r, r), 90, 180, fill=rgb("9aa6ba"))
        P = Layer()
        P.e(cx - 30, floor - 8, cx + 36, floor + 2, "8a2a3a")
        P.e(cx - 26, floor - 9, cx + 32, floor - 1, "c8455a")
        P.onto(im, INK)
        d = ImageDraw.Draw(im)
        if level == "empty":
            can(d, 66, 68, "7d8a96", "3a4654")  # one, open and empty
            d.line([(67, 66), (72, 63)], fill=rgb("e8f0f4"))
        else:
            for x, y, label in ((60, 70, 0), (71, 70, 1), (65, 63, 2), (167, 69, 3)):
                can(d, x, y, LABELS[label])
            sparkle(d, 68 + t // 4, 65, "fff3b0", 2 if t % 4 < 2 else 1)
        sleeping_cat(im, cx, floor - 5, t)
        lights(im, t)
        return im
    golden_cans = level == "golden"
    rows = {"small": (8, 7), "pile": (10, 9, 8, 7), "stacks": (10, 9, 8, 7, 6)}.get(level, (8, 7, 6, 5, 4))
    corners = []
    if n >= 8:  # a red carpet under it all
        d.polygon([(70, 66), (170, 66), (186, H), (54, H)], fill=rgb("a82a3a"))
        d.line([(70, 66), (54, H)], fill=rgb("ffd23f"))
        d.line([(170, 66), (186, H)], fill=rgb("ffd23f"))
    if level == "stacks":  # stacks against the wall
        for x, high in ((58, 4), (68, 2), (169, 2), (178, 5)):
            for r in range(high):
                can(d, x, floor - 7 * (r + 1), LABELS[(r + x) % len(LABELS)])
                corners.append((x, floor - 7 * (r + 1)))
    if level == "trophies" or n >= 8:
        cup(im, 68, 43)
        fish_statue(im, 177, 45)
        d = ImageDraw.Draw(im)
    if n >= 8:
        chandelier(im, 74, t)
        portrait(im, 162, 2)
        d = ImageDraw.Draw(im)
    top, more = pile(d, cx, floor, rows, ("e0a52a", "ffd23f", "c8452f") if golden_cans else LABELS, "fff0a0" if golden_cans else "e8f0f4")
    corners += more
    if n <= 4:
        for i, x in enumerate({"small": (62, 170), "pile": (60, 176), "stacks": (48, 160)}[level]):
            can(d, x, floor - 6 + i % 2, LABELS[i + 1])
            corners.append((x, floor - 6))
    if n >= 5:  # gold joins the cans: a chest and coins
        chest(im, 53, 63)
        d = ImageDraw.Draw(im)
        coins(d, 82, H, 13, 9)
        coins(d, 160, H, 16 if n == 5 else 10, 12 if n == 5 else 6, seed=5)
        for x, y in ((98, 75), (140, 76), (44, 74), (186, 74)):
            coin(d, x, y)
    if n >= 6:  # bars and stones
        bars(d, 154, floor + 1, 3)
        for x, y, kind in ((97, 72, "ruby"), (118, 75, "sapphire"), (139, 71, "emerald"), (86, 68, "diamond"), (150, 74, "ruby")):
            gem(d, x, y, kind, 4)
    if n >= 9:  # and more of them, raining
        for i, (x, kind) in enumerate(((62, "diamond"), (88, "ruby"), (146, "sapphire"), (158, "diamond"), (58, "emerald"), (150, "ruby"))):
            gem(d, x, (i * 17 + t * 54 // 8) % 54 + 4, kind)
    sleeping_cat(im, cx, top + 1, t, crown=n >= 7, snore=1 if n >= 8 else -1)  # clear of the chandelier
    d = ImageDraw.Draw(im)
    spots = [(x + 2, y + 1) for x, y in corners]
    if n >= 5:
        spots += [(62, 60), (80, 73), (162, 72)]
    if n >= 6:
        spots += [(172, 63), (86, 66), (139, 69)]
    if n >= 7:
        spots += [(68, 22), (176, 30)]
    for i in range({2: 1, 3: 1, 4: 2, 5: 3, 6: 4, 7: 5, 8: 6, 9: 9}[n]):
        x, y = spots[(i * 13 + t // 2 * 7) % len(spots)]
        if (t + i) % 2 == 0:
            sparkle(d, x, y, "fff3b0", 2)
    if level not in ("palace", "golden"):  # they have a chandelier there already
        lights(im, t)
    return im


# The portrait is a window on the sheet: the cat sits at (96, 74) behind its desk.
BOX = (66, 16, 126, 76)
QUIZ_ZOOM = 4


def stage(colours, light):
    im = Image.new("RGB", (W, H))
    im = bands(im, colours, 0, H, 0.6)
    d = ImageDraw.Draw(im)
    for x in range(2, W, 9):  # the folds of the curtain
        d.line([(x, 0), (x, H)], fill=rgb(colours[0]))
    a = np.asarray(im).astype(int)
    ys, xs = np.mgrid[0:H, 0:W]
    m = (np.hypot(xs - 96, (ys - 42) * 1.1) < 24 + BAYER[ys % 4, xs % 4] * 6)
    a[m] += light
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def desk(im, front, top, lamps, t):
    T = Layer()
    T.r(70, 62, 122, 80, front)
    T.r(68, 61, 124, 65, top)
    T.onto(im, INK)
    d = ImageDraw.Draw(im)
    for i, x in enumerate(range(73, 122, 8)):
        d.rectangle((x, 69, x + 2, 71), fill=rgb(lamps[(i + t // 2) % len(lamps)]))


def tie(im, hy):
    B = Layer()
    B.p([(89, hy + 13), (96, hy + 16), (89, hy + 19)], "d8432f")
    B.p([(103, hy + 13), (96, hy + 16), (103, hy + 19)], "d8432f")
    B.r(95, hy + 15, 97, hy + 17, "a82a22")
    B.onto(im, INK)


def host(t):
    im = stage(["3a2a6a", "4a3684", "5a429c", "4a3684"], (34, 30, 30))
    K, hy = cat(96, 72, "fish", t, tail=0)
    K.onto(im, C["line"])
    whiskers(im, 96, hy, "fish")
    tie(im, hy)
    santa(im, 96, hy)
    desk(im, "2a5a8a", "f2c14e", ("fff3b0", "7a9ac0"), t)
    F = Layer()
    paw(F, 82, 61)
    paw(F, 110, 61)
    F.onto(im, INK)
    Q = Layer()  # a question mark beside its head
    y = 22 + [0, 0, 1, 2, 2, 2, 1, 0][t % 8]
    x = 70 if WINTER else 116  # in December the hat's bobble hangs on the right
    Q.l([(x, y + 2), (x + 2, y), (x + 5, y), (x + 7, y + 2), (x + 7, y + 4), (x + 4, y + 7), (x + 4, y + 9)], "ffd23f", 2)
    Q.r(x + 3, y + 12, x + 5, y + 14, "ffd23f")
    Q.onto(im, INK)
    return im


def right(t):
    im = stage(["1f6a54", "27826a", "2f9a7a", "27826a"], (60, 50, 10))
    hop = [0, 1, 2, 1, 0, 1, 2, 1][t % 8]
    K, hy = cat(96, 72 - hop, "fish", t, tail=0, face="happy")
    K.onto(im, C["line"])
    whiskers(im, 96, hy, "fish")
    tie(im, hy)
    santa(im, 96, hy)
    desk(im, "2a5a8a", "f2c14e", ("fff3b0", "ff9ac0", "8fe8ff"), t * 2)
    F = Layer()  # both paws up
    for s in (-1, 1):
        x, y = 96 + s * 24, hy + 13 - 2 * hop
        F.l([(96 + s * 14, 63), (x, y)], C["mask"], 5)
        paw(F, x, y - 1)
    F.onto(im, C["line"])
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(4)
    for i in range(26):  # confetti, falling and coming round again
        x, y0 = int(rng.integers(68, 124)), int(rng.integers(0, 60))
        y = 14 + (y0 + t * 60 // 8) % 60
        d.rectangle((x, y, x + 1, y + 1 - (i + t) % 2), fill=rgb(("ffd23f", "ff6a8a", "8fe8ff", "b6ff6a")[i % 4]))
    for i, (x, y) in enumerate(((72, 24), (119, 30))):
        if (t // 2 + i) % 2 == 0:
            sparkle(d, x, y, "ffffff", 3)
    return im


def wrong(t):
    im = stage(["4a1c2c", "5a2436", "6a2c40", "5a2436"], (20, 6, 6))
    slump = 2 if t >= 2 else 1
    K, hy = cat(96, 72 + slump, "fish", t, tail=0)
    # the eye that shows: shut flat
    ex = 106
    K.e(ex - 6, hy - 4, ex + 5, hy + 6, C["mask2"])
    K.r(ex - 4, hy + 1, ex + 3, hy + 1, C["fur"])
    K.r(92, hy + 7, 100, hy + 9, C["mask"])
    K.l([(92, hy + 9), (94, hy + 8), (96, hy + 9), (98, hy + 8), (100, hy + 9)], C["shade"])
    K.onto(im, C["line"])
    whiskers(im, 96, hy, "fish")
    tie(im, hy)
    santa(im, 96, hy)
    desk(im, "3a3a4c", "8a7464", ("7a2a2a", "3a2a2a"), t)
    F = Layer()
    paw(F, 112, 61)
    F.onto(im, INK)
    F = Layer()  # the other paw over its face
    F.l([(80, 63), (82, hy + 12), (87, hy + 2)], C["mask"], 7)
    F.e(79, hy - 8, 95, hy + 6, C["mask"])
    F.r(82, hy - 8, 91, hy - 7, C["mask2"])
    for x in (83, 87, 91):
        F.l([(x, hy - 7), (x, hy - 3)], C["line"])
    F.onto(im, "e8d8c0")
    d = ImageDraw.Draw(im)
    drop = min(t, 5)
    d.polygon([(118, hy - 10 + drop), (115, hy - 3 + drop), (121, hy - 3 + drop)], fill=rgb("8fd4f0"))
    d.ellipse((115, hy - 5 + drop, 121, hy + 1 + drop), fill=rgb("8fd4f0"))
    d.point((117, hy - 3 + drop), fill=rgb("ffffff"))
    for i in range(3):
        d.line([(70 + i * 4, 22), (70 + i * 4, 28 + (i + t // 2) % 3)], fill=rgb("9a5a6a"))
    return im


def streak(t):
    """Three right in a row and more: shades on, the stage on fire."""
    im = stage(["1a1038", "2a1650", "3a1e68", "2a1650"], (60, 30, 0))
    flames(im, 66, 126, 66, t, 30)
    hop = [0, 1, 2, 1, 0, 1, 2, 1][t % 8]
    K, hy = cat(96, 72 - hop, "fish", t, tail=0)
    K.onto(im, C["line"])
    whiskers(im, 96, hy, "fish")
    shades(im, 96, hy, t)
    tie(im, hy)
    santa(im, 96, hy)
    desk(im, "2a5a8a", "f2c14e", ("ff8a3a", "ffd23f", "ff5a5a"), t * 2)
    F = Layer()
    paw(F, 82, 61)
    paw(F, 110, 61)
    F.onto(im, INK)
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(((74, 24), (118, 34))):
        if (t // 2 + i) % 2 == 0:
            sparkle(d, x, y, "ffffff", 3)
    return im


def shades(im, x, hy, t):
    T = Layer()
    for s in (-1, 1):
        T.p([(x + s * 3, hy - 3), (x + s * 17, hy - 3), (x + s * 15, hy + 4), (x + s * 6, hy + 4)], "14101c")
    T.r(x - 4, hy - 3, x + 4, hy - 2, "14101c")
    T.onto(im, "e0a52a")
    d = ImageDraw.Draw(im)
    for s in (-1, 1):
        gx = x + s * 10 - 4 + (t % 8)
        if -5 < gx - (x + s * 10) < 4:
            d.line([(gx, hy - 1), (gx - 2, hy + 2)], fill=rgb("ffffff"))


def flames(im, x0, x1, base, t, height):
    d = ImageDraw.Draw(im)
    for i, x in enumerate(range(x0, x1, 7)):
        h = height - (0, 8, 3, 11, 5, 9, 2, 7)[(t + i * 3) % 8]
        for c, k in (("e0452a", 1.0), ("ff8a2a", 0.66), ("ffd23f", 0.36)):
            d.polygon([(x - 5 * k - 1, base), (x + (t + i) % 3 - 1, base - h * k), (x + 5 * k + 1, base)], fill=rgb(c))


# ---------------------------------------------------------------- the Catsino


def parlour(colours, t):
    """A curtained room with a lamp, the back of every table."""
    im = Image.new("RGB", (W, H))
    im = bands(im, colours, 0, H, 0.6)
    d = ImageDraw.Draw(im)
    for x in range(3, W, 11):
        d.line([(x, 0), (x, H)], fill=rgb(colours[0]), width=2)
    a = np.asarray(im).astype(int)
    ys, xs = np.mgrid[0:H, 0:W]
    m = np.hypot((xs - 96) / 1.6, ys - 40) < 34 + BAYER[ys % 4, xs % 4] * 7
    a[m] += (30, 22, 8)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def felt(im, top=58):
    T = Layer()
    T.r(0, top, W, H, "1f7a4a")
    T.r(0, top, W, top + 4, "7a4a2c")
    T.r(0, top + 5, W, top + 5, "145a34")
    T.onto(im, INK)
    d = ImageDraw.Draw(im)
    d.line([(0, top + 1), (W, top + 1)], fill=rgb("c89560"))
    d.arc((30, top + 6, 162, top + 42), 180, 360, fill=rgb("e0c25a"))


def chips(d, x, base, n, c):
    for i in range(n):
        y = base - i * 3
        d.ellipse((x - 5, y - 2, x + 5, y + 2), fill=rgb(c), outline=rgb(INK))
        d.line([(x - 2, y - 1), (x + 2, y - 1)], fill=rgb("ffffff"))


def card(d, x, y, pip):
    d.rectangle((x, y, x + 9, y + 13), fill=rgb("ffffff"), outline=rgb(INK))
    heart(d, x + 5, y + 5, pip)


def dealer(im, x, y, t, face=None, paws=True):
    """The cat in a dealer's eyeshade, sitting behind a table."""
    K, hy = cat(x, y, "fish", t, tail=0, face=face)
    K.onto(im, C["line"])
    whiskers(im, x, hy, "fish")
    B = Layer()
    B.p([(x - 7, hy + 13), (x, hy + 16), (x - 7, hy + 19)], "d8322e")
    B.p([(x + 7, hy + 13), (x, hy + 16), (x + 7, hy + 19)], "d8322e")
    B.r(x - 1, hy + 15, x + 1, hy + 17, "a82a22")
    B.onto(im, INK)
    if WINTER:
        santa(im, x, hy)
    else:
        V = Layer()
        V.d.chord((x - 17, hy - 19, x + 17, hy - 1), 180, 360, fill=rgb("2f9a5a") + (190,))
        V.r(x - 18, hy - 11, x + 18, hy - 9, "145a34")
        V.onto(im, INK)
    return hy


def hands(im, at, arms=()):
    """Paws at `at`; `arms` holds, for each paw that is away from the body, the points of its leg."""
    F = Layer()
    for pts in arms:
        arm(F, *pts)
    for x, y in at:
        paw(F, x, y)
    F.onto(im, INK)


def sign(im, text, x, y, t):
    d = ImageDraw.Draw(im)
    w = len(text) * 7 - 2
    d.rectangle((x - 4, y - 3, x + w + 4, y + 10), fill=rgb("3a1430"), outline=rgb("ffd23f"))
    word(d, text, x, y, "ffd23f" if t % 8 < 6 else "fff3b0", "a8322e")
    for i, bx in enumerate(range(x - 4, x + w + 5, 5)):
        for by in (y - 3, y + 10):
            d.point((bx, by), fill=rgb("ffffff" if (i + t // 2) % 2 else "e0a52a"))


VELVET = ["4a1430", "5a1a3a", "6a2244", "5a1a3a"]


def casino(t, mood):
    """The lobby: the dealer at the table, and what today has been like for the player."""
    if mood == "break":
        im = parlour(["14182a", "1a1e34", "20243e", "1a1e34"], t)
        sign(im, "CLOSED", 14, 8, 0)
        felt(im, 62)
        sleeping_cat(im, 100, 66, t)
        lights(im, t)
        return im
    im = parlour(VELVET, t)
    sign(im, "CATSINO", 8, 9, t)
    hy = dealer(im, 100, 70, t, face={"up": "sad"}.get(mood))
    felt(im)
    d = ImageDraw.Draw(im)
    if mood == "up":  # the player is winning: the chips have left the dealer's side
        for x, n, c in ((22, 7, "d8322e"), (34, 9, "2f7ae0"), (46, 6, "e0a52a"), (58, 8, "1f1f2a")):
            chips(d, x, 75, n, c)
        chips(d, 160, 73, 1, "d8322e")
        sparkle(d, (22, 34, 46, 58)[t // 2 % 4], 52, "ffffff", 2)
        hands(im, ((86, 59), (114, 59)))
    elif mood == "down":  # a consolation can, pushed across the felt
        slide = (0, 1, 2, 4, 6, 7, 7, 7)[t % 8]
        can(d, 62 - slide * 2, 66, "3f7ab8")
        for x, n, c in ((150, 7, "d8322e"), (163, 9, "2f7ae0"), (176, 6, "e0a52a")):
            chips(d, x, 74, n, c)
        hands(im, ((80 - slide * 2, 67), (114, 59)), [((91, 53), (84 - slide, 62), (80 - slide * 2, 67))])
        heart(d, 132, 26 - t % 8 // 2, "ff5a7a")
    else:
        for i, x in enumerate((36, 49, 62)):
            card(d, x, 63 - (2 if (t // 2) % 3 == i else 0), "d8322e" if i != 1 else "1f1f2a")
        for x, n, c in ((142, 4, "d8322e"), (155, 6, "2f7ae0"), (168, 3, "e0a52a")):
            chips(d, x, 73, n, c)
        hands(im, ((86, 59), (114, 59)))
    lights(im, t)
    return im


def symbol(d, x, y, kind):
    if kind == "can":
        can(d, x - 4, y - 3, "3f7ab8")
    elif kind == "fish":
        d.ellipse((x - 4, y - 3, x + 3, y + 3), fill=rgb("e0782a"))
        d.polygon([(x + 2, y), (x + 5, y - 3), (x + 5, y + 3)], fill=rgb("e0782a"))
        d.point((x - 2, y - 1), fill=rgb(INK))
    elif kind == "heart":
        heart(d, x, y - 1, "d8322e")
    else:
        gem(d, x, y - 1, "sapphire", 4)


def slots(t, win):
    im = parlour(VELVET, t)
    hy = dealer(im, 50, 70, t, face="wow" if win else None)
    felt(im, 62)
    M = Layer()
    M.r(94, 10, 168, 66, "c8323a")
    M.r(98, 4, 164, 12, "e0a52a")
    M.r(100, 20, 162, 46, "2a1420")
    M.r(94, 52, 168, 56, "8a1e2a")
    M.r(169, 26, 172, 46, "c4d0dc")
    M.e(166, 18 + (6 if t < 2 and not win else 0), 175, 27 + (6 if t < 2 and not win else 0), "d8322e")
    M.r(116, 58, 146, 62, "2a1420")
    M.onto(im, INK)
    d = ImageDraw.Draw(im)
    kinds = ("can", "fish", "heart", "gem")
    for i in range(3):
        x = 102 + i * 20
        d.rectangle((x, 22, x + 18, 44), fill=rgb("f8f0e0"))
        if win:
            symbol(d, x + 9, 33, "fish")
        else:
            reel = im.copy()
            r = ImageDraw.Draw(reel)
            for k in range(-1, 3):
                y = 27 + k * 11 + (t * 5 + i * 3) % 11
                symbol(r, x + 9, y, kinds[(k - (t * 5 + i * 3) // 11 + i) % 4])
            im.paste(reel.crop((x, 22, x + 19, 45)), (x, 22))
    for i, x in enumerate(range(100, 165, 8)):
        d.rectangle((x, 6, x + 2, 9), fill=rgb("fff3b0" if (i + t) % 2 else "c8323a"))
    hands(im, ((36, 62), (64, 62)))
    d = ImageDraw.Draw(im)
    if win:
        coins(d, 131, H, 34, 12, seed=2)
        rng = np.random.default_rng(6)
        for i in range(18):
            x, y0 = int(rng.integers(112, 150)), int(rng.integers(0, 24))
            coin(d, x + (i % 3 - 1) * 6, 52 + (y0 + t * 3) % 24)
        for x, y in ((90, 16), (180, 40), (20, 22), (84, 42)):
            if (t + x) % 4 < 2:
                sparkle(d, x, y, "fff3b0", 3)
    lights(im, t)
    return im


def big_coin(im, x, y, turn, face):
    w = (10, 8, 4, 1, 4, 8, 10, 8)[turn % 8]
    T = Layer()
    T.e(x - w, y - 10, x + w, y + 10, "ffd23f")
    if w > 3:
        T.e(x - w + 2, y - 8, x + w - 2, y + 8, "f2b630")
    T.onto(im, INK)
    if w >= 8 and face:
        d = ImageDraw.Draw(im)
        d.ellipse((x - 5, y - 3, x + 2, y + 3), fill=rgb("9a6a10"))
        d.polygon([(x + 1, y), (x + 5, y - 4), (x + 5, y + 4)], fill=rgb("9a6a10"))
        d.point((x - 3, y - 1), fill=rgb("fff3b0"))


def flip(t, win):
    im = parlour(["14304a", "1a3c5a", "20486a", "1a3c5a"], t)
    hy = dealer(im, 76, 70, t, face="happy" if win else None)
    felt(im)
    d = ImageDraw.Draw(im)
    for x, n, c in ((20, 4, "d8322e"), (33, 6, "e0a52a")):
        chips(d, x, 73, n, c)
    if win:
        big_coin(im, 140, 46, 0, True)
        up = 48 - (t % 4 < 2) * 3
        hands(im, ((56, up), (90, 59)), [((67, 56), (59, 57), (56, up))])
        d = ImageDraw.Draw(im)
        for i, (x, y) in enumerate(((122, 26), (160, 34), (152, 62), (118, 56), (140, 22))):
            if (t // 2 + i) % 2 == 0:
                sparkle(d, x, y, "fff3b0", 3)
        coins(d, 172, H, 14, 10, seed=4)
    else:
        arc = (52, 34, 20, 12, 10, 12, 20, 34)[t % 8]
        big_coin(im, 130, arc, t, True)
        d = ImageDraw.Draw(im)
        if t % 4:  # none while it lies or hangs still; under it going up, over it coming down
            top = arc + 14 if t % 8 < 4 else arc - 20
            for k in range(3):
                d.line([(126 + k * 4, top), (126 + k * 4, top + 6)], fill=rgb("8fd4f0"))
        up = 56 - (4 if t % 8 in (0, 1) else 0)
        hands(im, ((62, 59), (104, up)), [((87, 56), (104, up))])
    lights(im, t)
    return im


def lottery(t):
    im = parlour(["1a3a2a", "20482f", "265636", "20482f"], t)
    hy = dealer(im, 56, 70, t)
    felt(im, 62)
    S = Layer()
    S.p([(122, 70), (130, 54), (154, 54), (162, 70)], "8a5230")
    S.e(116, 6, 168, 58, "bfe8f4")
    S.e(119, 9, 165, 55, "2a4a5a")
    S.r(136, 2, 148, 7, "e0a52a")
    S.onto(im, INK)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(9)
    colours = ("d8322e", "2f7ae0", "ffd23f", "1f9a5a", "c87ae0", "ff8a2a")
    for i in range(16):
        ang, r = rng.random() * 6.283, rng.random() * 17
        speed = 1 + i % 2
        a = ang + t * 6.283 / 8 * speed
        x, y = 142 + r * np.cos(a), 34 + r * np.sin(a)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=rgb(colours[i % 6]), outline=rgb(INK))
        d.point((x - 1, y - 1), fill=rgb("ffffff"))
    d.arc((121, 11, 163, 53), 190, 250, fill=rgb("ffffff"), width=2)
    T = Layer()  # the ticket it holds up
    bob = (0, 0, 1, 1, 0, 0, -1, -1)[t % 8]
    T.r(80, 46 + bob, 100, 58 + bob, "ffe9a8")
    T.r(83, 49 + bob, 97, 50 + bob, "c8452f")
    T.r(83, 53 + bob, 92, 54 + bob, "7a6a4a")
    T.onto(im, INK)
    hands(im, ((42, 62), (80, 57 + bob)), [((66, 53), (73, 59), (80, 57 + bob))])
    lights(im, t)
    return im


def wheel(t):
    im = parlour(["2a1a4a", "342258", "3e2a66", "342258"], t)
    hy = dealer(im, 54, 70, t, face="happy" if t % 8 in (6, 7) else None)
    felt(im, 66)
    d = ImageDraw.Draw(im)
    cx, cy, r = 138, 38, 32
    d.ellipse((cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3), fill=rgb("e0a52a"), outline=rgb(INK))
    colours = ("d8322e", "f4e6d0", "2f7ae0", "ffd23f", "1f9a5a", "f4e6d0", "c87ae0", "ff8a2a")
    turn = t * 45 / 4
    for i, c in enumerate(colours):
        d.pieslice((cx - r, cy - r, cx + r, cy + r), turn + i * 45, turn + (i + 1) * 45, fill=rgb(c), outline=rgb(INK))
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=rgb("ffd23f"), outline=rgb(INK))
    for k in range(12):
        a = k * np.pi / 6
        d.point((cx + (r + 1) * np.cos(a), cy + (r + 1) * np.sin(a)), fill=rgb("ffffff" if (k + t) % 2 else "7a4a10"))
    d.polygon([(cx - 5, 1), (cx + 5, 1), (cx, 11 + (t % 2))], fill=rgb("ffffff"), outline=rgb(INK))
    hands(im, ((40, 66), (92, 46)))
    T = Layer()
    T.l([(66, 60), (80, 52), (90, 47)], C["mask"], 5)
    T.onto(im, INK)
    hands(im, ((93, 45),))
    lights(im, t)
    return im


# ---------------------------------------------------------------- Grind Nights


def gamer(t, mood):
    """The cat at its keyboard: warming up, busy, on fire, or asleep on it when the grind is over."""
    colours = {"warm": ["101830", "16203c", "1c2848", "16203c"], "busy": ["14143a", "1c1a4a", "24205a", "1c1a4a"],
               "fire": ["3a0e14", "4c141a", "5e1a20", "4c141a"], "over": ["0c1020", "101428", "141830", "101428"]}[mood]
    im = Image.new("RGB", (W, H))
    im = bands(im, colours, 0, H, 0.6)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(12)
    d.rectangle((8, 6, 52, 34), fill=rgb("060a18"), outline=rgb("4a5270"))  # the night outside
    for i in range(14):
        x, y = int(rng.integers(10, 51)), int(rng.integers(8, 32))
        if (i + t) % 8:
            d.point((x, y), fill=rgb("d8d0ff"))
    d.ellipse((38, 10, 46, 18), fill=rgb("f4ecc0"))
    d.line([(30, 6), (30, 34)], fill=rgb("4a5270"))
    if mood == "fire":
        flames(im, 62, 138, 62, t, 52)
    screen = {"warm": "2a5a8a", "busy": "3a7ac0", "fire": "e0702a", "over": "2a6a4a"}[mood]
    if mood == "over":
        felt_desk(im)
        monitor(im, 156, 22, screen, mood, t)
        keyboard(im, 66, 66, t, mood)
        sleeping_cat(im, 92, 70, t)
        lights(im, t)
        return im
    face = "wow" if mood == "fire" else None
    K, hy = cat(92, 70, "fish", t if mood != "busy" else t * 2, tail=0, face=face)
    K.onto(im, C["line"])
    whiskers(im, 92, hy, "fish")
    H_ = Layer()  # the headset
    H_.d.arc((92 - 22, hy - 19, 92 + 22, hy + 14), 190, 350, fill=rgb("22262e") + (255,), width=3)
    for side in (-1, 1):
        H_.e(92 + side * 21 - 4, hy - 4, 92 + side * 21 + 4, hy + 8, "d8322e" if mood == "fire" else "3f7ab8")
    H_.l([(71, hy + 6), (76, hy + 14), (83, hy + 15)], "22262e", 2)
    H_.onto(im, INK)
    santa(im, 92, hy)
    felt_desk(im)
    monitor(im, 156, 22, screen, mood, t)
    keyboard(im, 68, 66, t, mood)
    rate = {"warm": 4, "busy": 2, "fire": 1}[mood]
    left, right_ = (t // rate) % 2 * 3, (t // rate + 1) % 2 * 3
    hands(im, ((80, 62 + left), (104, 62 + right_)))
    d = ImageDraw.Draw(im)
    mugs = {"warm": 1, "busy": 2, "fire": 4}[mood]
    for i in range(mugs):
        mug(d, 14 + i * 11 if i < 3 else 20, 60 if i < 3 else 51, t + i)
    if mood != "warm":
        for side in (-1, 1):
            for k in range(2 if mood == "busy" else 3):
                x = 92 + side * (28 + k * 3)
                y = 62 + k * 4 - (t % 2)
                d.line([(x, y), (x + side * 4, y - 2)], fill=rgb("fff3b0"))
    if mood == "fire":
        for x, y in ((64, 14), (124, 10)):
            if (t + x) % 4 < 2:
                sparkle(d, x, y, "ffd23f", 3)
    lights(im, t)
    return im


def felt_desk(im):
    T = Layer()
    T.r(0, 63, W, H, "6a4228")
    T.r(0, 63, W, 66, "a8704a")
    T.onto(im, INK)


def monitor(im, x, y, colour, mood, t):
    T = Layer()
    T.r(x - 26, y - 4, x + 26, y + 32, "22262e")
    T.r(x - 3, y + 33, x + 3, y + 40, "22262e")
    T.r(x - 12, y + 40, x + 12, y + 43, "22262e")
    T.onto(im, INK)
    d = ImageDraw.Draw(im)
    d.rectangle((x - 23, y - 1, x + 23, y + 29), fill=rgb(colour))
    if mood == "over":  # the trophy screen
        d.chord((x - 7, y + 2, x + 7, y + 18), 0, 180, fill=rgb("ffd23f"))
        d.rectangle((x - 7, y + 6, x + 7, y + 10), fill=rgb("ffd23f"))
        d.rectangle((x - 1, y + 18, x + 1, y + 22), fill=rgb("e0a52a"))
        d.rectangle((x - 6, y + 22, x + 6, y + 24), fill=rgb("f2b630"))
        return
    rng = np.random.default_rng(3)  # a map with territory on it, more of it ours the harder the grind
    share = {"warm": 0.3, "busy": 0.55, "fire": 0.85}[mood]
    for i in range(44):
        px, py = int(rng.integers(x - 21, x + 18)), int(rng.integers(y + 1, y + 25))
        ours = rng.random() < share
        grow = (t + i) % 8 == 0
        d.rectangle((px, py, px + 3 + grow, py + 2 + grow), fill=rgb(("ffd23f" if ours else "9aa4b8")))


def keyboard(im, x, y, t, mood):
    T = Layer()
    T.p([(x, y), (x + 50, y), (x + 54, y + 10), (x - 4, y + 10)], "2a2e3a")
    T.onto(im, INK)
    d = ImageDraw.Draw(im)
    for row in range(3):
        for i in range(12):
            lit = mood in ("busy", "fire") and (i * 5 + row * 3 + t * 3) % 11 == 0
            c = ("ff8a3a" if mood == "fire" else "8fe8ff") if lit else "8a92a8"
            d.rectangle((x + 1 + i * 4, y + 2 + row * 3, x + 3 + i * 4, y + 3 + row * 3), fill=rgb(c))


def mug(d, x, y, t):
    d.rectangle((x, y, x + 7, y + 9), fill=rgb("f4e6d0"), outline=rgb(INK))
    d.arc((x + 5, y + 2, x + 11, y + 7), 270, 90, fill=rgb("f4e6d0"))
    d.rectangle((x + 1, y + 3, x + 6, y + 4), fill=rgb("c8452f"))
    for k in range(2):
        d.point((x + 2 + k * 3 + (t // 2 + k) % 2, y - 2 - (t + k) % 3), fill=rgb("cfd8e8"))


# ---------------------------------------------------------------- tuna gifts


def gift(t, size):
    """A tuna gift on its way: one can, a crate of them, or a whole delivery."""
    im = Image.new("RGB", (W, H))
    colours = {"small": ["f0a0b0", "f4b0bc", "f8c0c8", "f4b0bc"], "big": ["7ab8e8", "8cc4ee", "9ed0f4", "8cc4ee"],
               "huge": ["5a2a7a", "6c328c", "7e3a9e", "6c328c"]}[size]
    im = bands(im, colours, 0, H, 0.6)
    d = ImageDraw.Draw(im)
    for i in range(18):  # polka dots drifting down
        x, y = 34 + i * 37 % 124, 14 + (i * 23 + t * 2) % 60
        d.ellipse((x, y, x + 2, y + 2), fill=rgb("ffffff" if size != "huge" else "ffd23f"))
    d.rectangle((0, 66, W, H), fill=rgb("c89560"))
    d.line([(0, 66), (W, 66)], fill=rgb("8a5a36"))
    hop = (0, 1, 2, 1, 0, 1, 2, 1)[t % 8]
    K, hy = cat(64, 70 - (hop if size == "huge" else 0), "fish", t, tail=1, face="happy" if size != "small" else None)
    K.onto(im, C["line"])
    whiskers(im, 64, hy, "fish")
    santa(im, 64, hy)
    d = ImageDraw.Draw(im)
    if size == "small":
        x = 102 + (0, 1, 2, 3, 3, 2, 1, 0)[t % 8]
        B = Layer()
        B.r(x - 11, 56, x + 11, 70, "a9b6c0")
        B.e(x - 11, 52, x + 11, 60, "e8f0f4")
        B.r(x - 11, 61, x + 11, 66, "3f7ab8")
        B.onto(im, INK)
        ribbon(im, x, 53)
        hands(im, ((x - 12, 66), (54, 66)), [((73, 55), (81, 64), (x - 12, 66))])
    else:
        B = Layer()
        B.r(90, 50, 138, 74, "b07a4a")
        B.r(90, 50, 138, 53, "c89560")
        B.r(90, 70, 138, 74, "8a5a36")
        B.onto(im, INK)
        d = ImageDraw.Draw(im)
        for i in range(4):
            can(d, 95 + i * 10, 43, LABELS[i])
        for i in range(3):
            can(d, 100 + i * 10, 36, LABELS[i + 1])
        d.rectangle((111, 50, 117, 74), fill=rgb("d8322e"))
        ribbon(im, 114, 49)
        if size == "huge":
            d = ImageDraw.Draw(im)
            for bx, n in ((142, 4), (152, 6), (34, 3)):
                for r in range(n):
                    can(d, bx, 66 - 7 * (r + 1) + 6, LABELS[(r + bx) % 5])
            rng = np.random.default_rng(8)
            for i in range(14):
                x, y0 = int(rng.integers(88, 156)), int(rng.integers(0, 60))
                can(d, x, 10 + (y0 + t * 60 // 8) % 60, LABELS[i % 5]) if i < 6 else heart(d, x, 14 + (y0 + t * 60 // 8) % 44, "ff5a7a")
        lift = hop if size == "huge" else 0
        hands(im, ((90, 62), (54, 66)), [((73, 55 - lift), (81, 63), (90, 62))])
    d = ImageDraw.Draw(im)
    heart(d, 92, 24 - t % 8, "e0305a")
    if t % 4 < 2:
        sparkle(d, 126, 30, "ffffff", 3)
    return im


def ribbon(im, x, y):
    T = Layer()
    T.p([(x, y), (x - 10, y - 7), (x - 9, y + 2)], "d8322e")
    T.p([(x, y), (x + 10, y - 7), (x + 9, y + 2)], "d8322e")
    T.r(x - 2, y - 3, x + 2, y + 1, "a82a22")
    T.onto(im, INK)


# ---------------------------------------------------------------- what is written

# name -> (a function of the frame number, the window on the sheet or None for all of it, the blow-up)
GIFT_BOX = (32, 8, 160, 80)
PICTURES = {
    **{name: (lambda t, mood=mood: shop(t, mood), None, ZOOM)
       for name, mood in (("shop", "open"), ("shop-thanks", "thanks"), ("shop-broke", "broke"))},
    **{f"bank-{level}": (lambda t, level=level: bank(level, t), None, ZOOM) for level in BANK_LEVELS},
    **{f"quiz-{mood}": (fn, BOX, QUIZ_ZOOM)
       for mood, fn in (("host", host), ("right", right), ("streak", streak), ("wrong", wrong))},
    **{f"casino-{mood}": (lambda t, mood=mood: casino(t, mood), None, ZOOM) for mood in ("lobby", "up", "down", "break")},
    "casino-slots": (lambda t: slots(t, False), None, ZOOM),
    "casino-slots-win": (lambda t: slots(t, True), None, ZOOM),
    "casino-flip": (lambda t: flip(t, False), None, ZOOM),
    "casino-flip-win": (lambda t: flip(t, True), None, ZOOM),
    "casino-lottery": (lottery, None, ZOOM),
    "casino-wheel": (wheel, None, ZOOM),
    **{f"grind-{mood}": (lambda t, mood=mood: gamer(t, mood), None, ZOOM) for mood in ("warm", "busy", "fire", "over")},
    **{f"gift-{size}": (lambda t, size=size: gift(t, size), GIFT_BOX, 3) for size in ("small", "big", "huge")},
}
NAMES = tuple(f"{name}{season}" for season in ("", "-winter") for name in PICTURES)
LONG = {"casino-wheel": 32}  # a whole turn of the wheel; every other loop is FRAMES long
# Drawn again after they were published. Discord keeps the copy it fetched for a link, so each is written under a
# new name and the old file stays for old messages. The bot holds the same list (ttbot/room_art_rules.py REDRAWN).
REDRAWN = ("casino-down", "casino-flip", "casino-flip-win", "casino-lottery", "casino-slots", "casino-wheel",
           "gift-big", "gift-huge", "gift-small", "grind-fire", "quiz-host", "shop-broke")


def file_name(name):
    """What `name` is published as, without the .gif."""
    base = name.removesuffix("-winter")
    return f"{base}-2{name[len(base):]}" if base in REDRAWN else name


def frames_of(name):
    """The frames of `name` at sheet size, and their blow-up."""
    global WINTER
    WINTER = name.endswith("-winter")
    base = name.removesuffix("-winter")
    fn, box, zoom = PICTURES[base]
    try:
        frames = [fn(t) for t in range(LONG.get(base, FRAMES))]
    finally:
        WINTER = False
    return [f.crop(box) for f in frames] if box else frames, zoom


def write(path, name):
    """One looping GIF on one shared palette."""
    frames, zoom = frames_of(name)
    w, h = frames[0].size
    pal = Image.new("RGB", (w, h * len(frames)))
    for i, f in enumerate(frames):
        pal.paste(f, (0, i * h))
    pal = pal.quantize(128, dither=0)
    q = [f.resize((w * zoom, h * zoom), Image.NEAREST).quantize(palette=pal, dither=0) for f in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=MS, loop=0)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or NAMES:
        write(out / f"{file_name(name)}.gif", name)
