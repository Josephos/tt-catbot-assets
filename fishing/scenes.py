"""Pixel art of the bot's fishing window. Needs numpy and Pillow.

    python scenes.py <outdir> [spot ...]      writes <spot>-<mode>.gif and <spot>-<mode>-<catch>.gif

Four spots (SCENES), each by day (mode "fish") and cursed ("fosh"): one idle picture, shown while the cat waits, and
one per size of catch (CATCHES), shown after a cast. The bot names the file from the spot, the mode and the number
caught (tt-CAT-bot: ttbot/features/economy/fish_window_rules.py); how to add a spot: tt-CAT-bot docs/FISHING_SPOTS.md.

Everything is drawn at 192x80 and blown up five times, so every pixel stays square. A published file is never
redrawn under the same name: Discord keeps the copy it fetched for a link.
"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

W, H, ZOOM, FRAMES, MS = 192, 80, 5, 8, 160
CATCHES = ("none", "small", "big", "huge")  # nothing, 1-14, 15-39, 40 and more (the bot's CATCH_SIZES)
CATCH_FRAMES, CATCH_MS, LANDED = 16, 130, 5  # a catch is hauled out in LANDED frames, then dangles
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def bands(im, colours, y0, y1, dither=0.9):
    """A sky or a depth: flat colours top to bottom, their edges dithered."""
    a, n = np.asarray(im).copy(), len(colours)
    cols = np.array([rgb(c) for c in colours])
    ys, xs = np.mgrid[y0:y1, 0:W]
    pos = (ys - y0) / max(y1 - y0, 1) * n - 0.5 + (BAYER[ys % 4, xs % 4] - 0.5) * dither
    a[y0:y1, :, :3] = cols[np.clip(np.round(pos), 0, n - 1).astype(int)]
    return Image.fromarray(a)


class Layer:
    """A sprite sheet the size of the scene, with a dark outline round what was drawn."""

    def __init__(self):
        self.im = Image.new("RGBA", (W, H))
        self.d = ImageDraw.Draw(self.im)

    def e(self, x0, y0, x1, y1, c): self.d.ellipse((x0, y0, x1, y1), fill=rgb(c) + (255,))
    def r(self, x0, y0, x1, y1, c): self.d.rectangle((x0, y0, x1, y1), fill=rgb(c) + (255,))
    def p(self, pts, c): self.d.polygon(pts, fill=rgb(c) + (255,))
    def l(self, pts, c, w=1): self.d.line(pts, fill=rgb(c) + (255,), width=w)
    def px(self, pts, c):
        for x, y in pts:
            self.d.point((x, y), fill=rgb(c) + (255,))

    def onto(self, base, outline=None):
        if outline:
            a = np.asarray(self.im)[..., 3] > 0
            g = np.zeros_like(a)
            g[1:] |= a[:-1]; g[:-1] |= a[1:]; g[:, 1:] |= a[:, :-1]; g[:, :-1] |= a[:, 1:]
            o = np.zeros((H, W, 4), np.uint8)
            o[g & ~a] = rgb(outline) + (255,)
            base.paste(Image.fromarray(o), (0, 0), Image.fromarray(o))
        base.paste(self.im, (0, 0), self.im)


FUR = {
    "fish": dict(fur="f3e6cf", shade="d9c3a0", mask="5b3a2e", mask2="7a5140", inner="b98a7a", eye="4f9be8", eye2="1d3f7a",
                 white="ffffff", nose="2c1a16", cheek="eaa58f", line="2a1a1c"),
    "fosh": dict(fur="6f5f94", shade="50427a", mask="251b40", mask2="372a5c", inner="7d3f78", eye="b6ff4a", eye2="3c7a12",
                 white="f4ffd0", nose="120a22", cheek="a04a9a", line="0d0818"),
}


def cat(x, y, mode, t, *, hat=None, body=True, look=1, tail=1, helmet=False, face=None):
    """The clan's Siamese, sitting. (x, y) is the middle of its seat. Returns the layer and where its paw holds the rod."""
    c, L = FUR[mode], Layer()
    bob = 1 if t % 8 in (4, 5, 6, 7) else 0
    if face == "sad":
        bob = 2
    elif face in ("happy", "wow"):
        bob = 1 if t % 4 in (2, 3) else 0
    if tail and face == "sad":  # hangs down
        side = -1 if look > 0 else 1
        pts = [(x + side * 13, y - 4), (x + side * 20, y - 2), (x + side * 24, y + 1), (x + side * 29, y)]
        L.l(pts, c["mask"], 4)
    elif tail:
        s = [0, 1, 2, 2, 1, 0, -1, -1][t % 8]
        side = -1 if look > 0 else 1
        bx = x + side * 13
        pts = [(bx, y - 4), (bx + side * 6, y - 5), (bx + side * 10, y - 10), (bx + side * (11 + s), y - 17)]
        L.l(pts, c["mask"], 4)
        L.e(pts[-1][0] - 2, pts[-1][1] - 2, pts[-1][0] + 2, pts[-1][1] + 2, c["mask"])
        L.l([(px + 1, py) for px, py in pts[1:3]], c["mask2"])
    if body:
        L.e(x - 14, y - 24, x + 14, y, c["fur"])
        L.r(x - 13, y - 9, x + 13, y - 1, c["fur"])
        L.e(x - 14, y - 12, x - 5, y, c["shade"]); L.e(x + 5, y - 12, x + 14, y, c["shade"])
        L.e(x - 12, y - 13, x - 5, y - 1, c["fur"]); L.e(x + 5, y - 13, x + 12, y - 1, c["fur"])
        for px in (x - 11, x + 3):
            L.r(px, y - 3, px + 8, y, c["mask"]); L.px([(px + 3, y), (px + 6, y)], c["line"])
            L.r(px + 1, y - 3, px + 7, y - 3, c["mask2"])
    hy = y - 33 + bob
    # ears
    for s in (-1, 1):
        if face == "sad":  # ears down to the sides
            L.p([(x + s * 17, hy - 7), (x + s * 29, hy - 1), (x + s * 14, hy + 3)], c["mask"])
            L.p([(x + s * 18, hy - 4), (x + s * 24, hy - 1), (x + s * 17, hy)], c["inner"])
            continue
        L.p([(x + s * 18, hy - 1), (x + s * 17, hy - 17), (x + s * 6, hy - 9)], c["mask"])
        L.p([(x + s * 16, hy - 5), (x + s * 15, hy - 13), (x + s * 9, hy - 8)], c["inner"])
    L.e(x - 20, hy - 12, x + 20, hy + 13, c["fur"])
    L.d.chord((x - 20, hy - 12, x + 20, hy + 13), 35, 145, fill=rgb(c["shade"]) + (255,))
    L.d.chord((x - 19, hy - 12, x + 19, hy + 11), 25, 155, fill=rgb(c["fur"]) + (255,))
    # the dark mask, soft at its edge
    L.e(x - 10, hy - 4, x + 10, hy + 11, c["mask2"])
    L.e(x - 8, hy - 2, x + 8, hy + 10, c["mask"])
    L.p([(x - 3, hy - 3), (x + 3, hy - 3), (x, hy - 9)], c["mask2"])
    # eyes
    blink = t % 8 == 6
    for s in (-1, 1):
        ex = x + s * 10
        if face == "happy":  # eyes shut with joy
            L.e(ex - 6, hy - 4, ex + 5, hy + 6, c["mask"])
            L.l([(ex - 5, hy + 3), (ex - 2, hy - 1), (ex + 1, hy - 1), (ex + 4, hy + 3)], c["fur"] if mode == "fish" else c["eye"], 2)
        elif face == "wow":
            L.e(ex - 6, hy - 6, ex + 5, hy + 6, c["line"])
            L.e(ex - 5, hy - 5, ex + 4, hy + 5, c["eye"])
            L.e(ex - 3, hy - 3, ex + 2, hy + 3, c["eye2"])
            L.r(ex - 3, hy - 3, ex - 1, hy - 1, c["white"])
            L.px([(ex + 2, hy + 2), (ex + 3, hy + 1) if t % 4 < 2 else (ex + 1, hy + 3)], c["white"])
        elif face == "sad":
            L.e(ex - 5, hy - 4, ex + 4, hy + 5, c["line"])
            L.e(ex - 4, hy - 3, ex + 3, hy + 4, c["eye"])
            L.r(ex - 2, hy + 1, ex + 1, hy + 3, c["eye2"])
            L.r(ex - 2, hy + 1, ex - 2, hy + 1, c["white"])
            L.d.polygon([(ex - 6, hy - 5), (ex + 5, hy - 5), (ex + 5, hy - 1 + (s < 0) * -2), (ex - 6, hy - 1 + (s > 0) * -2)], fill=rgb(c["mask2"]) + (255,))
            L.l([(ex - 5, hy - 1 + (s > 0) * -2), (ex + 4, hy - 1 + (s < 0) * -2)], c["line"])
        elif blink:
            L.r(ex - 4, hy + 2, ex + 3, hy + 2, c["line"])
        else:
            L.e(ex - 5, hy - 4, ex + 4, hy + 5, c["line"])
            L.e(ex - 4, hy - 3, ex + 3, hy + 4, c["eye"])
            L.r(ex - 2 + look, hy - 1, ex + look, hy + 2, c["eye2"])
            L.r(ex - 3, hy - 2, ex - 2, hy - 1, c["white"])
            L.px([(ex + 1, hy + 3)], c["white"])
    L.r(x - 1, hy + 4, x + 1, hy + 4, c["cheek"]); L.px([(x, hy + 5)], c["cheek"])
    L.px([(x - 3, hy + 7), (x - 2, hy + 8), (x - 1, hy + 8), (x, hy + 7), (x + 1, hy + 8), (x + 2, hy + 8), (x + 3, hy + 7)], c["shade"])
    if face == "wow":
        L.e(x - 3, hy + 6, x + 3, hy + 11, c["line"]); L.r(x - 1, hy + 9, x + 1, hy + 10, c["cheek"])
    elif face == "happy":
        L.d.chord((x - 4, hy + 4, x + 4, hy + 11), 0, 180, fill=rgb(c["line"]) + (255,)); L.r(x - 1, hy + 9, x + 1, hy + 10, c["cheek"])
    elif face == "sad":
        L.r(x - 4, hy + 7, x + 4, hy + 10, c["mask"]); L.l([(x - 4, hy + 10), (x - 2, hy + 8), (x + 2, hy + 8), (x + 4, hy + 10)], c["shade"])
        L.p([(x + 19, hy - 6), (x + 16, hy - 1 + t % 8 // 3), (x + 22, hy - 1 + t % 8 // 3)], "8fd4f0" if mode == "fish" else "8dff3a")
        L.e(x + 16, hy - 3 + t % 8 // 3, x + 22, hy + 2 + t % 8 // 3, "8fd4f0" if mode == "fish" else "8dff3a")
    L.r(x - 17, hy + 6, x - 15, hy + 7, c["cheek"]); L.r(x + 15, hy + 6, x + 17, hy + 7, c["cheek"])
    if mode == "fosh":
        L.px([(x - 4, hy + 9), (x + 4, hy + 9), (x - 4, hy + 10), (x + 4, hy + 10)], c["white"])  # fangs
    if hat == "souwester":
        a, b, d = (("ffd23f", "e0a52a", "b57a1c") if mode == "fish" else ("4d7a3a", "365c2c", "213d1f"))
        L.d.chord((x - 14, hy - 21, x + 14, hy + 1), 180, 360, fill=rgb(a) + (255,))
        L.p([(x - 23, hy - 5), (x - 15, hy - 11), (x + 15, hy - 11), (x + 23, hy - 5)], b)
        L.r(x - 14, hy - 12, x + 14, hy - 11, d)
        L.r(x - 8, hy - 17, x - 5, hy - 15, "fff0a8" if mode == "fish" else "7fae5a")
    if hat == "straw":
        a, b, d = (("e9c46a", "cfa04a", "c8452f") if mode == "fish" else ("8a7a5a", "6a5b42", "57306b"))
        L.e(x - 24, hy - 11, x + 24, hy - 4, b); L.e(x - 23, hy - 12, x + 23, hy - 6, a)
        L.e(x - 12, hy - 21, x + 12, hy - 7, a); L.r(x - 12, hy - 13, x + 12, hy - 10, d)
        L.px([(x + i, hy - 11 + (i // 5) % 2) for i in range(-20, -12, 3)] + [(x + i, hy - 11) for i in range(14, 21, 3)], b)
        L.px([(x - 5, hy - 18), (x - 1, hy - 17), (x + 4, hy - 18), (x + 8, hy - 16)], b)
    if hat == "scarf":
        a, b = ("d8432f", "a82a22") if mode == "fish" else ("8fd43a", "5a9a22")
        L.r(x - 12, hy + 12, x + 12, hy + 15, a); L.r(x - 12, hy + 15, x + 12, hy + 15, b)
        L.r(x - 9, hy + 15, x - 5, hy + 23, a); L.r(x - 9, hy + 22, x - 5, hy + 23, b)
    return L, hy


def whiskers(im, x, hy, mode):
    d, c = ImageDraw.Draw(im), rgb("fffaf0" if mode == "fish" else "b6a4e0")
    for s in (-1, 1):
        d.line([(x + s * 14, hy + 8), (x + s * 24, hy + 6)], fill=c); d.line([(x + s * 14, hy + 10), (x + s * 23, hy + 11)], fill=c)


def rod(im, hand, tip, water, t, mode, *, sink=False):
    """The rod, its line and the float (or, for fosh, what is on the hook)."""
    d = ImageDraw.Draw(im)
    dark, wood = ("3b2417", "a86b3c") if mode == "fish" else ("120a1e", "6a4a86")
    d.line([hand, tip], fill=rgb(dark), width=3); d.line([hand, tip], fill=rgb(wood), width=1)
    bob = [0, 0, 1, 1, 1, 0, 0, -1][t % 8]
    fx, fy = water[0], water[1] + bob
    d.line([tip, (tip[0] + 2, (tip[1] + fy) // 2), (fx, fy - 3)], fill=rgb("eef4f6" if mode == "fish" else "9aa884"))
    if not sink:
        d.rectangle((fx - 1, fy - 3, fx + 1, fy - 2), fill=rgb("ffffff")); d.rectangle((fx - 1, fy - 1, fx + 1, fy), fill=rgb("e23b2e" if mode == "fish" else "8dff3a"))
        d.point((fx, fy - 4), fill=rgb("2a1a1c"))
    return fx, fy


def ripples(im, fx, y, t, c):
    d, w = ImageDraw.Draw(im), 4 + (t % 8)
    d.line([(fx - w, y + 1), (fx - w + 3, y + 1)], fill=rgb(c)); d.line([(fx + w - 3, y + 1), (fx + w, y + 1)], fill=rgb(c))


def face_at(catch, t):
    """The cat's face at frame `t` of a catch picture (None: the idle one, or still watching the line)."""
    if catch is None:
        return None
    if t < LANDED:
        return "wow" if catch in ("big", "huge") else None
    return {"none": "sad", "small": "happy", "big": "happy", "huge": "wow"}[catch]


# The length of the catch on the 192x80 sheet and the angle it hangs at (90 = head straight up).
SIZES = {"small": (18, 90), "big": (36, 68), "huge": (66, 24)}
TUNA = {  # back, side, belly, fins
    "small": ("2a5a8a", "6fb0d8", "e8f4f8", "3a78a8"),
    "big": ("1c3a66", "3f7ab8", "dce8f0", "f2b630"),
    "huge": ("b8731c", "f2b630", "ffefb0", "e0572a"),
}


def tuna(length, colours, angle, flip):
    """A tuna `length` pixels long, nose at `angle` degrees up from the right. Returns the sprite and its nose."""
    back, side, belly, fin = colours
    n = length
    S = 2 * n
    im = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(im)
    cx, cy, a, b = S // 2, S // 2, n * 0.42, n * 0.20
    wag = flip * max(1, n // 24)

    def poly(pts, c): d.polygon([(cx + x * n, cy + y * n) for x, y in pts], fill=rgb(c) + (255,))

    tw = wag / n
    poly([(-0.36, -0.03), (-0.56, -0.22 + tw), (-0.49, 0.0 + tw), (-0.56, 0.22 + tw), (-0.36, 0.03)], fin)
    poly([(-0.08, -0.16), (-0.02, -0.31), (0.14, -0.17)], fin)
    poly([(-0.08, 0.16), (-0.02, 0.28), (0.10, 0.17)], fin)
    d.ellipse((cx - a, cy - b, cx + a, cy + b), fill=rgb(side) + (255,))
    d.chord((cx - a, cy - b, cx + a, cy + b), 180, 360, fill=rgb(back) + (255,))
    d.chord((cx - a, cy - b * 0.55, cx + a, cy + b * 0.55), 180, 360, fill=rgb(side) + (255,))
    d.chord((cx - a, cy - b, cx + a, cy + b), 20, 160, fill=rgb(belly) + (255,))
    if n >= 30:
        for i in range(4):  # the little yellow finlets
            x = -0.20 - i * 0.055
            poly([(x, -0.13 + i * 0.022), (x - 0.035, -0.19 + i * 0.022), (x - 0.035, -0.12 + i * 0.022)], "ffd23f")
            poly([(x, 0.13 - i * 0.022), (x - 0.035, 0.19 - i * 0.022), (x - 0.035, 0.12 - i * 0.022)], "ffd23f")
        poly([(0.04, 0.02), (-0.12, 0.13), (0.08, 0.09)], fin)
        d.arc((cx + n * 0.10, cy - b * 0.8, cx + n * 0.26, cy + b * 0.8), 110, 250, fill=rgb(back) + (255,))
    r = max(1, n // 18)
    ex, ey = cx + n * 0.29, cy - n * 0.05
    if r > 1:
        d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=(255, 255, 255, 255))
        d.rectangle((ex, ey - r // 2, ex + r // 2, ey + r // 2), fill=rgb("14121a") + (255,))
    else:
        d.point((ex, ey), fill=rgb("14121a") + (255,))
    d.line([(cx + n * 0.41, cy + n * 0.03), (cx + n * 0.33, cy + n * 0.06)], fill=rgb(back) + (255,))
    return turned(im, angle, n)


def skeleton(length, angle, flip):
    """A fosh catch: the bones of a fish `length` pixels long, nose at `angle` degrees. Returns sprite and nose."""
    n = length
    S = 2 * n
    im = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(im)
    cx, cy, bone = S // 2, S // 2, rgb("e8ecd0") + (255,)
    w = max(1, n // 24)
    wag = flip * max(1, n // 24)

    def pt(x, y): return (cx + x * n, cy + y * n)

    d.polygon([pt(0.14, -0.17), pt(0.34, -0.15), pt(0.45, -0.02), pt(0.34, 0.08), pt(0.45, 0.09), pt(0.30, 0.18), pt(0.14, 0.17), pt(0.08, 0.0)], fill=bone)
    d.line([pt(-0.42, wag / n), pt(0.12, 0)], fill=bone, width=w)
    for x, h in ((0.02, 0.19), (-0.10, 0.17), (-0.21, 0.14), (-0.30, 0.10)):
        d.line([pt(x - 0.04, -h), pt(x + 0.02, 0), pt(x - 0.04, h)], fill=bone, width=w)
    d.polygon([pt(-0.38, wag / n), pt(-0.54, -0.18 + wag / n), pt(-0.49, wag / n), pt(-0.54, 0.18 + wag / n)], fill=bone)
    r = max(1, n // 16)
    ex, ey = cx + n * 0.27, cy - n * 0.05
    d.ellipse((ex - r - 1, ey - r - 1, ex + r + 1, ey + r + 1), fill=rgb("14121a") + (255,))
    d.ellipse((ex - r + 1, ey - r + 1, ex + r - 1, ey + r - 1), fill=rgb("8dff3a") + (255,))
    return turned(im, angle, n)


def boot(mode, angle):
    """What an empty hook brings up: an old boot."""
    leather, dark, sole = ("7a5230", "55361e", "2e2018") if mode == "fish" else ("4a4660", "343048", "1c1a2a")
    im = Image.new("RGBA", (40, 40)); d = ImageDraw.Draw(im)
    d.rectangle((15, 10, 23, 25), fill=rgb(leather) + (255,))
    d.polygon([(15, 22), (23, 21), (31, 25), (32, 30), (15, 30)], fill=rgb(leather) + (255,))
    d.rectangle((14, 9, 24, 12), fill=rgb(dark) + (255,)); d.rectangle((14, 30, 32, 32), fill=rgb(sole) + (255,))
    for y in (15, 18, 21):
        d.line([(19, y), (23, y - 1)], fill=rgb("e8d8b0") + (255,))
    d.rectangle((26, 27, 28, 28), fill=rgb("14121a") + (255,))  # the hole
    im = im.rotate(angle, Image.NEAREST, center=(19, 10))
    return im, (19, 10)


def turned(im, angle, n):
    """`im` (nose to the right, centred) rotated to `angle`, with where the nose ends up."""
    c = im.width // 2
    rad = math.radians(angle)
    nose = (c + math.cos(rad) * n * 0.42, c - math.sin(rad) * n * 0.42)
    return im.rotate(angle, Image.NEAREST), nose


def stamp(im, sprite, at, outline):
    """Pastes `sprite` with its top left corner at `at`, with a dark outline."""
    x, y = int(round(at[0])), int(round(at[1]))
    a = np.asarray(sprite)[..., 3] > 0
    a = np.pad(a, 1)
    g = np.zeros_like(a)
    g[1:] |= a[:-1]; g[:-1] |= a[1:]; g[:, 1:] |= a[:, :-1]; g[:, :-1] |= a[:, 1:]
    o = Image.fromarray((g & ~a).astype(np.uint8) * 255)
    dark = Image.new("RGB", o.size, rgb(outline))
    im.paste(dark, (x - 1, y - 1), o)
    im.paste(sprite, (x, y), sprite)


def can(d, x, y, mode):
    """A tuna can, 7x6."""
    body, lid, label = ("b8c4cc", "e8f0f4", "3f7ab8") if mode == "fish" else ("6a6684", "b8c49a", "3aa012")
    d.rectangle((x - 3, y - 2, x + 3, y + 3), fill=rgb(body)); d.line([(x - 2, y - 3), (x + 2, y - 3)], fill=rgb(lid))
    d.line([(x - 3, y - 2), (x + 3, y - 2)], fill=rgb(lid)); d.rectangle((x - 3, y, x + 3, y + 1), fill=rgb(label))
    d.line([(x - 2, y + 4), (x + 2, y + 4)], fill=rgb("2a1a1c"))


def sparkle(d, x, y, c, r):
    d.line([(x - r, y), (x + r, y)], fill=rgb(c)); d.line([(x, y - r), (x, y + r)], fill=rgb(c))


def haul(im, hand, tip, water, t, mode, catch, under):
    """Frame `t` of a catch: the rod bends, the catch comes out of the water at `water` and dangles from the tip.
    `under`: the scene is under water, so the catch is pulled in with bubbles instead of a splash."""
    d = ImageDraw.Draw(im)
    dark, wood = ("3b2417", "a86b3c") if mode == "fish" else ("120a1e", "6a4a86")
    bend = {"none": 1, "small": 4, "big": 8, "huge": 11}[catch]
    k = min(t / LANDED, 1.0)
    end = (tip[0] + bend // 2, tip[1] + bend + (1 if t % 4 < 2 and t >= LANDED else 0))
    mid = ((hand[0] + tip[0]) // 2 + 1, (hand[1] + tip[1]) // 2 - 2)
    d.line([hand, mid, end], fill=rgb(dark), width=3, joint="curve"); d.line([hand, mid, end], fill=rgb(wood), width=1)

    swing = [0, 1, 2, 1, 0, -1, -2, -1][t % 8] * (1 if t >= LANDED else 0)
    flip = 1 if t % 4 < 2 else -1
    if catch == "none":
        sprite, nose = boot(mode, swing * 4)
    else:
        length, angle = SIZES[catch]
        angle += swing * 3
        sprite, nose = (tuna(length, TUNA[catch], angle, flip) if mode == "fish" else skeleton(length, angle, flip))
    drop = {"none": 8, "small": 9, "big": 7, "huge": 3}[catch]
    hang = (min(end[0] + swing + (34 if catch == "huge" else 2), W - 10), end[1] + drop)
    ease = 1 - (1 - k) ** 2
    hx = water[0] + (hang[0] - water[0]) * ease
    hy = water[1] + 6 + (hang[1] - water[1] - 6) * ease - math.sin(math.pi * ease) * 6
    d.line([end, (int(round(hx)), int(round(hy)))], fill=rgb("eef4f6" if mode == "fish" else "9aa884"))
    stamp(im, sprite, (hx - nose[0], hy - nose[1]), "2a1a1c" if mode == "fish" else "07050f")

    d = ImageDraw.Draw(im)
    n = {"none": 1, "small": 2, "big": 3, "huge": 5}[catch]
    spray = "e8f8fc" if mode == "fish" else "8dff3a"
    wx, wy = water
    if under:
        for i in range(n * 3):
            x = wx - 14 + (i * 23) % 30 + (1 if (t + i) % 4 < 2 else 0)
            y = wy - ((i * 17 + t * 5) % 44)
            r = 1 + i % 3 // 2
            d.ellipse((x - r, y - r, x + r, y + r), outline=rgb(spray))
    elif t < LANDED + 4:  # the splash
        u = (t + 1) / (LANDED + 4)
        for i in range(n * 6):
            side, v = (-1 if i % 2 else 1), 0.4 + (i * 7 % 10) / 10
            x = int(wx + side * u * (6 + i % 5 * n * 2) * v)
            y = int(wy - math.sin(math.pi * u) * (5 + n * 4) * v)
            d.rectangle((x, y, x + (i % 3 == 0), y + 1), fill=rgb(spray))
        d.line([(wx - 4 - 2 * n, wy + 1), (wx + 4 + 2 * n, wy + 1)], fill=rgb(spray))
    else:
        ripples(im, wx, wy, t, spray)
    d = ImageDraw.Draw(im)
    if t >= LANDED and catch == "none":
        for i in range(2):  # drips
            d.point((int(hx) - 2 + i * 8, int(hy) + 20 + (t * 3 + i * 5) % 10), fill=rgb("8fd4f0" if mode == "fish" else "8ab04a"))
    if t >= LANDED and catch in ("big", "huge"):
        gold = "fff3b0" if mode == "fish" else "d8ff6a"
        for i, (x, y) in enumerate(((tip[0] - 14, 8), (W - 10, 18), (tip[0] + 8, 66), (W - 22, 58), (100, 40))):
            if (t + i * 3) % 6 < 4 and (catch == "huge" or i < 3):
                sparkle(d, x, y, gold, 1 + (t + i) % 3 // 1 if catch == "huge" else 1 + (t + i) % 2)
    if t >= LANDED and catch == "huge":  # it rains cans
        for i, x in enumerate((8, 22, 100, 114, 178, 186)):
            y = (i * 29 + t * 5) % 80 - 4
            if mode == "fish":
                can(d, x, y, mode)
            else:
                can(d, x, y, mode) if i % 2 else d.point([(x, y), (x + 1, y), (x - 1, y + 1), (x + 2, y + 1)], fill=rgb("e8ecd0"))


def sea(im, y0, colours, foam, t, seed=1, gap=7):
    im = bands(im, colours, y0, H, 0.8)
    d, rng = ImageDraw.Draw(im), np.random.default_rng(seed)
    for y in range(y0 + 2, H, 4):
        depth = (y - y0) / (H - y0)
        for _ in range(int(gap)):
            x, n = int(rng.integers(0, W)), int(2 + depth * 7 + rng.integers(0, 4))
            x = (x + int((t % 8) * (0.5 + depth))) % W
            d.line([(x, y), (x + n, y)], fill=rgb(foam[int(rng.integers(0, len(foam)))]))
    return im


def cloud(L, x, y, c, s, k=1.0):
    for dx, dy, r in ((0, 0, 6), (8, -3, 8), (17, 0, 6), (24, 2, 4)):
        L.e(x + dx * k - r * k, y + dy * k - r * k, x + dx * k + r * k, y + dy * k + r * k, c)
    L.d.rectangle((0, y + 4 * k, W, H), fill=(0, 0, 0, 0))
    L.r(x - 6 * k, y + 3 * k, x + 28 * k, y + 4 * k, s)


def fish(L, x, y, c, belly, eye="1a1a22", s=1, k=1.0):
    L.e(x - 7 * k, y - 4 * k, x + 7 * k, y + 4 * k, c); L.p([(x - s * 6 * k, y), (x - s * 12 * k, y - 4 * k), (x - s * 12 * k, y + 4 * k)], c)
    L.e(x - 5 * k, y, x + 5 * k, y + 3 * k, belly); L.px([(int(x + s * 4 * k), int(y - 1))], eye)


def bones(L, x, y, s=1, c="e8ecd0"):
    """A fosh: a fish skeleton with a glowing eye."""
    L.e(x + s * 3 - 4, y - 4, x + s * 3 + 5, y + 4, c); L.r(x + s * 4, y - 2, x + s * 4 + 1, y - 1, "3aa012")
    L.l([(x, y), (x - s * 13, y)], c)
    for i, h in ((3, 4), (6, 3), (9, 2)):
        L.l([(x - s * i, y - h), (x - s * i, y + h)], c)
    L.p([(x - s * 12, y), (x - s * 16, y - 4), (x - s * 16, y + 4)], c)


def moon(L, x, y, r, c="e8503a", c2="b8322e"):
    L.e(x - r, y - r, x + r, y + r, c); L.e(x - r // 2, y - r // 2, x - r // 2 + 4, y - r // 2 + 3, c2); L.e(x + 2, y + 2, x + 6, y + 5, c2); L.px([(x + 4, y - 5), (x - 4, y + 5)], c2)


def stars(im, t, seed, y1, c="d8d0ff"):
    d, rng = ImageDraw.Draw(im), np.random.default_rng(seed)
    for i in range(26):
        x, y = int(rng.integers(0, W)), int(rng.integers(0, y1))
        if (i + t) % 8:
            d.point((x, y), fill=rgb(c if i % 3 else "8a7fc0"))


def pier(mode, t, catch=None):
    day = mode == "fish"
    im = Image.new("RGB", (W, H))
    im = bands(im, ["3a4a8c", "7a5aa0", "d0708a", "f59a6a", "ffc46b", "ffe39a"] if day else ["0c0a22", "151035", "241746", "3a1d52", "552452"], 0, 46)
    if not day: stars(im, t, 3, 34)
    L = Layer()
    if day: L.e(128, 33, 152, 57, "fff3c0")
    else: moon(L, 140, 20, 11)
    L.onto(im)
    C = Layer(); cloud(C, 92, 14, "ffb59a" if day else "2e2050", "e88a8a" if day else "20163e"); C.onto(im)
    C = Layer(); cloud(C, 160, 26, "ffd0a0" if day else "33225a", "f0a080" if day else "241746", 0.7); C.onto(im)
    # far shore and its lighthouse
    S = Layer(); far = "5a5590" if day else "120d2c"
    S.p([(150, 46), (160, 41), (172, 39), (184, 41), (191, 40), (191, 46)], far)
    S.p([(171, 40), (173, 22), (178, 22), (180, 40)], "f4e6d8" if day else "3a2d5c"); S.r(172, 28, 179, 31, "d8432f" if day else "5a2a5a")
    S.r(172, 34, 179, 36, "d8432f" if day else "5a2a5a"); S.r(173, 18, 178, 22, "ffe58a" if (day or t % 4 < 2) else "4a3c20"); S.p([(172, 18), (179, 18), (175, 14)], "b8322e" if day else "2a1a40")
    S.onto(im)
    im = sea(im, 46, ["f0a06a", "c8788a", "7a62a0", "4a4f94", "35427e"] if day else ["2c1a48", "1f1840", "171438", "10102c", "0a0b22"],
             ["ffdf9a", "ffb98a", "a088c0"] if day else ["4a3a70", "6a2a50", "2e6a3a"], t, 5)
    d = ImageDraw.Draw(im)
    for y in range(47, 60, 2):  # the light on the water
        w = 11 - (y - 47) // 2 + (t + y) % 3
        d.line([(140 - w, y), (140 + w, y)], fill=rgb("fff0b8" if day else "9a3040"))
    # the pier
    P = Layer(); a, b, c_, e_ = ("b07a4a", "8a5a36", "6a4228", "c89560") if day else ("4a3a5c", "382a4a", "261c36", "5c4a72")
    for px in (10, 44, 78):
        P.r(px, 62, px + 5, H - 1, c_); P.r(px, 62, px + 1, H - 1, b)
    P.r(0, 56, 92, 64, a)
    for px in range(0, 92, 11): P.r(px, 57, px, 60, c_)
    P.r(0, 56, 92, 56, e_); P.r(0, 61, 92, 64, b); P.r(0, 64, 92, 64, c_)
    P.r(84, 48, 89, 56, c_); P.r(84, 48, 85, 56, b); P.e(83, 46, 90, 50, a)
    # bucket with the catch
    P.p([(8, 45), (24, 45), (22, 56), (10, 56)], "8fa3b0" if day else "4c4a6a"); P.r(8, 45, 24, 46, "c4d4dc" if day else "6a688a")
    P.onto(im, "2a1a1c" if day else "07050f")
    F = Layer()
    if day:
        for fx, h in ((12, 38), (17, 36), (21, 39)): F.p([(fx - 2, h), (fx + 2, h), (fx, h + 4)], "6fb0d8"); F.r(fx - 1, h + 3, fx + 1, 44, "8cc8e8")
    else:
        for fx, h in ((12, 37), (19, 36)): F.p([(fx - 3, h), (fx + 3, h), (fx, h + 4)], "e8ecd0"); F.r(fx, h, fx, 44, "e8ecd0"); F.r(fx - 2, h + 5, fx + 2, h + 5, "e8ecd0")
    F.onto(im, "2a1a1c" if day else "07050f")
    K, hy = cat(56, 56, mode, t, hat="scarf", face=face_at(catch, t)); K.onto(im, FUR[mode]["line"]); whiskers(im, 56, hy, mode)
    if catch is None:
        fx, fy = rod(im, (66, 49), (108, 22), (122, 62), t, mode); ripples(im, fx, 62, t, "ffe8b0" if day else "5ab03a")
    if catch is not None:
        haul(im, (66, 49), (108, 22), (132, 64), t, mode, catch, False)
    A = Layer(); A.e(62, 46, 70, 52, FUR[mode]["mask"]); A.onto(im, FUR[mode]["line"])
    if catch is not None:
        return im
    if not day:
        B = Layer(); bones(B, 156, 67 - [0, 1, 2, 3, 3, 2, 1, 0][t % 8], 1); B.onto(im, "07050f")
    else:
        B = Layer(); j = [0, 2, 3, 3, 2, 0, 0, 0][t % 8]
        if j: fish(B, 158, 66 - j * 2, "6fb0d8", "d8f0f8"); B.onto(im, "2a1a1c")
    return im


def ocean(mode, t, catch=None):
    day = mode == "fish"
    im = Image.new("RGB", (W, H))
    im = bands(im, ["3f9be0", "5cb2ec", "86cbf4", "b4e2f8", "dcf3f8"] if day else ["0a1220", "101c2c", "182c38", "244440", "38603f"], 0, 44)
    if day:
        L = Layer(); L.e(160, 5, 176, 21, "ffe066"); L.e(162, 7, 172, 17, "fff3b0"); L.onto(im)
        for x, y, k in ((22, 15, 1.1), (118, 11, 0.8), (150, 30, 0.6)):
            C = Layer(); cloud(C, (x + t // 4), y, "ffffff", "cfe8f6", k); C.onto(im)
        d = ImageDraw.Draw(im)
        for x, y in ((99, 9), (106, 16)):  # clear of the cat's hat
            f = 1 if t % 4 < 2 else -1
            d.line([(x - 4, y - f), (x, y + max(f, 0)), (x + 4, y - f)], fill=rgb("33475a"))  # wings up, then down
    else:
        for x, y, k in ((10, 9, 1.5), (70, 6, 1.5), (128, 10, 1.6)):
            C = Layer(); cloud(C, x, y, "1c2630", "121a22", k); C.onto(im)
        if t % 8 in (1, 2):
            L = Layer(); L.l([(158, 12), (152, 22), (157, 23), (150, 36)], "eaffb0", 2); L.onto(im)
    im = sea(im, 42, ["2f86c8", "2874b8", "2262a4", "1c5090", "17407a"] if day else ["1c4038", "163430", "112828", "0c1e22", "08161a"],
             ["8fd4f0", "5cb0de", "e8f8fc"] if day else ["3a7a50", "285a44", "8ac05a"], t, 9)
    # something big behind the boat
    B = Layer()
    if catch is not None:  # nothing may hide the catch
        pass
    elif day:
        up = [0, 0, 1, 1, 1, 1, 0, 0][t % 8]
        B.p([(150, 52), (153, 40 - up), (157, 40 - up), (160, 52)], "2b4a78"); B.p([(155, 42 - up), (142, 32 - up), (140, 37 - up), (150, 42 - up)], "2b4a78")
        B.p([(155, 42 - up), (168, 32 - up), (170, 37 - up), (160, 42 - up)], "2b4a78"); B.l([(144, 36 - up), (152, 41 - up)], "4a72a8"); B.l([(166, 36 - up), (158, 41 - up)], "4a72a8")
        B.onto(im, "12233c"); d = ImageDraw.Draw(im); d.line([(143, 53), (167, 53)], fill=rgb("e8f8fc")); d.line([(147, 55), (163, 55)], fill=rgb("8fd4f0"))
    else:
        for i, (x, h) in enumerate(((146, 24), (164, 15), (180, 21))):
            s = [0, 1, 2, 1, 0, -1, -2, -1][(t + i * 2) % 8]
            B.l([(x, 56), (x + 2, 56 - h // 2), (x + s, 56 - h), (x + s + 4, 54 - h)], "7a3f8c", 5)
            for yy in range(56 - h + 4, 54, 5): B.px([(x + 2, yy), (x + 2, yy + 1)], "d89ae0")
        B.onto(im, "0d0614"); d = ImageDraw.Draw(im)
        for x in (146, 164, 180): d.line([(x - 5, 56), (x + 7, 56)], fill=rgb("8ac05a"))
    by = 66 + [0, 0, 1, 1, 1, 1, 0, 0][t % 8]
    K, hy = cat(72, by - 6, mode, t, hat="souwester", tail=0, face=face_at(catch, t)); K.onto(im, FUR[mode]["line"]); whiskers(im, 72, hy, mode)
    if catch is None:
        fx, fy = rod(im, (86, by - 13), (122, 24), (132, 64), t, mode); ripples(im, fx, 64, t, "e8f8fc" if day else "8ac05a")
    A = Layer(); A.e(81, by - 17, 90, by - 10, FUR[mode]["mask"]); A.onto(im, FUR[mode]["line"])
    b1, b2, b3, b4 = ("c8452f", "9c2f24", "f4e6d0", "7a4a2c") if day else ("3a3348", "282236", "8a7f98", "1c1628")
    G = Layer(); G.p([(34, by - 11), (110, by - 11), (102, by + 7), (42, by + 7)], b1); G.p([(38, by - 2), (107, by - 2), (102, by + 7), (42, by + 7)], b2)
    G.r(33, by - 13, 111, by - 10, b3); G.r(33, by - 10, 111, by - 10, b4)
    if day: G.r(44, by - 7, 60, by - 4, "f4e6d0"); G.px([(46, by - 6), (48, by - 5), (50, by - 6), (52, by - 5), (54, by - 6), (56, by - 5), (58, by - 6)], b1)
    else:
        G.e(47, by - 8, 54, by - 2, "d8dcc0"); G.px([(49, by - 6), (52, by - 6)], b4); G.r(49, by - 2, 52, by - 1, "d8dcc0")
    G.onto(im, "2a1212" if day else "07050f")
    d = ImageDraw.Draw(im)
    body, light, foam = ("2262a4", "5cb0de", "e8f8fc") if day else ("112828", "285a44", "5a9a50")
    for x in range(24, 122):  # the swell in front of the hull, thinning out at both ends
        edge = min(x - 24, 121 - x, 14) / 14
        y = by + 9 - int(round(5 * edge)) + int(round(1.2 * math.sin((x + t * 3) / 4)))
        d.line([(x, y), (x, min(y + 6, H))], fill=rgb(body)); d.point((x, y), fill=rgb(foam))
        if edge == 1: d.point((x, y + 1), fill=rgb(foam))
        if (x + t * 2) % 17 < 6 and edge > 0.5: d.point((x, y + 4), fill=rgb(light))
    if catch is not None:
        haul(im, (86, by - 13), (122, 24), (142, 64), t, mode, catch, False)
        A.onto(im, FUR[mode]["line"])
    return im


def trench(mode, t, catch=None):
    day = mode == "fish"
    im = Image.new("RGB", (W, H))
    im = bands(im, ["2f8fb8", "22709e", "185484", "123e6a", "0d2b50", "081c38", "051228"] if day else ["2a1048", "220d3e", "1a0b34", "130828", "0c061c", "070412"], 0, H, 1.0)
    a = np.asarray(im).astype(int)  # light from the top
    if day:
        ys, xs = np.mgrid[0:H, 0:W]
        for x0, w in ((40, 9), (70, 5), (112, 12)):
            m = (np.abs(xs - (x0 + ys * 0.35 + (1 if t % 8 > 3 else 0))) < w * (1 - ys / 60)) & (BAYER[ys % 4, xs % 4] < 0.55 - ys / 90)
            a[m] += (28, 40, 36)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    R = Layer(); r1, r2 = ("0a2038", "10304e") if day else ("0a0616", "1a0e30")
    R.p([(0, 18), (10, 24), (13, 40), (24, 50), (28, 66), (40, 73), (62, 76), (110, 75), (140, 77), (160, 70), (168, 54), (180, 44), (184, 28), (191, 20), (191, 79), (0, 79)], r1)
    R.p([(0, 30), (6, 34), (9, 48), (18, 58), (22, 72), (0, 79)], r2); R.p([(191, 34), (186, 46), (176, 58), (172, 72), (191, 79)], r2)
    R.onto(im)
    P = Layer()
    for x, h, s in ((30, 16, 0), (35, 11, 3), (150, 13, 2), (156, 18, 5)):
        c = ("2f8f6a" if day else "5a2a6a"); pts = [(x + [0, 1, 1, 0, 0, -1, -1, 0][(t + s + i) % 8], 77 - i * h // 5) for i in range(6)]
        P.l(pts, c, 2)
    for x, y in ((46, 75), (128, 75)):
        c = "e06a7a" if day else "3f7a2a"; P.r(x, y - 5, x + 1, y, c); P.r(x - 3, y - 4, x - 2, y - 2, c); P.r(x - 3, y - 2, x + 4, y - 2, c); P.r(x + 4, y - 5, x + 5, y - 2, c)
    P.onto(im)
    # the anglerfish
    gx, gy = 146, 40 + [0, 0, 1, 1, 2, 1, 1, 0][t % 8]
    ys, xs = np.mgrid[0:H, 0:W]
    lx, ly = gx - 28, gy - 14
    if catch is None:  # the anglerfish keeps out of the way of a catch
        glow = np.asarray(im).astype(int)
        r = np.hypot(xs - lx, ys - ly); rad = 13 + (t % 4 < 2)
        m = r + BAYER[ys % 4, xs % 4] * 6 < rad
        glow[m] += (60, 60, 20) if day else (30, 70, 10); im = Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8))
        G = Layer(); g1, g2, g3 = ("6a4a7c", "4c3460", "8a68a0") if day else ("3c4a34", "28341f", "5c7048")
        G.l([(gx - 4, gy - 11), (gx - 14, gy - 19), (gx - 24, gy - 19), (gx - 28, gy - 15)], g2, 2)
        G.p([(gx + 14, gy), (gx + 27, gy - 9), (gx + 24, gy), (gx + 27, gy + 9)], g2); G.e(gx - 17, gy - 13, gx + 17, gy + 13, g1); G.e(gx - 12, gy - 12, gx + 10, gy - 4, g3); G.e(gx - 10, gy - 9, gx + 14, gy + 10, g1)
        G.p([(gx - 18, gy + 1), (gx - 2, gy + 3), (gx - 4, gy + 9), (gx - 13, gy + 10)], "1a0a18")
        for i in range(4): G.p([(gx - 16 + i * 4, gy + 1), (gx - 13 + i * 4, gy + 1), (gx - 15 + i * 4, gy + 5)], "f4f0d8")
        for i in range(3): G.p([(gx - 13 + i * 4, gy + 10), (gx - 10 + i * 4, gy + 10), (gx - 12 + i * 4, gy + 6)], "f4f0d8")
        G.e(gx - 11, gy - 7, gx - 5, gy - 1, "f8f4d0" if day else "b6ff4a"); G.r(gx - 10, gy - 5, gx - 8, gy - 3, "1a1020"); G.p([(gx + 4, gy + 2), (gx + 11, gy - 1), (gx + 11, gy + 6)], g2)
        G.onto(im, "120818" if day else "050308")
        G = Layer(); G.e(lx - 3, ly - 3, lx + 3, ly + 3, "ffe97a" if day else "8dff3a"); G.r(lx - 1, ly - 2, lx, ly - 1, "ffffff"); G.onto(im, "b89020" if day else "2c6a10")
    # the diver
    cy = 74 + [0, 0, -1, -1, -2, -1, -1, 0][t % 8]
    K, hy = cat(78, cy, mode, t, tail=0, face=face_at(catch, t)); T = Layer(); s1, s2, s3 = ("e0862e", "b8621e", "f0b060") if day else ("4a4660", "343048", "6a6684")
    K.onto(im, FUR[mode]["line"])
    T.r(65, cy - 17, 91, cy - 5, s1); T.r(65, cy - 8, 91, cy - 5, s2); T.r(65, cy - 11, 91, cy - 10, "3a2c28"); T.r(76, cy - 12, 80, cy - 9, "ffd23f" if day else "8ab04a")
    T.onto(im, "2a1a1c" if day else "07050f")
    whiskers(im, 78, hy, mode)
    # the glass helmet over the head
    base = np.asarray(im).astype(int); d2 = np.hypot((xs - 78) / 27, (ys - (hy - 2)) / 21); face = np.hypot((xs - 78) / 23, (ys - hy) / 15)
    base[(d2 < 1) & (face > 1) & (ys < hy + 8) & ~((np.abs(xs - 78) < 21) & (ys > hy - 18)) & (BAYER[ys % 4, xs % 4] < 0.22)] += (26, 34, 36); im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im); box = (51, hy - 23, 105, hy + 19); d.arc((50, hy - 24, 106, hy + 20), 0, 360, fill=rgb("0a1626"))
    d.arc(box, 0, 360, fill=rgb("bfe8f4" if day else "8a7fc0")); d.arc((55, hy - 19, 101, hy + 15), 195, 250, fill=rgb("ffffff"), width=2)
    N = Layer(); N.r(63, hy + 15, 93, hy + 19, "c89a3c" if day else "5a5674"); N.r(63, hy + 15, 93, hy + 16, "f0cc70" if day else "7a7694")
    for x in (67, 77, 87): N.px([(x, hy + 18), (x + 1, hy + 18)], "7a5a1c" if day else "2a2640")
    N.onto(im, "2a1a1c" if day else "07050f")
    d.line([(78, hy - 24), (80, 0)], fill=rgb("c8a060" if day else "6a5a8a"), width=2)
    for i in range(5):
        y, rr = 52 - (i * 12 + t * 60 // 8 % 60) % 60, 1 + i % 2
        bx = 108 + [0, 1, 1, 0, 0, -1, -1, 0][(t + i * 3) % 8]
        if y < 24 or i % 2: d.ellipse((bx - rr, y - rr, bx + rr, y + rr), outline=rgb("cfeef8" if day else "8dff3a"))
    # the line and its hook
    if catch is None:
        fx, fy = rod(im, (94, cy - 12), (112, cy - 24), (118, cy - 6), t, mode, sink=True)
        d = ImageDraw.Draw(im); d.arc((fx - 2, fy - 4, fx + 2, fy + 1), 0, 200, fill=rgb("e0e8ec"))
    else:
        haul(im, (94, cy - 12), (120, cy - 46), (138, 70), t, mode, catch, True)
    A = Layer(); A.e(89, cy - 16, 97, cy - 9, FUR[mode]["mask"]); A.onto(im, FUR[mode]["line"])
    S = Layer()
    if day:
        for i, (x, y) in enumerate(((22, 22), (32, 28), (18, 33))): fish(S, x + (t if i % 2 else t // 2), y, ("ffb03a", "5cd0d8", "ffb03a")[i], "fff0c8", k=0.6)
        S.onto(im, "0a1830")
    else:
        bones(S, 30 + t // 2, 24, 1); bones(S, 24 + t // 3, 38, 1); S.onto(im, "050308")
    return im


def pond(mode, t, catch=None):
    day = mode == "fish"
    im = Image.new("RGB", (W, H))
    im = bands(im, ["7cc8f0", "9ad8f4", "bfe8f4", "e4f6e4"] if day else ["100a26", "181034", "261a40", "343048"], 0, 32)
    if not day: stars(im, t, 8, 22)
    L = Layer()
    if not day: moon(L, 82, 11, 9, "e8e0b0", "c4b884")
    for x, r in ((4, 13), (24, 11), (44, 14), (100, 12), (120, 15), (142, 11), (164, 14), (186, 13)):
        L.e(x - r, 28 - r, x + r, 28 + r, "4f9a4a" if day else "151c28")
    for x, r in ((14, 9), (34, 8), (56, 8), (110, 9), (132, 9), (154, 9), (176, 9)):
        L.e(x - r, 31 - r, x + r, 31 + r, "6cb854" if day else "1c2634")
    L.onto(im)
    d = ImageDraw.Draw(im); d.rectangle((0, 32, W, H), fill=rgb("8ccf5a" if day else "26382c"))
    rng = np.random.default_rng(2)
    for _ in range(90):
        x, y = int(rng.integers(0, W)), int(rng.integers(34, H)); d.line([(x, y), (x, y - 1)], fill=rgb(("6cb048", "a8e070") [int(rng.integers(0, 2))] if day else ("1c2c22", "34503a")[int(rng.integers(0, 2))]))
    # the water
    Q = Layer(); w = ("3f9ab0", "56b4c4", "2f8098") if day else ("2a3a2e", "3c5232", "1c2a24")
    Q.e(74, 38, 206, 90, "c8b48a" if day else "3a3440"); Q.e(77, 41, 204, 90, w[2]); Q.e(80, 44, 204, 90, w[0]); Q.e(100, 50, 190, 84, w[1]); Q.e(104, 54, 196, 90, w[0])
    Q.onto(im, "7a6a48" if day else "15121c")
    V = Layer()
    for i, (r, s, c) in enumerate(((0, 1, "ff7a3a"), (4, 1, "ffffff"))):
        ang = (t + r) / 8 * 2 * math.pi; x, y = 150 + 22 * math.cos(ang), 66 + 7 * math.sin(ang); s = 1 if math.sin(ang) < 0 else -1
        if day: fish(V, int(x), int(y), c, "ffd0b0" if i == 0 else "ffb08a", s=s, k=0.8)
        elif i == 0: bones(V, int(x), int(y), s=s, c="b8c49a")
    V.onto(im)
    d = ImageDraw.Draw(im)
    for i in range(12):
        x, y = 92 + (i * 37 + t) % 92, 48 + (i * 11) % 28; d.line([(x, y), (x + 4, y)], fill=rgb("a8e4ec" if day else "587a40"))
    P = Layer(); l1, l2 = ("3f8f3f", "62b44a") if day else ("3a3a2a", "50503a")
    for x, y, r in ((172, 53, 8), (108, 74, 9), (184, 72, 7)):
        P.e(x - r, y - r // 3, x + r, y + r // 3 + 1, l1); P.e(x - r + 1, y - r // 3, x + r - 2, y + r // 3 - 1, l2); P.p([(x, y), (x + r, y - 2), (x + r, y + 1)], w[0])
    if day: P.e(168, 47, 175, 52, "ff9ac0"); P.r(170, 48, 173, 49, "fff0a0")
    P.onto(im, "24502c" if day else "14140e")
    F = Layer()  # the frog, or what is left of it
    if day:
        F.e(102, 65, 114, 74, "7ad04a"); F.e(101, 62, 106, 67, "7ad04a"); F.e(110, 62, 115, 67, "7ad04a"); F.px([(103, 64), (112, 64), (104, 64), (113, 64)], "1a2a12"); F.l([(105, 70), (111, 70)], "3a7a22")
        F.onto(im, "24502c")
    else:
        for x in (103, 111): F.r(x, 65, x + 2, 66, "b6ff4a" if t % 8 != 3 else "3a3a2a")
        F.onto(im)
    B = Layer()
    for x, h in ((84, 26), (89, 32), (94, 22), (188, 30), (183, 23)):
        s = [0, 0, 1, 1, 1, 0, 0, 0][(t + x) % 8]; by = 60 if x < 100 else 62
        B.l([(x, by), (x + s, by - h)], "4a8a3a" if day else "2c3a2a"); B.r(x - 1 + s, by - h - 6, x + 1 + s, by - h, "8a5230" if day else "3c2a3a"); B.l([(x, by), (x - 4, by - h // 2)], "5ea848" if day else "34482f")
    B.onto(im)
    T = Layer(); T.r(28, 66, 68, 76, "a87a4a" if day else "4a3a4c"); T.e(28, 61, 68, 70, "d8b07a" if day else "6a586a"); T.e(36, 63, 60, 68, "c0925a" if day else "564658"); T.e(42, 64, 54, 67, "d8b07a" if day else "6a586a"); T.r(32, 71, 34, 75, "8a5e36" if day else "382a3a"); T.r(58, 70, 60, 75, "8a5e36" if day else "382a3a")
    T.onto(im, "3a2416" if day else "0c0812")
    K, hy = cat(48, 66, mode, t, hat="straw", face=face_at(catch, t)); K.onto(im, FUR[mode]["line"]); whiskers(im, 48, hy, mode)
    if catch is None:
        fx, fy = rod(im, (60, 57), (112, 26), (128, 60), t, mode); ripples(im, fx, 60, t, "d8f4f8" if day else "8ab05a")
    else:
        haul(im, (60, 57), (110, 24), (134, 62), t, mode, catch, False)
    A = Layer(); A.e(56, 54, 65, 61, FUR[mode]["mask"]); A.onto(im, FUR[mode]["line"])
    d = ImageDraw.Draw(im)
    if day:
        bx, by = 88 + [0, 2, 4, 5, 4, 2, 0, -1][t % 8], 14 + [0, -1, 0, 1, 2, 1, 0, -1][t % 8]
        f = t % 2; d.rectangle((bx - 3, by - 2, bx - 1, by - 1 + f), fill=rgb("ff8a3a")); d.rectangle((bx + 1, by - 2, bx + 3, by - 1 + f), fill=rgb("ff8a3a")); d.line([(bx, by - 2), (bx, by + 1)], fill=rgb("2a1a1c"))
    else:
        for i, (x, y) in enumerate(((20, 52), (72, 40), (140, 42), (160, 36), (96, 36))):
            if (t + i * 3) % 8 < 4: d.point((x, y), fill=rgb("d8ff6a")); d.point((x + 1, y), fill=rgb("8ab03a"))
    return im


SCENES = {"pier": pier, "sea": ocean, "trench": trench, "pond": pond}


def big(im):
    return im.resize((W * ZOOM, H * ZOOM), Image.NEAREST)


# Drawn again after they were published: written under a new name, the old files stay (the bot holds the same list,
# ttbot/features/economy/fish_window_rules.py REDRAWN).
REDRAWN = ("sea-fish",)


def write(path, fn, mode, catch):
    """One GIF: the idle loop (`catch` None) or a catch, both looping, on one shared palette."""
    frames = [fn(mode, t, catch) for t in range(FRAMES if catch is None else CATCH_FRAMES)]
    pal = Image.new("RGB", (W, H * len(frames)))
    for i, f in enumerate(frames): pal.paste(f, (0, i * H))
    pal = pal.quantize(128, dither=0)
    q = [big(f).quantize(palette=pal, dither=0) for f in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=MS if catch is None else CATCH_MS, loop=0)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or SCENES:
        for mode in ("fish", "fosh"):
            stem = f"{name}-{mode}"
            if stem in REDRAWN:
                stem += "-2"
            write(out / f"{stem}.gif", SCENES[name], mode, None)
            for catch in CATCHES:
                write(out / f"{stem}-{catch}.gif", SCENES[name], mode, catch)
