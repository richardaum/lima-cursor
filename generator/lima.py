import io
import json
import math
import os
import struct
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = (16, 18, 22, 255)
LIME = (190, 250, 36, 255)
ORANGE = (255, 163, 58, 255)
RED = (255, 80, 80, 255)
PURPLE = (170, 115, 255, 255)
CYAN = (60, 220, 240, 255)
PINK = (255, 110, 205, 255)
SIZES = [32, 48, 64, 96, 128, 192, 256]

# canvas globals (tile units: 1.0 == one tile)
SS = 1024
TX = TY = 0.0

PAR = {
    # arrow
    "ax": 0.36,
    "ay": 0.33,
    "bx": 0.64,
    "by": 0.50,
    "cx": 0.43,
    "cy": 0.67,
    "bAB": 0.0,
    "bBC": 0.02,
    "bCA": 0.0,
    "ar": 0.05,
    "ow": 0.035,
    # hollow arrow
    "hs": 1.2,
    "hw": 0.057,
    "hr": 0.10,
    # double arrows
    "dL": 0.20,
    "dsh": 0.05,
    "dhl": 0.11,
    "dhh": 0.10,
    # move
    "mL": 0.21,
    "msh": 0.05,
    "mhl": 0.08,
    "mhh": 0.08,
    # precision cross
    "cL": 0.20,
    "cw": 0.085,
    "cdot": 0.03,
    # text I-beam
    "tL": 0.17,
    "tw": 0.06,
    "tr": 0.04,
    "tsep": 0.045,
    # pencil
    "pw": 0.20,
    "px1": 0.68,
    "py1": 0.32,
    "px2": 0.40,
    "py2": 0.60,
    "ptip": 0.12,
    "pband": 0.10,
    # working (arrow scale + dots)
    "wox": 0.0,
    "woy": 0.0,
    "ws": 0.80,
    "wdx": 0.07,
    "wx": 0.55,
    "wy": 0.72,
    "wr": 0.035,
    # busy dots
    "bdx": 0.12,
    "by0": 0.50,
    "br": 0.05,
}
_pj = os.path.join(HERE, "params.json")
if os.path.exists(_pj):
    PAR.update(json.load(open(_pj)))


def Pt(p):
    return ((p[0] + TX) * SS, (p[1] + TY) * SS)


FITMODE = False


def _poly(d, pts, r, col):
    d.polygon([Pt(p) for p in pts], fill=col)
    _poly_edges(d, pts, max(0.5, r * SS), col)


def _poly_edges(d, pts, rr, col):
    n = len(pts)
    for i in range(n):
        a, b = Pt(pts[i]), Pt(pts[(i + 1) % n])
        d.line([a, b], fill=col, width=max(1, int(rr * 2)))
        d.ellipse([a[0] - rr, a[1] - rr, a[0] + rr, a[1] + rr], fill=col)


def _ring(d, op, grow, col):
    pts, ro, t = op[1], op[2], op[3]
    ri = max(ro - t, 0.004)
    if grow > 0:
        _poly(d, pts, ro + grow, col)
        _poly(d, pts, max(ri - grow, 0.002), (0, 0, 0, 0))
        return
    _poly(d, pts, ro, col)
    if FITMODE:
        _poly(d, pts, ri, (0, 0, 0, 0))
    else:
        _poly(d, pts, ri, OUT)
        _poly(d, pts, max(ri - PAR["ow"], 0.002), (0, 0, 0, 0))


def _poly_op(d, op, grow, col):
    pts, r = op[1], op[2]
    d.polygon([Pt(p) for p in pts], fill=col)
    _poly_edges(d, pts, max(0.5, (r + grow) * SS), col)


def _path_op(d, op, grow, col):
    pts, w = op[1], op[2]
    rr = max(0.5, (w / 2 + grow) * SS)
    for i in range(len(pts) - 1):
        d.line([Pt(pts[i]), Pt(pts[i + 1])], fill=col, width=max(1, int(rr * 2)))
    for p in pts:
        a = Pt(p)
        d.ellipse([a[0] - rr, a[1] - rr, a[0] + rr, a[1] + rr], fill=col)


def _circle_op(d, op, grow, col):
    c, rad = Pt(op[1]), max(0.5, (op[2] + grow) * SS)
    d.ellipse([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], fill=col)


_DRAW_OPS = {"ring": _ring, "poly": _poly_op, "path": _path_op, "circle": _circle_op}


def draw_op(d, op, grow, col):
    fn = _DRAW_OPS.get(op[0])
    if fn:
        fn(d, op, grow, col)


def passes(layers, size, tx, ty, ow, outline=True):
    """Return (fill_img, outer_img) RGBA at `size` px for a tile window."""
    global SS, TX, TY
    SS, TX, TY = size, tx, ty
    fill = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(fill)
    for color, ops in layers:
        for op in ops:
            draw_op(d, op, 0, color)
    outer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(outer)
    for _color, ops in layers:
        for op in ops:
            draw_op(d2, op, ow, OUT)
    return fill, outer


def render(layers, size, kfit):
    global SS, TX, TY
    big = 1.0 + 2 * 0.25
    S0 = 1024
    SS, TX, TY = S0, 0.25, 0.25
    BIGPX = int(S0 * big)
    ow = PAR["ow"]
    img = Image.new("RGBA", (BIGPX, BIGPX), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _color, ops in layers:
        for op in ops:
            draw_op(d, op, ow, OUT)
    for color, ops in layers:
        for op in ops:
            draw_op(d, op, 0, color)
    # window centred on tile centre, half-size = 0.5/kfit tile units
    half = 0.5 / kfit
    l = (0.25 + 0.5 - half) * S0
    r = (0.25 + 0.5 + half) * S0
    return img.crop((int(l), int(l), int(r), int(r))).resize((size, size), Image.LANCZOS)


# ---------- geometry helpers ----------
def quad_edge(p, q, bulge, c, n=10):
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    dx, dy = q[0] - p[0], q[1] - p[1]
    ln = math.hypot(dx, dy) or 1
    nx, ny = dy / ln, -dx / ln
    if (mx + nx - c[0]) ** 2 + (my + ny - c[1]) ** 2 > (mx - c[0]) ** 2 + (my - c[1]) ** 2:
        nx, ny = -nx, -ny  # toward the centroid (inward)
    cx, cy = mx + nx * bulge, my + ny * bulge
    out = []
    for i in range(n):
        t = i / n
        out.append(
            (
                (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * cx + t * t * q[0],
                (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * cy + t * t * q[1],
            )
        )
    return out


def arrow_pts(P=None):
    P = P or PAR
    A, B, C = (P["ax"], P["ay"]), (P["bx"], P["by"]), (P["cx"], P["cy"])
    c = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)
    return quad_edge(A, B, P["bAB"], c) + quad_edge(B, C, P["bBC"], c) + quad_edge(C, A, P["bCA"], c)


def scale_pts(pts, s, o):
    return [(o[0] + (x - o[0]) * s, o[1] + (y - o[1]) * s) for x, y in pts]


def rot(pts, ang, c):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]


def arrow(color, P=None, s=1.0):
    P = P or PAR
    A = (P["ax"], P["ay"])
    return (color, [("poly", scale_pts(arrow_pts(P), s, A), P["ar"] * s)])


def arrow_hollow(color, P=None):
    P = P or PAR
    pts = arrow_pts(P)
    c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    pts = scale_pts(pts, P["hs"], c)
    return (color, [("ring", pts, P["hr"], P["hw"])])


def head(tip, ang, ln, half, r=0.012):
    pts = [(0, 0), (-ln, -half), (-ln, half)]
    pts = rot([(tip[0] + x, tip[1] + y) for x, y in pts], ang, tip)
    return ("poly", pts, r)


def double_arrow(ang, P=None, four=False, color=LIME):
    P = P or PAR
    k = "m" if four else "d"
    L, sh, hl, hh = P[k + "L"], P[k + "sh"], P[k + "hl"], P[k + "hh"]
    c = (0.5, 0.5)
    angs = [0, 90, 180, 270] if four else [ang, ang + 180]
    ops = []
    for a in angs:
        r = math.radians(a)
        tip = (c[0] + L * math.cos(r), c[1] + L * math.sin(r))
        ops.append(("path", [c, (tip[0] - hl * 0.5 * math.cos(r), tip[1] - hl * 0.5 * math.sin(r))], sh))
        ops.append(head(tip, a, hl, hh))
    return [(color, ops)]


def split_arrow(P=None, color=LIME):
    P = P or PAR
    L, hl, hh = P["dL"], P["dhl"], P["dhh"]
    bw = 0.065  # bar width
    gap = 0.065  # half distance between bar centres
    bar_h = 0.19  # half height of bars
    shaft = 0.06
    ops = []
    for sgn in (-1, 1):
        tip = (0.5 + sgn * L, 0.5)
        base = tip[0] - sgn * hl
        ops.append(("path", [(0.5 + sgn * gap, 0.5), (base + sgn * 0.01, 0.5)], shaft))
        ops.append(head(tip, 0 if sgn > 0 else 180, hl, hh))
        ops.append(("path", [(0.5 + sgn * gap, 0.5 - bar_h), (0.5 + sgn * gap, 0.5 + bar_h)], bw))
    return [(color, ops)]


def cross(P=None):
    P = P or PAR
    L, w = P["cL"], P["cw"]
    return [
        (LIME, [("path", [(0.5, 0.5 - L), (0.5, 0.5 + L)], w), ("path", [(0.5 - L, 0.5), (0.5 + L, 0.5)], w)]),
        (OUT, [("circle", (0.5, 0.5), P["cdot"] * 1.8)]),
        (LIME, [("circle", (0.5, 0.5), P["cdot"])]),
    ]


def ibeam(P=None):
    P = P or PAR
    L, w, r, s = P["tL"], P["tw"], P["tr"], P["tsep"]
    ops = [("path", [(0.5, 0.5 - L), (0.5, 0.5 + L)], w)]
    for yy in (0.5 - L - r * 0.4, 0.5 + L + r * 0.4):
        for xx in (0.5 - s, 0.5 + s):
            ops.append(("circle", (xx, yy), r))
    return [(LIME, ops)]


def pencil(P=None):
    P = P or PAR
    p1, p2 = (P["px1"], P["py1"]), (P["px2"], P["py2"])
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    tip = (p2[0] + ux * P["ptip"], p2[1] + uy * P["ptip"])
    nx, ny = -uy, ux
    hw = P["pw"] / 2
    band = (p1[0] - ux * P["pband"], p1[1] - uy * P["pband"])
    band2 = (p2[0], p2[1])

    def bp(c):
        return ("path", [(c[0] + nx * hw, c[1] + ny * hw), (c[0] - nx * hw, c[1] - ny * hw)], 0.012)

    return [
        (
            LIME,
            [
                ("path", [p1, p2], P["pw"]),
                ("poly", [tip, (p2[0] + nx * hw, p2[1] + ny * hw), (p2[0] - nx * hw, p2[1] - ny * hw)], 0.01),
            ],
        ),
        (OUT, [bp(band), bp(band2)]),
    ]


def dots(ys, xs, r, color=LIME):
    return (color, [("circle", (x, y), r) for x, y in zip(xs, ys, strict=False)])


def bounce(phase, n=3, amp=0.08):
    return [-amp * max(0.0, math.sin(((phase - i / n) % 1.0) * math.pi)) for i in range(n)]


def working(frame, nf=12, P=None):
    P = P or PAR
    b = bounce(frame / nf, amp=0.04)
    xs = [P["wx"], P["wx"] + P["wdx"], P["wx"] + 2 * P["wdx"]]
    return xform([arrow(LIME, P, P["ws"])], dx=P["wox"], dy=P["woy"]) + [dots([P["wy"] + o for o in b], xs, P["wr"])]


def busy(frame, nf=12, P=None):
    P = P or PAR
    b = bounce(frame / nf, amp=0.07)
    xs = [0.5 - P["bdx"], 0.5, 0.5 + P["bdx"]]
    return [dots([P["by0"] + o for o in b], xs, P["br"])]


def xform(layers, dx=0.0, dy=0.0, s=1.0, about=(0.5, 0.5)):
    def tp(p):
        return (about[0] + (p[0] - about[0]) * s + dx, about[1] + (p[1] - about[1]) * s + dy)

    def tp_op(op):
        k = op[0]
        if k in ("poly", "path"):
            return (k, [tp(p) for p in op[1]], op[2] * s)
        if k == "circle":
            return (k, tp(op[1]), op[2] * s)
        if k == "ring":
            return (k, [tp(p) for p in op[1]], op[2] * s, op[3] * s)
        return None

    return [(color, [n for n in map(tp_op, ops) if n]) for color, ops in layers]


def hot_arrow(P=None):
    P = P or PAR
    return (P["ax"], P["ay"])


def static_set(P=None):
    P = P or PAR
    H = hot_arrow(P)
    return {
        "normal": ([arrow(LIME, P)], H),
        "precision": (cross(P), (0.5, 0.5)),
        "text": (ibeam(P), (0.5, 0.5)),
        "vertical": (double_arrow(90, P), (0.5, 0.5)),
        "horizontal": (double_arrow(0, P), (0.5, 0.5)),
        "split-horizontal": (split_arrow(P), (0.5, 0.5)),
        "diagonal1": (double_arrow(45, P), (0.5, 0.5)),
        "diagonal2": (double_arrow(135, P), (0.5, 0.5)),
        "move": (double_arrow(0, P, four=True), (0.5, 0.5)),
        "alternate": ([arrow(PURPLE, P)], H),
    }


def anim_set(P=None):
    """name -> (frame_fn(i, nf), hotspot, nf, jiffies)"""
    P = P or PAR
    H = hot_arrow(P)

    def ar(col):
        return arrow(col, P)

    return {
        "working": (lambda i, nf: working(i, nf, P), H, 30, 2),
        "busy": (lambda i, nf: busy(i, nf, P), (0.5, P["by0"]), 30, 2),
        "help": (lambda i, nf: xform([ar(ORANGE)], s=1 + 0.07 * math.sin(2 * math.pi * i / nf), about=H), H, 30, 2),
        "unavailable": (
            lambda i, nf: xform(
                [ar(RED)], dx=0.025 * math.sin(2 * math.pi * i / nf) * (1 if i < nf * 0.6 else 0.0), about=H
            ),
            H,
            30,
            2,
        ),
        "link": (
            lambda i, nf: xform([arrow_hollow(LIME, P)], s=1 + 0.06 * math.sin(2 * math.pi * i / nf), about=(0.5, 0.5)),
            H,
            30,
            2,
        ),
        "location": (lambda i, nf: xform([ar(CYAN)], dy=-0.025 * abs(math.sin(math.pi * i / nf)), about=H), H, 30, 2),
        "handwriting": (
            lambda i, nf: xform(
                pencil(P), dx=0.015 * math.sin(2 * math.pi * i / nf), dy=-0.012 * math.sin(4 * math.pi * i / nf)
            ),
            (
                P["px2"] + (P["px2"] - P["px1"]) / math.hypot(P["px2"] - P["px1"], P["py2"] - P["py1"]) * P["ptip"],
                P["py2"] + (P["py2"] - P["py1"]) / math.hypot(P["px2"] - P["px1"], P["py2"] - P["py1"]) * P["ptip"],
            ),
            30,
            2,
        ),
        "person": (lambda i, nf: xform([ar(PINK)], s=1 + 0.05 * math.sin(2 * math.pi * i / nf), about=H), H, 30, 2),
    }


# ---------- file writers ----------
def make_cur(layers, hot, kfit, sizes=SIZES):
    imgs = []
    for s in sizes:
        b = io.BytesIO()
        render(layers, s, kfit).save(b, "PNG")
        imgs.append((s, b.getvalue()))
    n = len(imgs)
    out = struct.pack("<HHH", 0, 2, n)
    off = 6 + 16 * n
    body = b""
    fx, fy = 0.5 + (hot[0] - 0.5) * kfit, 0.5 + (hot[1] - 0.5) * kfit
    for s, data in imgs:
        hx, hy = min(s - 1, max(0, round(fx * s))), min(s - 1, max(0, round(fy * s)))
        out += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, hx, hy, len(data), off)
        off += len(data)
        body += data
    return out + body


def chunk(tag, data):
    c = tag + struct.pack("<I", len(data)) + data
    return c + (b"\0" if len(data) % 2 else b"")


def make_ani(fn, hot, nf, rate, kfit, sizes=SIZES):
    frames = [make_cur(fn(i, nf), hot, kfit, sizes) for i in range(nf)]
    anih = struct.pack("<IIIIIIIII", 36, nf, nf, 0, 0, 0, 1, rate, 1)
    lst = b"fram" + b"".join(chunk(b"icon", f) for f in frames)
    body = b"ACON" + chunk(b"anih", anih) + chunk(b"LIST", lst)
    return b"RIFF" + struct.pack("<I", len(body)) + body


def extent(layers, ow):
    xs, ys = [], []
    for _color, ops in layers:
        for op in ops:
            r = (op[2] if op[0] in ("poly", "circle", "ring") else op[2] / 2) + ow
            pts = op[1] if op[0] != "circle" else [op[1]]
            for p in pts:
                xs += [p[0] - r, p[0] + r]
                ys += [p[1] - r, p[1] + r]
    return max(abs(min(xs) - 0.5), abs(max(xs) - 0.5), abs(min(ys) - 0.5), abs(max(ys) - 0.5))


def compute_kfit(P=None):
    P = P or PAR
    m = 0
    for _n, (l, _h) in static_set(P).items():
        m = max(m, extent(l, P["ow"]))
    for _n, (fn, _h, nf, _r) in anim_set(P).items():
        for i in range(nf):
            m = max(m, extent(fn(i, nf), P["ow"]))
    return 0.5 / (m + 0.015)


def main(outdir, sheet=True):
    os.makedirs(outdir, exist_ok=True)
    kfit = compute_kfit()
    files = {}
    for name, (layers, hot) in static_set().items():
        files[name + ".cur"] = make_cur(layers, hot, kfit)
    for name, (fn, hot, nf, rate) in anim_set().items():
        files[name + ".ani"] = make_ani(fn, hot, nf, rate, kfit)
    for fn, data in files.items():
        with open(os.path.join(outdir, fn), "wb") as f:
            f.write(data)
    if sheet:
        items = [(n, l) for n, (l, h) in static_set().items()] + [
            (n, fn(0, nf)) for n, (fn, h, nf, r) in anim_set().items()
        ]
        cell, cols = 170, 6
        rows = (len(items) + cols - 1) // cols
        for bgname, bg in (("dark", (12, 16, 20, 255)), ("light", (236, 238, 240, 255))):
            sh = Image.new("RGBA", (cols * cell, rows * (cell + 16)), bg)
            dd = ImageDraw.Draw(sh)
            for i, (n, layers) in enumerate(items):
                im = render(layers, 140, kfit)
                x, y = (i % cols) * cell + 15, (i // cols) * (cell + 16) + 4
                sh.alpha_composite(im, (x, y))
                dd.text((x, y + 142), n, fill=(150, 160, 170, 255))
            sh.convert("RGB").save(os.path.join(outdir, f"preview-{bgname}.png"))
    print("kfit", round(kfit, 3), "files", len(files))
    return kfit


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "dist"), sheet=False)
