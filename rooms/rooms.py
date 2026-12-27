"""Pixel art of the cat's other rooms: the tuna shop, the clan bank and the trivia quiz. Needs numpy and Pillow.

    python rooms.py <outdir> [name ...]      writes <name>.gif (NAMES lists them)

The cat, the sheet and the palette are the fishing window's (../fishing/scenes.py). `shop` and the `bank-<level>` scenes
are 192x80 blown up five times; the `quiz-<mood>` portraits are 60x60 blown up four times, for Discord's small corner
picture. The bot names the files (tt-CAT-bot: features/economy/room_pictures.py and features/trivia/trivia_rules.py).
A published file is never redrawn under the same name: Discord keeps the copy it fetched for a link.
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
BANK_LEVELS = ("empty", "low", "half", "high", "full")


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
}


def word(d, text, x, y, c, shadow):
    for i, letter in enumerate(text):
        for row, bits in enumerate(LETTERS[letter]):
            for col, bit in enumerate(bits):
                if bit == "1":
                    px, py = x + i * 7 + col, y + row
                    d.point((px + 1, py + 1), fill=rgb(shadow))
                    d.point((px, py), fill=rgb(c))


def paw(L, x, y):
    L.e(x - 5, y - 3, x + 5, y + 3, C["mask"])
    L.r(x - 3, y - 3, x + 3, y - 3, C["mask2"])
    L.px([(x - 2, y + 2), (x + 2, y + 2)], C["line"])


def shop(t):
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
    K, hy = cat(96, 70, "fish", t, tail=0)
    K.onto(im, C["line"])
    whiskers(im, 96, hy, "fish")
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
    tap = t in (2, 3)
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
    # paws on the counter: the left one taps the bell
    F = Layer()
    if tap:  # the arm reaching over
        F.l([(86, 57), (78, 49), (70, 46)], C["mask"], 5)
    paw(F, 68 if tap else 82, 46 if tap else 58)
    paw(F, 110, 58)
    F.onto(im, INK)
    if t in (3, 4):
        d = ImageDraw.Draw(im)
        for a, b in (((58, 47), (54, 44)), ((76, 47), (80, 44)), ((57, 53), (52, 53))):
            d.line([a, b], fill=rgb("fff3b0"))
    return im


def zed(d, x, y, s, c):
    for dx, dy, col in ((1, 1, INK), (0, 0, c)):
        d.line([(x + dx, y + dy), (x + s + dx, y + dy)], fill=rgb(col))
        d.line([(x + s + dx, y + dy), (x + dx, y + s + dy)], fill=rgb(col))
        d.line([(x + dx, y + s + dy), (x + s + dx, y + s + dy)], fill=rgb(col))


def sleeping_cat(im, x, base, t):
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
        zed(d, int(hx - 24 - step * 1.5), int(base - 23 - step * 1.6), 2 + int(step // 3), "e8f4ff")


def pile(d, cx, floor, rows):
    """Cans stacked in rows (widest first), centred on `cx`; returns the top of the stack and the cans' corners."""
    corners = []
    for r, n in enumerate(rows):
        x0 = cx - n * 10 // 2
        y = floor - 7 * (r + 1)
        for i in range(n):
            can(d, x0 + i * 10, y, LABELS[(i + r * 3) % len(LABELS)])
            corners.append((x0 + i * 10, y))
    return floor - 7 * len(rows), corners


def bank(level, t):
    im = Image.new("RGB", (W, H))
    im = bands(im, ["2a3248", "333d56", "3c4762", "354058"], 0, 66, 0.7)
    d = ImageDraw.Draw(im)
    for row, y in enumerate(range(0, 66, 11)):  # stone blocks
        d.line([(0, y), (W, y)], fill=rgb("222a3c"))
        for x in range((row % 2) * 12, W, 24):
            d.line([(x, y), (x, y + 11)], fill=rgb("222a3c"))
    d.rectangle((0, 66, W, H), fill=rgb("5a4a42"))
    d.line([(0, 66), (W, 66)], fill=rgb("8a7464"))
    for x in range(-20, W, 28):
        d.line([(x + 20, 67), (x, H)], fill=rgb("44362f"))
    a = np.asarray(im).astype(int)  # a lamp over the pile
    ys, xs = np.mgrid[0:H, 0:W]
    m = (np.abs(xs - 112) < 14 + ys * 0.55) & (BAYER[ys % 4, xs % 4] < 0.45)
    a[m] += (30, 24, 8)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # the round door, swung open
    D = Layer()
    D.e(0, 6, 54, 74, "5c6b7c")
    D.e(3, 10, 51, 70, "8a9aac")
    D.e(8, 16, 46, 64, "6e7e90")
    for x, y in ((27, 13), (27, 67), (6, 40), (48, 40), (12, 21), (42, 21), (12, 59), (42, 59)):
        D.r(x - 1, y - 1, x + 1, y + 1, "c4d0dc")
    D.e(15, 28, 39, 52, "3a4654")
    D.e(18, 31, 36, 49, "6e7e90")
    for a_, b_ in (((27, 26), (27, 54)), ((13, 40), (41, 40)), ((17, 30), (37, 50)), ((37, 30), (17, 50))):
        D.l([a_, b_], "d8a840", 2)
    D.e(23, 36, 31, 44, "f2c14e")
    D.onto(im, "141a26")
    d = ImageDraw.Draw(im)
    d.arc((5, 12, 49, 68), 150, 230, fill=rgb("cfdcea"), width=2)
    cx, floor = 122, 77
    if level == "empty":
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
        can(d, 66, 68, "7d8a96", "3a4654")  # one, open and empty
        d.line([(67, 66), (72, 63)], fill=rgb("e8f0f4"))
        sleeping_cat(im, cx, floor - 5, t)
        return im
    rows = {"low": (8, 7), "half": (10, 9, 8, 7), "high": (10, 9, 8, 7, 6), "full": (11, 10, 9, 8, 7, 6)}[level]
    corners = []
    if level in ("high", "full"):  # stacks against the wall
        for x, n in ((58, 3 if level == "high" else 6), (178, 4 if level == "high" else 8), (68, 2), (169, 2)):
            for r in range(n):
                can(d, x, floor - 7 * (r + 1), LABELS[(r + x) % len(LABELS)])
                corners.append((x, floor - 7 * (r + 1)))
    top, more = pile(d, cx, floor, rows)
    corners += more
    loose = {"low": (62, 170), "half": (60, 176), "high": (48, 160), "full": (46, 160, 36)}[level]
    for i, x in enumerate(loose):
        can(d, x, floor - 6 + i % 2, LABELS[i + 1])
        corners.append((x, floor - 6))
    sleeping_cat(im, cx, top + 1, t)
    d = ImageDraw.Draw(im)
    glints = {"low": 1, "half": 1, "high": 2, "full": 5}[level]
    for i in range(glints):
        x, y = corners[(i * 13 + t // 2 * 7) % len(corners)]
        if (t + i) % 2 == 0:
            sparkle(d, x + 2, y + 1, "fff3b0", 2)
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
    desk(im, "2a5a8a", "f2c14e", ("fff3b0", "7a9ac0"), t)
    F = Layer()
    paw(F, 82, 61)
    paw(F, 110, 61)
    F.onto(im, INK)
    Q = Layer()  # a question mark beside its head
    y = 22 + [0, 0, 1, 2, 2, 2, 1, 0][t % 8]
    Q.l([(116, y + 2), (118, y), (121, y), (123, y + 2), (123, y + 4), (120, y + 7), (120, y + 9)], "ffd23f", 2)
    Q.r(119, y + 12, 121, y + 14, "ffd23f")
    Q.onto(im, INK)
    return im


def right(t):
    im = stage(["1f6a54", "27826a", "2f9a7a", "27826a"], (60, 50, 10))
    hop = [0, 1, 2, 1, 0, 1, 2, 1][t % 8]
    K, hy = cat(96, 72 - hop, "fish", t, tail=0, face="happy")
    K.onto(im, C["line"])
    whiskers(im, 96, hy, "fish")
    tie(im, hy)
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


SHEETS = {"shop": shop, **{f"bank-{level}": (lambda t, level=level: bank(level, t)) for level in BANK_LEVELS}}
PORTRAITS = {"quiz-host": host, "quiz-right": right, "quiz-wrong": wrong}
NAMES = tuple(SHEETS) + tuple(PORTRAITS)


def write(path, name):
    """One looping GIF on one shared palette."""
    if name in PORTRAITS:
        frames = [PORTRAITS[name](t).crop(BOX) for t in range(FRAMES)]
        zoom = QUIZ_ZOOM
    else:
        frames = [SHEETS[name](t) for t in range(FRAMES)]
        zoom = ZOOM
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
        write(out / f"{name}.gif", name)
