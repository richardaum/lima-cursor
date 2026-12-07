import math
import os
import random
import sys

import lima as m
from PIL import Image, ImageDraw

FR = int(sys.argv[1]) if len(sys.argv) > 1 else 24  # click-effect frames (24 = 400 ms)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "previews", "preview-light.gif")
k = m.compute_kfit()
S = m.static_set()
A = m.anim_set()
items = [(n, (lambda i, n_, l=l: l), 1) for n, (l, h) in S.items()] + [(n, fn, nf) for n, (fn, h, nf, r) in A.items()]
cell = 150
cols = 6
rows = (len(items) + cols - 1) // cols
BAND = 270
W = cols * cell
H = rows * (cell + 18) + BAND
SC = 3.0
LW = 2


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 2


def rays(seed):
    r = random.Random(seed)
    a0, a1 = math.radians(115), math.radians(365)
    return [(a0 + (a1 - a0) * i / 6 + r.uniform(-0.07, 0.07), r.uniform(11, 17)) for i in range(7)]


CL = [("left click: lime sparks", "#BEFA24", 3, 225), ("right click: orange sparks", "#FFA33A", 8, 675)]
RY = {c[1]: rays(c[2]) for c in CL}
arrow = m.render(S["normal"][0], 128, k)
hx, hy = S["normal"][1]
fx, fy = 0.5 + (hx - 0.5) * k, 0.5 + (hy - 0.5) * k


def draw_rays(band, cx, cy, color, f):
    if f < 0 or f >= FR:
        return
    t = f / (FR - 1)
    Z = 3
    lay = Image.new("RGBA", (W * Z, BAND * Z), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for ang, dist in RY[color]:
        head = 5 + dist * ease(t)
        tail = max(5.0, head - 7 * (1 - t))
        if head - tail < 0.8:
            continue
        ca, sa = math.cos(ang), math.sin(ang)
        p = [
            ((cx + ca * tail * SC) * Z, (cy + sa * tail * SC) * Z),
            ((cx + ca * head * SC) * Z, (cy + sa * head * SC) * Z),
        ]
        for col, w in (("#101216", (LW + 3) * SC * Z), (color, LW * SC * Z)):
            d.line(p, fill=col, width=int(w))
            for q in p:
                r = w / 2
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)
    band.alpha_composite(lay.resize((W, BAND), Image.LANCZOS))


frames = []
for i in range(30):
    sh = Image.new("RGBA", (W, H), (236, 238, 240, 255))
    d = ImageDraw.Draw(sh)
    for j, (n, fn, nfr) in enumerate(items):
        im = m.render(fn(i % nfr, nfr), 128, k)
        x, y = (j % cols) * cell + 11, (j // cols) * (cell + 18) + 4
        sh.alpha_composite(im, (x, y))
        d.text((x, y + 130), n + (" (anim)" if nfr > 1 else ""), fill=(110, 120, 130, 255))
    band = Image.new("RGBA", (W, BAND), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    for e, (label, color, _seed, cx) in enumerate(CL):
        cy = 125
        draw_rays(band, cx, cy, color, 2 * ((i - e * 15) % 30))
        band.alpha_composite(arrow, (int(cx - fx * 128), int(cy - fy * 128)))
        bd.text((cx - 90, BAND - 26), label + "  (real speed: ~%.2f s)" % (FR * 0.016), fill=(110, 120, 130, 255))
    sh.alpha_composite(band, (0, rows * (cell + 18)))
    frames.append(sh.convert("P", palette=Image.ADAPTIVE))
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=33, loop=0, disposal=2)
