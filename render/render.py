#!/usr/bin/env python3
"""Procedural renderer: exact 21 s seamless loops, 1920x1080, 30 fps.
Usage: render.py DESIGN COLOR OUT.mp4 [--frame T_SECONDS OUT.png]
Every animated term is periodic in 21 s (integer cycles), so the loop is seamless by construction."""
import sys, subprocess, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "scripts")); sys.path.insert(0, str(pathlib.Path(__file__).parent))
from data import PALETTES

W, H, FPS, DUR = 1920, 1080, 30, 21
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
CX, CY = W / 2, H / 2
TAU = np.float32(2 * np.pi)
rng = np.random.default_rng(7)
GRAIN = (rng.standard_normal((H, W, 1)).astype(np.float32) * 0.006)

def hexc(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32) / 255
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
REF_BLUE = dict(stops=[(0.0, "#0cbef5"), (0.34, "#0089da"), (0.66, "#085abe"), (1.0, "#00219f"), (1.17, "#000a91")],
                pattern="#0a78d6")
def pal(c):
    if c == "blue-ref":
        P = pal("blue"); P["stops"] = [(a, hexc(b)) for a, b in REF_BLUE["stops"]]; P["patcol"] = hexc(REF_BLUE["pattern"]); return P
    if c.startswith("grad:"):                      # e.g. grad:#00bbf6:#000890  (centre colour : edge colour)
        _, c0, c1 = c.split(":"); a, b = hexc(c0), hexc(c1)
        P = pal("blue"); P["stops"] = [(0.0, a), (1.0, b), (1.3, b)]; P["patcol"] = a * 0.68 + b * 0.32; P["c0"], P["c1"] = a, b; return P
    if c == "pitch":                                   # dark stadium-pitch green (football designs)
        P = pal("green"); P["name"] = "pitch"; return P
    if c == "navy":                                    # dark stadium navy (football designs)
        P = pal("blue"); P["name"] = "navy"; return P
    if c == "ember":                                   # dark burnt orange (football designs)
        P = pal("orange"); P["name"] = "ember"; return P
    if c in ("xred", "xgreen", "xorange"):             # Christmas red / pine green / warm orange
        P = pal({"xred": "pink", "xgreen": "green", "xorange": "orange"}[c]); P["name"] = c; return P
    P = {k: hexc(v) for k, v in PALETTES[c].items() if k != "words"}; P["name"] = c; return P

def backdrop(P, glow=0.55):
    """Soft diagonal gradient + gentle centre glow (hybrid look, like the client demos)."""
    d = (X / W * 0.6 + Y / H * 0.4)[..., None]
    img = P["base"] * (1 - d * 0.0) * 1.0
    g = smooth(0.0, 1.0, 1 - np.hypot((X - CX) / (W * 0.62), (Y - CY) / (H * 0.8)))[..., None]
    img = P["base"] + (P["primary"] * 0.55 - P["base"]) * g
    gl = np.exp(-(((X - CX) / (W * 0.28)) ** 2 + ((Y - CY) / (H * 0.34)) ** 2))[..., None]
    img = img + (P["secondary"] * 0.35) * gl * glow
    return img

def edge_mask(inner=0.42, outer=0.9):
    r = np.hypot((X - CX) / (W / 2), (Y - CY) / (H / 2))
    return smooth(inner, outer, r)[..., None]

# ---------------- Design 02: Hex Pulse ----------------
S = 78.0                     # hex circumradius (px)
HW, HH = np.sqrt(3) * S, 1.5 * S
def hex_cell(px, py):
    """pointy-top hex grid via two interleaved rectangular lattices. Returns (px distance to border, cell hash)."""
    w, v = np.sqrt(3) * S, 3.0 * S
    ia, ja = np.round(px / w), np.round(py / v)
    ib, jb = np.floor(px / w), np.floor((py - 1.5 * S) / v + 0.5)
    ax, ay = ia * w, ja * v
    bx, by = (np.round(px / w - 0.5) + 0.5) * w, np.round((py - 1.5 * S) / v) * v + 1.5 * S
    da = (px - ax) ** 2 + (py - ay) ** 2; db = (px - bx) ** 2 + (py - by) ** 2
    useA = da <= db
    cxp = np.where(useA, ax, bx); cyp = np.where(useA, ay, by)
    ox, oy = px - cxp, py - cyp
    inr = S * np.sqrt(3) / 2
    a_ = np.abs(ox); b_ = np.abs(ox * 0.5 + oy * np.sqrt(3) / 2); c_ = np.abs(ox * 0.5 - oy * np.sqrt(3) / 2)
    d = inr - np.maximum(np.maximum(a_, b_), c_)
    cid = np.round(cxp / (w / 2)) * 131.0 + np.round(cyp / (1.5 * S)) * 17.0
    h = np.sin(cid * 12.9898) * 43758.5453
    return d.astype(np.float32), (h - np.floor(h)).astype(np.float32)

def hex_pulse(t, P):
    mask = edge_mask(0.38, 0.85)
    ph = t / DUR
    d, h = hex_cell(X + HW * ph, Y)        # drift = exactly one lattice period over the loop
    line = np.exp(-(np.maximum(d, 0) / 1.6) ** 2)
    k = 1 + np.floor(h * 3)                # 1..3 integer cycles per loop
    pulse = 0.5 + 0.5 * np.sin(TAU * (k * ph + h * 7))
    bright = (h > 0.82)
    img = backdrop(P)
    tint = (0.10 + 0.14 * h)[..., None] * (d > 1.5)[..., None]      # faint per-cell tint
    img = img + P["secondary"] * tint * mask
    glowfill = np.where(bright, 0.18 + 0.42 * pulse, 0) * (d > 1.5) * (0.75 + 0.25 * smooth(0, 40, d))
    t_ = (Y / H)[..., None]
    img = img + (P["primary"] * (1 - t_) + P["accent"] * t_) * glowfill[..., None] * mask * 0.9
    img = img + P["accent"] * (line * (0.22 + 0.5 * np.where(bright, pulse, 0.15)))[..., None] * mask
    return img

# ---------------- Design 08: Radar Rings ----------------
def radar_rings(t, P):
    ph = t / DUR
    r = np.hypot(X - CX, Y - CY); th = np.arctan2(Y - CY, X - CX)
    mask = edge_mask(0.30, 0.85)
    img = backdrop(P, glow=0.4)
    Rmax = np.hypot(CX, CY) * 1.02
    # static geometric rings
    rad = 150 * 1.32 ** np.arange(0, 9)
    ring = np.zeros_like(r)
    for i, R in enumerate(rad):
        ring += np.exp(-((r - R) / 1.6) ** 2) * (0.55 if i % 2 else 0.9)
    # 6 expanding ripples per loop (period 3.5 s)
    rip = np.zeros_like(r)
    for i in range(6):
        pos = ((ph * 6 + i / 6) % 1.0)
        R = pos * Rmax
        rip += np.exp(-((r - R) / 7.0) ** 2) * (1 - pos) ** 1.3 * smooth(0, 0.12, pos)
    # dotted rotating ring (one full turn per loop)
    dr = 520
    dots = (np.cos(th * 90 - TAU * ph) > 0.55).astype(np.float32)
    dotted = np.exp(-((r - dr) / 2.2) ** 2) * dots
    dr2 = 760
    dash = (np.cos(th * 36 + TAU * ph) > 0.2).astype(np.float32)
    dotted += np.exp(-((r - dr2) / 1.8) ** 2) * dash * 0.8
    # tick marks on a ring
    tick = (np.abs(((th / TAU * 120) % 1.0) - 0.5) > 0.46).astype(np.float32)
    ticks = tick * ((r > 600) & (r < 616)) * 0.8
    # corner crosshairs
    def cross(cx, cy, s=26, w=1.6):
        a = ((np.abs(X - cx) < w) & (np.abs(Y - cy) < s)) | ((np.abs(Y - cy) < w) & (np.abs(X - cx) < s))
        return a.astype(np.float32)
    ch = sum(cross(x, y) for x, y in [(60, 60), (W - 60, 60), (60, H - 60), (W - 60, H - 60)])
    # halo
    halo = np.exp(-((r - 0) / 260) ** 2)[..., None]
    img = img + P["accent"] * (ring * 0.28 + dotted * 0.6 + ticks * 0.6)[..., None] * mask
    img = img + P["secondary"] * (rip * 0.5)[..., None] * mask
    img = img + P["highlight"] * (ch * 0.55)[..., None]
    img = img + P["secondary"] * halo * 0.04
    return img


# ---------------- Design 11: Geo Tiles (tiled silhouette wallpaper, like client demo) ----------------
from PIL import Image, ImageDraw
import math
TP = 540          # tile period (px). Pattern drifts exactly one tile per loop -> seamless.
_MOSAIC = None
def _motif_tile():
    K = 4; N = TP * K
    im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im)
    def star(cx, cy, r, a=0, v=255, inner=0.28):
        pts = []
        for i in range(8):
            rr = r if i % 2 == 0 else r * inner; ang = a + i * math.pi / 4 - math.pi / 2
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=v)
    def pinwheel(cx, cy, r, v=150):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=v)
        for i in range(10):
            a0 = i * math.pi / 5
            d.pieslice([cx - r * .86, cy - r * .86, cx + r * .86, cy + r * .86], math.degrees(a0), math.degrees(a0 + math.pi / 10), fill=v + 40)
    def ring(cx, cy, r, w, v=255):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=v, width=w)
    def tri(cx, cy, r, a, v=170):
        d.polygon([(cx + r * math.cos(a + i * 2.0944), cy + r * math.sin(a + i * 2.0944)) for i in range(3)], fill=v)
    def squiggle(cx, cy, L, amp, w, a=0, v=255):
        pts = []
        for i in range(61):
            u = i / 60 - .5; x = u * L; y = amp * math.sin(u * 6.2832 * 2)
            pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        d.line(pts, fill=v, width=w, joint="curve")
        for q in (pts[0], pts[-1]): d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=v)
    def plus(cx, cy, r, w, v=255):
        d.rectangle([cx - r, cy - w / 2, cx + r, cy + w / 2], fill=v); d.rectangle([cx - w / 2, cy - r, cx + w / 2, cy + r], fill=v)
    def half(cx, cy, r, a, v=170):
        d.pieslice([cx - r, cy - r, cx + r, cy + r], a, a + 180, fill=v)
    def dia(cx, cy, r, v=170):
        d.polygon([(cx, cy - r), (cx + r * .7, cy), (cx, cy + r), (cx - r * .7, cy)], fill=v)
    u = K * TP / 420.0 * 1.0
    # staggered layout inside one tile (coordinates in 420-px space)
    pinwheel(90 * u, 90 * u, 52 * u)
    star(235 * u, 70 * u, 30 * u, v=230)
    squiggle(345 * u, 110 * u, 110 * u, 14 * u, int(10 * u), a=-0.5)
    ring(60 * u, 235 * u, 28 * u, int(9 * u))
    tri(165 * u, 225 * u, 38 * u, 0.3, v=160)
    plus(285 * u, 225 * u, 22 * u, int(10 * u))
    half(375 * u, 255 * u, 36 * u, 200, v=160)
    dia(80 * u, 345 * u, 40 * u)
    squiggle(205 * u, 360 * u, 120 * u, 14 * u, int(10 * u), a=0.25)
    star(335 * u, 355 * u, 38 * u, a=0.4, v=170)
    for (x, y, r) in [(165, 140, 6), (30, 160, 5), (290, 150, 6), (130, 300, 6), (250, 290, 5), (400, 20, 6), (20, 395, 5)]:
        d.ellipse([(x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u], fill=200)
    return im.resize((TP, TP), Image.LANCZOS)

def _mosaic():
    global _MOSAIC
    if _MOSAIC is None:
        t = np.asarray(_motif_tile(), np.float32) / 255
        nx, ny = W // TP + 3, H // TP + 3
        rows = [np.tile(np.roll(t, TP // 2 if r % 2 else 0, axis=1), (1, nx)) for r in range(ny)]
        _MOSAIC = Image.fromarray((np.vstack(rows) * 255).astype(np.uint8))
    return _MOSAIC

def ref_gradient(P, ph):
    """Radial gradient sampled from the client's reference frame (elliptical: fades faster horizontally)."""
    u = (X - CX) / (W / 2); v = (Y - CY) / (H / 2)
    r = np.hypot(u, v * 0.57) * (1 + 0.025 * np.sin(TAU * ph))      # gentle breathing, 1 cycle / loop
    xs = [a for a, _ in P["stops"]]
    return np.stack([np.interp(r, xs, [c[i] for _, c in P["stops"]]) for i in range(3)], -1).astype(np.float32)

def geo_tiles(t, P):
    ph = t / DUR
    dx = TP * ph                       # drift one full tile left per loop
    m = _mosaic().transform((W, H), Image.AFFINE, (1, 0, dx + TP * 0.3, 0, 1, TP * 0.2), resample=Image.BICUBIC)
    pat = (np.asarray(m, np.float32) / 255)[..., None]
    if "stops" in P:
        img = ref_gradient(P, ph)
        quiet = 1 - 0.12 * np.exp(-(((X - W / 2) / (W * 0.25)) ** 2 + ((Y - H / 2) / (H * 0.28)) ** 2))[..., None]
        return img + (P["patcol"] - img) * pat * 0.60 * quiet
    breathe = 1 + 0.10 * np.sin(TAU * ph)                      # glow breathes once per loop
    cxg, cyg = W * 0.36, H * 0.42
    gl = np.exp(-(((X - cxg) / (W * 0.30)) ** 2 + ((Y - cyg) / (H * 0.42)) ** 2))[..., None]
    wide = smooth(0, 1, 1 - np.hypot((X - W * 0.45) / (W * 0.75), (Y - H * 0.5) / (H * 0.95)))[..., None]
    img = P["base"] + (P["primary"] * 0.8 - P["base"]) * wide
    img = img + P["accent"] * 0.30 * gl * breathe
    quiet = 1 - 0.30 * np.exp(-(((X - W / 2) / (W * 0.28)) ** 2 + ((Y - H / 2) / (H * 0.30)) ** 2))[..., None]   # a bit calmer under text
    tint = P["highlight"] * 0.55 + P["secondary"] * 0.45
    img = img + (tint - img) * pat * 0.20 * quiet
    return img

# ---------------- Canva-matched gradient ----------------
def canva_radial(c0, c1):
    """Exact match of the client's Canva 'background clip': circular radial (in pixels), linear from c0 at centre to c1 at the corners."""
    r = np.hypot(X - CX, Y - CY) / np.hypot(CX, CY)
    return c0 + (c1 - c0) * r[..., None]

# ---------------- Design 12: Bokeh Sparkle ----------------
_PARTS = None
def _particles():
    global _PARTS
    if _PARTS is None:
        g = np.random.default_rng(21); out = []
        while len(out) < 70:
            x, y = g.uniform(-40, W + 40), g.uniform(-40, H + 40)
            e = np.hypot((x - CX) / (W / 2), (y - CY) / (H / 2))
            if g.uniform() > smooth(0.35, 0.95, e) * 0.95 + 0.05: continue      # mostly near edges/corners
            kind = "spark" if g.uniform() < 0.28 else "bokeh"
            out.append(dict(x=x, y=y, kind=kind, r=g.uniform(14, 34) if kind == "spark" else g.uniform(10, 70) ** 1.0,
                            a=g.uniform(0.25, 0.75), ph=g.uniform(0, 1), k=int(g.integers(1, 4)), amp=g.uniform(8, 22)))
        _PARTS = out
    return _PARTS

def bokeh_sparkle(t, P, base):
    ph = t / DUR
    lay = np.zeros((H, W), np.float32); spk = np.zeros((H, W), np.float32)
    for q in _particles():
        x = q["x"] + q["amp"] * 0.6 * np.cos(TAU * (ph + q["ph"]))
        y = q["y"] + q["amp"] * np.sin(TAU * (ph + q["ph"]))          # gentle float, 1 cycle per loop
        R = q["r"]; m = int(R * 2.2) + 2
        x0, x1 = max(int(x) - m, 0), min(int(x) + m, W); y0, y1 = max(int(y) - m, 0), min(int(y) + m, H)
        if x0 >= x1 or y0 >= y1: continue
        xx, yy = X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y
        tw = 0.5 + 0.5 * np.sin(TAU * (q["k"] * ph + q["ph"]))         # integer twinkle cycles
        if q["kind"] == "bokeh":
            d = np.hypot(xx, yy)
            disc = smooth(R, R - 2.5, d) * (0.55 + 0.45 * smooth(R * 0.2, R, d))   # soft disc with brighter rim
            lay[y0:y1, x0:x1] += disc * q["a"] * (0.6 + 0.4 * tw)
        else:
            ax, ay = np.abs(xx), np.abs(yy)
            star = np.exp(-ax / (R * 0.06)) * smooth(R, 0, ay) + np.exp(-ay / (R * 0.06)) * smooth(R, 0, ax)
            core = np.exp(-(xx ** 2 + yy ** 2) / (R * 0.18) ** 2)
            spk[y0:y1, x0:x1] += (star * 0.8 + core) * q["a"] * (0.25 + 0.75 * tw)
    img = base
    img = img + (P["highlight"] * 0.6 + P["accent"] * 0.4 - img) * np.clip(lay, 0, 1)[..., None] * 0.22
    img = img + P["highlight"] * np.clip(spk, 0, 1.5)[..., None] * 0.55
    return img

# ---------------- Design 13: Doodle Play (line-art gaming doodles) ----------------
import doodles
_DMOS = None
def _dmosaic():
    global _DMOS
    if _DMOS is None:
        t = np.asarray(doodles.tile(), np.float32) / 255; T = doodles.TILE
        nx, ny = W // T + 4, H // T + 4
        rows = [np.tile(t, (1, nx)) for r in range(ny)]
        _DMOS = Image.fromarray((np.vstack(rows) * 255).astype(np.uint8))
    return _DMOS

import colorsys
def _hue_shift_stops(ref, h_centre, h_edge):
    """Keep the reference's saturation/value structure exactly; only re-map hue from centre to edge."""
    out = []
    for i, (a, c) in enumerate(ref):
        r, g, b = hexc(c); _, sat, val = colorsys.rgb_to_hsv(r, g, b)
        h = (h_centre + (h_edge - h_centre) * min(a, 1.0)) % 360 / 360
        out.append((a, "#%02x%02x%02x" % tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb(h, sat, val))))
    return out

PURPLE_REF = [(0.0, "#fc56d9"), (0.47, "#a332ad"), (0.89, "#4c0c83"), (1.0, "#380479")]
def stops_radial(stops, ph=0.0, yscale=1.0):
    r = np.hypot(X - CX, (Y - CY) * yscale) / np.hypot(CX, CY * yscale) * (1 + 0.02 * np.sin(TAU * ph))
    xs = [a for a, _ in stops]; cs = [hexc(c) for _, c in stops]
    return np.stack([np.interp(r, xs, [c[i] for c in cs]) for i in range(3)], -1).astype(np.float32)

DOODLE_STOPS = {
    "purple": PURPLE_REF,                                                    # client reference image
    "blue":   [(0.0, "#00bbf6"), (1.0, "#000990")],                          # client's Canva gradient
    "green":  _hue_shift_stops(PURPLE_REF, 95, 150),                         # lime centre -> emerald edge
    "orange": [(0.0, "#ffd24a"), (0.47, "#f08a1c"), (0.89, "#b8400c"), (1.0, "#952c06")],   # golden centre -> burnt-orange edge
    "pink":   [(0.0, "#ff5cae"), (0.47, "#d0338a"), (0.89, "#860e5a"), (1.0, "#6e0a4c")],   # rose centre -> deep raspberry edge
}

DOODLE_DIR = {"green": (0, -1),    # bottom -> top
              "purple": (0, 1),    # top -> bottom
              "orange": (1, 0),    # left -> right
              "blue": (-1, 0),     # right -> left
              "pink": (1, -1)}     # bottom-left -> top-right (diagonal)

def doodle_play(t, P):
    ph = t / DUR; T = doodles.TILE
    # scroll exactly one tile per loop (seamless); each colour gets its own direction (dx, dy) in tiles
    dx, dy = DOODLE_DIR.get(P.get("name"), (0, -1))
    c = T + 0.25 * T - dx * T * ph        # content moves +x when dx > 0
    f = T + 0.10 * T - dy * T * ph        # content moves +y (down) when dy > 0
    m = _dmosaic().transform((W, H), Image.AFFINE, (1, 0, c, 0, 1, f), resample=Image.BICUBIC)
    pat = (np.asarray(m, np.float32) / 255)[..., None]
    img = stops_radial(DOODLE_STOPS.get(P.get("name"), PURPLE_REF), ph)
    tint = np.float32([1, 1, 1]) * 0.55 + img * 0.45
    return img + (tint - img) * pat * 0.21

# ---------------- Design 14: Quiz Doodles ----------------
_QMOS = None
def _qmosaic():
    global _QMOS
    if _QMOS is None:
        t = np.asarray(doodles.tile(doodles.QUIZ_LAYOUT), np.float32) / 255; T = doodles.TILE
        nx, ny = W // T + 4, H // T + 4
        _QMOS = Image.fromarray((np.tile(t, (ny, nx)) * 255).astype(np.uint8))
    return _QMOS

QUIZ_STOPS = {"green": [(0.0, "#a2f25a"), (0.45, "#3cbd3c"), (0.88, "#0d7a3a"), (1.0, "#075f30")]}

QUIZ_DIR = {"green": (0, -1),      # bottom -> top
            "purple": (1, -1),    # bottom-left -> top-right
            "orange": (1, 1),     # top-left -> bottom-right
            "blue": (-1, 1),      # top-right -> bottom-left
            "pink": (-1, -1)}     # bottom-right -> top-left

def quiz_doodles(t, P):
    ph = t / DUR; T = doodles.TILE
    dx, dy = QUIZ_DIR.get(P.get("name"), (0, -1))
    m = _qmosaic().transform((W, H), Image.AFFINE, (1, 0, T * 1.2 - dx * T * ph, 0, 1, T * 1.05 - dy * T * ph), resample=Image.BICUBIC)
    pat = (np.asarray(m, np.float32) / 255)[..., None]
    img = stops_radial(QUIZ_STOPS.get(P.get("name"), DOODLE_STOPS.get(P.get("name"), PURPLE_REF)), ph)
    tint = np.float32([1, 1, 1]) * 0.55 + img * 0.45
    return img + (tint - img) * pat * 0.21

# ---------------- Design 03: Spotlight Stage (TV game-show) ----------------
STAGE_RAYS, STAGE_SWAY_DEG, STAGE_SWAY_CYC, STAGE_RIM = 3, 8, 3, 3   # motion speed (integer cycles per 21 s loop)
_STAGE_BOKEH = None
def _stage_bokeh():
    global _STAGE_BOKEH
    if _STAGE_BOKEH is None:
        g = np.random.default_rng(3); out = []
        for i in range(34):            # row of lights along the stage rim
            x = (i + 0.5) / 34 * W + g.uniform(-15, 15)
            y = H - 175 - 70 * (1 - ((x - CX) / CX) ** 2) * 0 + g.uniform(-30, 30) - 40 * np.cos((x - CX) / CX * 1.4)
            out.append((x, y, g.uniform(10, 26), g.uniform(0.35, 0.8), g.uniform(0, 1), int(g.integers(1, 5))))
        for corner in [(0, 0), (W, 0)]:  # clusters in the top corners
            for _ in range(10):
                x = corner[0] + (1 if corner[0] == 0 else -1) * g.uniform(20, 420); y = g.uniform(15, 260)
                out.append((x, y, g.uniform(8, 30), g.uniform(0.25, 0.6), g.uniform(0, 1), int(g.integers(1, 5))))
        _STAGE_BOKEH = out
    return _STAGE_BOKEH

STAGE_DIR = {"green": (-1, 1),     # top-right -> bottom-left
             "purple": (1, -1),    # bottom-left -> top-right
             "orange": (1, 1),     # top-left -> bottom-right
             "pink": (-1, -1)}     # bottom-right -> top-left   (blue: no sweep, as approved)

def spotlight_stage(t, P):
    ph = t / DUR
    name = P.get("name")
    img = stops_radial(QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF)), ph)
    sdir = STAGE_DIR.get(name)
    light = np.float32([1, 1, 1]) * 0.6 + P["accent"] * 0.4
    # sunburst rays from just below centre; rotate exactly one ray period per loop (seamless, very slow)
    ox, oy = CX, CY + 60
    th = np.arctan2(Y - oy, X - ox); N = 20
    spin = -1 if (sdir and sdir[0] < 0) else 1
    ray = smooth(0.15, 0.55, 0.5 + 0.5 * np.cos(N * th - spin * TAU * STAGE_RAYS * ph))
    rn = np.hypot((X - ox) / (W / 2), (Y - oy) / (H / 2))
    ray *= smooth(0.38, 0.95, rn)                     # keep centre clean
    img = img + (light - img) * (ray * 0.07)[..., None]
    # two spotlight cones from top corners, gentle sway (+-3 deg, 1 cycle per loop)
    for sx, base in [(-60, 52), (W + 60, 128)]:
        sy = -80
        ang = np.degrees(np.arctan2(Y - sy, X - sx))
        a0 = base + STAGE_SWAY_DEG * np.sin(TAU * STAGE_SWAY_CYC * ph + (0 if sx < 0 else np.pi))
        cone = np.exp(-((ang - a0) / 9.0) ** 2) * smooth(1700, 300, np.hypot(X - sx, Y - sy))
        cone *= 1 - 0.75 * np.exp(-(((X - CX) / (W * 0.24)) ** 2 + ((Y - CY) / (H * 0.26)) ** 2))
        img = img + (light - img) * (cone * 0.22)[..., None]
    # curved glossy stage rim + darker floor at the bottom
    e = np.hypot((X - CX) / 1300, (Y - (H + 640)) / 830)
    floor = smooth(1.0, 0.985, e)
    img = img * (1 - 0.35 * floor[..., None])
    rim = np.exp(-((e - 1.0) / 0.0035) ** 2); rim2 = np.exp(-((e - 0.965) / 0.002) ** 2)
    sweep = 0.55 + 0.45 * np.cos(TAU * STAGE_RIM * ph - (X - CX) / W * 3.0)   # light travelling along the rim
    img = img + (light - img) * ((rim * 0.55 * sweep + rim2 * 0.25))[..., None]
    refl = floor * np.exp(-((X - CX) / (W * 0.3)) ** 2) * smooth(0.985, 0.93, e) * 0.10
    img = img + (light - img) * refl[..., None]
    # bokeh lights
    bk = np.zeros((H, W), np.float32)
    for x, y, r, a, p0, k in _stage_bokeh():
        m = int(r * 1.6) + 2
        x0, x1, y0, y1 = max(int(x) - m, 0), min(int(x) + m, W), max(int(y) - m, 0), min(int(y) + m, H)
        if x0 >= x1 or y0 >= y1: continue
        d = np.hypot(X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y)
        tw = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(TAU * ((k + 1) * ph + p0)))
        bk[y0:y1, x0:x1] += smooth(r, r * 0.55, d) * a * tw
    img = img + (light - img) * np.clip(bk, 0, 1)[..., None] * 0.55
    if sdir:   # soft diagonal shine band sweeping across, STAGE_RIM passes per loop (periodic -> seamless)
        ux, uy = sdir[0] / np.sqrt(2), sdir[1] / np.sqrt(2)
        L = abs(ux) * W + abs(uy) * H + 700
        u = ((X - CX) * ux + (Y - CY) * uy) / L
        band = np.cos(np.pi * (u - STAGE_RIM * ph)) ** 40          # one narrow band per period L
        band *= 1 - 0.7 * np.exp(-(((X - CX) / (W * 0.26)) ** 2 + ((Y - CY) / (H * 0.28)) ** 2))
        img = img + (light - img) * (band * 0.16)[..., None]
    return img

# ---------------- Design 01: Neon Arena (esports stage) ----------------
ARENA_CELLS_PER_LOOP = 6        # grid rolls toward camera 6 cells per 21 s (one per 3.5 s)
def _aa_line(v, w=1.2):
    """anti-aliased line at integer values of field v (screen-space width ~w px)."""
    gy, gx = np.gradient(v)
    fw = np.hypot(gx, gy) + 1e-6
    d = np.abs(v - np.round(v)) / fw
    return np.clip(1 - (d - w * 0.5), 0, 1)

# floating neon quiz icons for Neon Arena (edges/corners only)
_ARENA_ICONS = None
def _arena_icons():
    global _ARENA_ICONS
    if _ARENA_ICONS is None:
        from PIL import ImageFilter
        D = doodles
        spec = [  # fn, centre x, centre y, size px, rotation
            (D.qmark, 250, 210, 150, -12), (D.bulb, 520, 120, 120, 8), (D.stopwatch, 1420, 120, 120, -8),
            (D.qmark, 1690, 230, 170, 14), (D.buzzer, 140, 470, 130, 0), (D.check, 400, 400, 95, 0),
            (D.bubble, 1530, 420, 140, -6), (D.cross, 1800, 520, 95, 0), (D.trophy, 330, 640, 115, -6),
            (D.star, 1650, 650, 95, 12), (D.exclaim, 820, 90, 80, 10), (D.puzzle, 1110, 95, 95, -10),
        ]
        out = []
        for fn, x, y, size, rot in spec:
            im = fn().rotate(rot, resample=Image.BICUBIC, expand=True)
            sc = size * 1.25 / max(im.size); im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            im = im.filter(ImageFilter.MaxFilter(3))          # bolder neon line
            a = np.asarray(im, np.float32) / 255
            pad = 24; a = np.pad(a, pad)
            glow = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(11)), np.float32) / 255
            out.append((x, y, a, glow))
        _ARENA_ICONS = out
    return _ARENA_ICONS

def arena_icon_layer(ph):
    line = np.zeros((H, W), np.float32); glow = np.zeros((H, W), np.float32)
    for i, (x, y, a, g) in enumerate(_arena_icons()):
        ox = 10 * np.sin(TAU * (2 * ph + i * 0.37)); oy = 14 * np.sin(TAU * (3 * ph + i * 0.21))   # gentle float
        h, w = a.shape
        x0, y0 = int(round(x + ox - w / 2)), int(round(y + oy - h / 2))
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
        if xa >= xb or ya >= yb: continue
        line[ya:yb, xa:xb] = np.maximum(line[ya:yb, xa:xb], a[ya - y0:yb - y0, xa - x0:xb - x0])
        glow[ya:yb, xa:xb] = np.maximum(glow[ya:yb, xa:xb], g[ya - y0:yb - y0, xa - x0:xb - x0])
    return line, glow

def neon_arena(t, P):
    ph = t / DUR; name = P.get("name")
    img = stops_radial(QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF)), ph)
    light = np.float32([1, 1, 1]) * 0.45 + P["accent"] * 0.55
    yh = H * 0.70                                   # horizon
    below = Y > yh + 1
    dy = np.maximum(Y - yh, 1.0)
    z = 260.0 / dy                                   # depth
    u = (X - CX) * z / 120.0                         # world x in cells
    v = z * 2.2 + ARENA_CELLS_PER_LOOP * ph          # world depth in cells (scrolls toward camera)
    lines = np.maximum(_aa_line(u, 1.6), _aa_line(v, 1.6))
    major = np.maximum(_aa_line(u / 4, 2.4), 0)      # every 4th column brighter
    fog = smooth(0, 160, dy)                         # fade into horizon
    grid = (lines * 0.55 + major * 0.45) * fog * below
    floor = smooth(yh - 2, yh + 30, Y)
    img = img * (1 - 0.45 * floor[..., None])        # darker floor
    img = img + (light - img) * (grid * 0.65)[..., None]
    # horizon glow
    hg = np.exp(-((Y - yh) / 26) ** 2) * (0.55 + 0.45 * np.exp(-((X - CX) / (W * 0.35)) ** 2))
    img = img + (light - img) * (hg * 0.55)[..., None]
    # light beams rising from the bottom corners, crossing outward
    for bx, angs in [(-40, (-62, -78)), (W + 40, (-118, -102))]:
        by = H + 40
        ang = np.degrees(np.arctan2(Y - by, X - bx))
        for i, a in enumerate(angs):
            a0 = a + 4 * np.sin(TAU * (2 * ph + i * 0.25))
            beam = np.exp(-((ang - a0) / 2.6) ** 2) * smooth(1500, 200, np.hypot(X - bx, Y - by))
            beam *= 1 - 0.85 * np.exp(-(((X - CX) / (W * 0.25)) ** 2 + ((Y - CY) / (H * 0.3)) ** 2))
            img = img + (light - img) * (beam * 0.30)[..., None]
    # neon corner brackets
    br = np.zeros((H, W), np.float32); m, L, w = 46, 150, 3
    for cx_, cy_, sx, sy in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        hx = (np.abs(Y - cy_) < w / 2 + 0.5) & ((X - cx_) * sx >= 0) & ((X - cx_) * sx < L)
        vy = (np.abs(X - cx_) < w / 2 + 0.5) & ((Y - cy_) * sy >= 0) & ((Y - cy_) * sy < L * 0.6)
        br = np.maximum(br, (hx | vy).astype(np.float32))
    pulse = 0.75 + 0.25 * np.sin(TAU * 3 * ph)
    glow = np.asarray(Image.fromarray((br * 255).astype(np.uint8)).filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(8)), np.float32) / 255
    img = img + (light - img) * (np.clip(br + glow * 1.6, 0, 1) * 0.8 * pulse)[..., None]
    # rising particles near the sides (each wraps once per loop)
    g = np.random.default_rng(11); pt = np.zeros((H, W), np.float32)
    for _ in range(46):
        side = g.uniform() < 0.5
        x = g.uniform(30, W * 0.22) if side else g.uniform(W * 0.78, W - 30)
        y = (g.uniform(0, 1) - ph * int(g.integers(1, 3))) % 1.0 * (H + 40) - 20
        r = g.uniform(1.5, 3.5); a = g.uniform(0.3, 0.9)
        x0, x1, y0, y1 = int(max(x - 8, 0)), int(min(x + 8, W)), int(max(y - 8, 0)), int(min(y + 8, H))
        if x0 < x1 and y0 < y1:
            pt[y0:y1, x0:x1] += np.exp(-((X[y0:y1, x0:x1] - x) ** 2 + (Y[y0:y1, x0:x1] - y) ** 2) / r ** 2) * a
    img = img + (light - img) * np.clip(pt, 0, 1)[..., None] * 0.8
    ln, gl = arena_icon_layer(ph)
    flick = 0.85 + 0.15 * np.sin(TAU * 3 * ph)
    img = img + (light - img) * np.clip(gl * 1.4, 0, 1)[..., None] * 0.45 * flick
    img = img + (light - img) * ln[..., None] * 0.75 * flick
    return img

# ---------------- Design 15: Quiz Pop (dense quiz icons, centre faded) ----------------
_PMOS = None
def _pmosaic():
    global _PMOS
    if _PMOS is None:
        t = np.asarray(doodles.tile(doodles.QUIZPOP_LAYOUT), np.float32) / 255; T = doodles.TILE
        nx, ny = W // T + 4, H // T + 4
        _PMOS = Image.fromarray((np.tile(t, (ny, nx)) * 255).astype(np.uint8))
    return _PMOS

QUIZPOP_DIR = {"blue": (-1, 1),     # top-right -> bottom-left
               "purple": (1, -1),   # bottom-left -> top-right
               "orange": (1, 1),    # top-left -> bottom-right
               "pink": (-1, -1),    # bottom-right -> top-left
               "green": (1, -1)}    # bottom-left -> top-right (only 4 diagonals exist)

def quiz_pop(t, P):
    ph = t / DUR; T = doodles.TILE; name = P.get("name")
    dx, dy = QUIZPOP_DIR.get(name, (1, -1))
    m = _pmosaic().transform((W, H), Image.AFFINE, (1, 0, T * 1.2 - dx * T * ph, 0, 1, T * 1.05 - dy * T * ph), resample=Image.BICUBIC)
    pat = (np.asarray(m, np.float32) / 255)[..., None]
    img = stops_radial(QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF)), ph)
    clear = 1 - 0.75 * np.exp(-(((X - CX) / (W * 0.24)) ** 2 + ((Y - CY) / (H * 0.27)) ** 2))[..., None]   # centre stays readable
    tint = np.float32([1, 1, 1]) * 0.5 + img * 0.5
    return img + (tint - img) * pat * 0.30 * clear

# ---------------- Design 04: Diagonal Slash (sports-broadcast bands) ----------------
_SLASH_ICONS = None
def _slash_icons():
    global _SLASH_ICONS
    if _SLASH_ICONS is None:
        from PIL import ImageFilter
        D = doodles; out = []
        for fn, x, y, size, rot in [(D.bigq, 150, 150, 150, -18), (D.bulb, 360, 70, 110, -10), (D.trophy, 90, 360, 110, 8),
                                    (D.stopwatch, 1770, 930, 130, 10), (D.bigq, 1560, 1000, 120, 16), (D.star, 1830, 730, 90, -8)]:
            im = fn().rotate(rot, resample=Image.BICUBIC, expand=True)
            sc = size / max(im.size); im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            im = im.filter(ImageFilter.MaxFilter(3))
            out.append((x, y, np.asarray(im, np.float32) / 255))
        _SLASH_ICONS = out
    return _SLASH_ICONS

def diagonal_slash(t, P):
    ph = t / DUR; name = P.get("name")
    img = stops_radial(QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF)), ph)
    phi = np.radians(28); nx_, ny_ = np.cos(phi), np.sin(phi)
    slide = 40 * np.sin(TAU * ph)                                    # bands breathe in/out (1 cycle per loop)
    d = (X - CX) * nx_ + (Y - CY) * ny_                              # signed distance across the diagonal channel
    white = np.float32([1, 1, 1])
    deep = P["base"] * 0.6 + P["primary"] * 0.4
    def layer(img, edge, col, side, shade=True, gloss=True):
        e = side * (d - edge)                                        # >0 inside the band
        if shade:
            img = img * (1 - 0.35 * smooth(-40, 0, e) * (1 - smooth(0, 1, e)))[..., None]
        a = smooth(-1.0, 1.0, e)[..., None]
        img = img + (col - img) * a
        if gloss:
            img = img + (white - img) * (np.exp(-((e - 3) / 2.0) ** 2) * 0.45)[..., None]
        return img
    for side in (-1, 1):                                             # -1 = top-left corner, +1 = bottom-right corner
        o = side * slide
        # thin accent stripes ahead of the bands
        for k, off in enumerate((520, 548, 566)):
            e = np.abs(d - side * off - o)
            img = img + (white * 0.6 + P["accent"] * 0.4 - img) * (smooth(4 - k, 2 - k, e) * 0.55)[..., None]
        img = layer(img, side * 600 + o, P["secondary"] * 0.85 + P["accent"] * 0.15, side)
        img = layer(img, side * 660 + o, P["primary"], side)
        # halftone dots on the primary band, growing toward the corner
        e2 = side * (d - (side * 660 + o))
        gx, gy = (X % 18) - 9, (Y % 18) - 9
        rad = np.clip((e2 - 10) / 26, 0, 6.0)
        dots = smooth(rad + 0.8, rad - 0.8, np.hypot(gx, gy)) * (e2 > 0) * (e2 < 150)
        img = img + (white - img) * (dots * 0.18)[..., None]
        img = layer(img, side * 810 + o, deep, side)
        img = layer(img, side * 830 + o, P["accent"], side, shade=False)
        img = layer(img, side * 845 + o, deep, side, shade=False, gloss=False)
    # quiz icons inside the corner bands (white, semi-transparent, gentle bob)
    ic = np.zeros((H, W), np.float32)
    for i, (x, y, a) in enumerate(_slash_icons()):
        h, w = a.shape; oy = 8 * np.sin(TAU * (2 * ph + i * 0.3))
        x0, y0 = int(x - w / 2), int(y + oy - h / 2)
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
        if xa < xb and ya < yb:
            ic[ya:yb, xa:xb] = np.maximum(ic[ya:yb, xa:xb], a[ya - y0:yb - y0, xa - x0:xb - x0])
    img = img + (white - img) * (ic * 0.45)[..., None]
    # light sweep along the stripes once per loop
    sw = np.exp(-(((X + Y * 0.53) / (W + H) - ((ph * 1.3) % 1.3 - 0.15)) / 0.03) ** 2) * smooth(400, 700, np.abs(d))
    img = img + (white - img) * (sw * 0.18)[..., None]
    return img

# ---------------- Design 16: Icon Frame (outline icons framing a clean centre) ----------------
FRAME_STOPS = {"blue": [(0.0, "#0a7dff"), (0.45, "#0055e6"), (0.85, "#0019bc"), (1.0, "#02029a")]}
FRAME_LINE = {"blue": "#2eb6ff"}
FRAME_CLEAR, FRAME_COUNT, FRAME_OPACITY = 0.0, 135, 0.28
_FRAME = None
def _frame_sprites():
    """Poisson-style scatter of outline icons everywhere except an elliptical clean centre."""
    global _FRAME
    if _FRAME is None:
        from PIL import ImageFilter
        D = doodles; g = np.random.default_rng(16)
        big = [D.rocket2, D.trophy2, D.bulb2, D.puzzle2, D.target, D.gear, D.plane, D.palette, D.star, D.hexa, D.dash_curve, D.bigring]
        small = [D.tri, D.square, D.diamond, D.zigzag, D.xcross, D.blob, D.ring, D.sparkle, D.dot, D.dot, D.zigzag, D.tri]
        # organized layout: staggered grid, big icons and small shapes alternate like a checkerboard
        pts = []
        dx_, dy_ = 200, 172
        rows = int(H / dy_) + 2; cols = int(W / dx_) + 2
        for r in range(rows):
            for c in range(cols):
                x = c * dx_ + (dx_ / 2 if r % 2 else 0) + 30 + g.uniform(-10, 10)
                y = r * dy_ + 40 + g.uniform(-8, 8)
                if x > W + 60 or y > H + 60: continue
                isbig = (c + r // 2) % 2 == 0
                pts.append((x, y, 0, isbig))
        out = []; nb = 0
        for i, (x, y, r, isbig) in enumerate(pts):
            if isbig: fn = big[nb % len(big)]; nb += 1                   # every big icon type appears
            else: fn = small[(i * 7) % len(small)]
            size = 128 if isbig else 64
            rot = g.uniform(-18, 18)
            im = fn().rotate(rot, resample=Image.BICUBIC, expand=True)
            a = np.asarray(im, np.float32) / 255; a = np.clip((a - 0.35) / 0.65, 0, 1)      # outline only, no fill
            im = Image.fromarray((a * 255).astype(np.uint8)); im = im.crop(im.getbbox())
            if fn is D.dot: size *= 0.25
            sc = size / max(im.size); im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            stroke = 3.2 * 4.5 * sc                                    # stroke px after scaling
            k = max(1, int(round(5.0 - stroke)) + 1) | 1                # grow to ~5 px lines
            if k > 1 and fn is not D.dot: im = im.filter(ImageFilter.MaxFilter(k))
            a = np.pad(np.asarray(im, np.float32) / 255, 16)
            glow = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
            out.append(dict(x=x, y=y, a=a, glow=glow, p=g.uniform(0, 1), k=int(g.integers(1, 3)), amp=g.uniform(6, 14) if isbig else g.uniform(4, 9)))
        # halftone dot sprays in corners
        spray = np.zeros((H, W), np.float32)
        for cx_, cy_ in [(60, 90), (40, 600), (1880, 860), (1100, 30)]:
            for _ in range(120):
                rr = abs(g.normal(0, 85)); th = g.uniform(0, TAU); x, y = cx_ + rr * np.cos(th), cy_ + rr * np.sin(th) * 0.8
                rad = max(1.2, 6.5 - rr / 22)
                x0, x1, y0, y1 = int(max(x - 8, 0)), int(min(x + 8, W)), int(max(y - 8, 0)), int(min(y + 8, H))
                if x0 < x1 and y0 < y1:
                    dd = np.hypot(X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y)
                    spray[y0:y1, x0:x1] = np.maximum(spray[y0:y1, x0:x1], smooth(rad, rad - 1.2, dd))
        _FRAME = (out, spray)
    return _FRAME

def icon_frame(t, P):
    ph = t / DUR; name = P.get("name")
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = hexc(FRAME_LINE[name]) if name in FRAME_LINE else (np.float32([1, 1, 1]) * 0.35 + P["accent"] * 0.65)
    sprites, spray = _frame_sprites()
    ln = np.zeros((H, W), np.float32); gl = np.zeros((H, W), np.float32)
    for q in sprites:
        ox = q["amp"] * 0.7 * np.cos(TAU * (q["k"] * ph + q["p"])); oy = q["amp"] * np.sin(TAU * (q["k"] * ph + q["p"]))
        a, g_ = q["a"], q["glow"]; h, w = a.shape
        x0, y0 = int(round(q["x"] + ox - w / 2)), int(round(q["y"] + oy - h / 2))
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
        if xa >= xb or ya >= yb: continue
        ln[ya:yb, xa:xb] = np.maximum(ln[ya:yb, xa:xb], a[ya - y0:yb - y0, xa - x0:xb - x0])
        gl[ya:yb, xa:xb] = np.maximum(gl[ya:yb, xa:xb], g_[ya - y0:yb - y0, xa - x0:xb - x0])
    tw = 0.8 + 0.2 * np.sin(TAU * 2 * ph)
    img = img + (line_col - img) * (np.clip(gl * 1.2, 0, 1) * 0.18 * FRAME_OPACITY / 0.8)[..., None]
    img = img + (line_col - img) * (ln * FRAME_OPACITY)[..., None]
    return img

# ---- standard per-colour scroll directions (client table) ----
STD_DIR = {"blue": (-1, 1),     # top-right -> bottom-left
           "green": (1, -1),    # bottom-left -> top-right
           "purple": (1, -1),   # bottom-left -> top-right
           "orange": (1, 1),    # top-left -> bottom-right
           "pink": (-1, -1)}    # bottom-right -> top-left

# Icon Frame as a seamless scrolling tile (organized 6 x 4 staggered grid)
FT_COLS, FT_ROWS, FT_DX, FT_DY = 6, 4, 200, 172
FT_W, FT_H = FT_COLS * FT_DX, FT_ROWS * FT_DY
_FTILE = None
def _frame_tile():
    global _FTILE
    if _FTILE is None:
        from PIL import ImageFilter
        D = doodles; g = np.random.default_rng(16)
        big = [D.rocket2, D.trophy2, D.bulb2, D.puzzle2, D.target, D.gear, D.plane, D.palette, D.star, D.hexa, D.dash_curve, D.bigring]
        small = [D.tri, D.square, D.xcross, D.zigzag, D.blob, D.ring, D.diamond, D.sparkle, D.tri, D.zigzag, D.square, D.xcross]
        tile = np.zeros((FT_H, FT_W), np.float32); nb = ns = 0
        for r in range(FT_ROWS):
            for c in range(FT_COLS):
                x = c * FT_DX + (FT_DX / 2 if r % 2 else 0) + g.uniform(-10, 10)
                y = r * FT_DY + FT_DY / 2 + g.uniform(-8, 8)
                isbig = (c + r // 2) % 2 == 0
                if isbig: fn = big[nb % len(big)]; nb += 1
                else: fn = small[ns % len(small)]; ns += 1
                size = 128 if isbig else 64
                im = fn().rotate(g.uniform(-18, 18), resample=Image.BICUBIC, expand=True)
                a = np.clip((np.asarray(im, np.float32) / 255 - 0.35) / 0.65, 0, 1)
                im = Image.fromarray((a * 255).astype(np.uint8)); im = im.crop(im.getbbox())
                sc = size / max(im.size); im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
                k = max(1, int(round(5.0 - 3.2 * 4.5 * sc)) + 1) | 1
                if k > 1: im = im.filter(ImageFilter.MaxFilter(k))
                a = np.asarray(im, np.float32) / 255; h, w = a.shape
                x0, y0 = int(x - w / 2), int(y - h / 2)
                for ox in (-FT_W, 0, FT_W):                     # wrap so the tile repeats seamlessly
                    for oy in (-FT_H, 0, FT_H):
                        X0, Y0 = x0 + ox, y0 + oy
                        xa, ya, xb, yb = max(X0, 0), max(Y0, 0), min(X0 + w, FT_W), min(Y0 + h, FT_H)
                        if xa < xb and ya < yb:
                            tile[ya:yb, xa:xb] = np.maximum(tile[ya:yb, xa:xb], a[ya - Y0:yb - Y0, xa - X0:xb - X0])
        nx, ny = W // FT_W + 4, H // FT_H + 4
        mos = np.tile(tile, (ny, nx))
        glow = np.asarray(Image.fromarray((mos * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
        _FTILE = (Image.fromarray((mos * 255).astype(np.uint8)), Image.fromarray((glow * 255).astype(np.uint8)))
    return _FTILE

def icon_frame_scroll(t, P):
    ph = t / DUR; name = P.get("name")
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = hexc(FRAME_LINE[name]) if name in FRAME_LINE else (np.float32([1, 1, 1]) * 0.35 + P["accent"] * 0.65)
    dx, dy = STD_DIR.get(name, (-1, 1))
    c, f = FT_W * 1.2 - dx * FT_W * ph, FT_H * 1.05 - dy * FT_H * ph
    mos, glow = _frame_tile()
    ln = np.asarray(mos.transform((W, H), Image.AFFINE, (1, 0, c, 0, 1, f), resample=Image.BICUBIC), np.float32) / 255
    gl = np.asarray(glow.transform((W, H), Image.AFFINE, (1, 0, c, 0, 1, f), resample=Image.BICUBIC), np.float32) / 255
    img = img + (line_col - img) * (np.clip(gl * 1.2, 0, 1) * 0.18 * FRAME_OPACITY / 0.8)[..., None]
    img = img + (line_col - img) * (ln * FRAME_OPACITY)[..., None]
    return img

# ---------------- generic organized scrolling tile (used by Pet Pals and later designs) ----------------
_TILES = {}
def build_tile(key, big, small, cols=6, rows=4, dx=200, dy=172, big_size=128, small_size=64, rot=18, seed=17, fill_icons=(), size_scale=None, stroke=5.0, no_dilate=()):
    """Staggered-grid tile; returns (mosaic, glow, tile_w, tile_h). Icons listed in fill_icons keep their solid fill."""
    if key in _TILES: return _TILES[key]
    from PIL import ImageFilter
    g = np.random.default_rng(seed); tw, th = cols * dx, rows * dy
    tile = np.zeros((th, tw), np.float32); nb = ns = 0
    for r in range(rows):
        for c in range(cols):
            x = c * dx + (dx / 2 if r % 2 else 0) + g.uniform(-10, 10); y = r * dy + dy / 2 + g.uniform(-8, 8)
            isbig = (c + r // 2) % 2 == 0
            if isbig: fn = big[nb % len(big)]; nb += 1
            else: fn = small[ns % len(small)]; ns += 1
            size = (big_size if isbig else small_size) * (size_scale or {}).get(fn, 1.0)
            im = fn().rotate(g.uniform(-rot, rot), resample=Image.BICUBIC, expand=True)
            a = np.asarray(im, np.float32) / 255
            if fn not in fill_icons: a = np.clip((a - 0.35) / 0.65, 0, 1)
            im = Image.fromarray((a * 255).astype(np.uint8)); im = im.crop(im.getbbox())
            sc = size / max(im.size); im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            k = max(1, int(round(stroke - 3.2 * 4.5 * sc)) + 1) | 1
            dil_skip = no_dilate if no_dilate else fill_icons
            if k > 1 and fn not in dil_skip: im = im.filter(ImageFilter.MaxFilter(k))
            a = np.asarray(im, np.float32) / 255; h, w = a.shape
            x0, y0 = int(x - w / 2), int(y - h / 2)
            for ox in (-tw, 0, tw):
                for oy in (-th, 0, th):
                    X0, Y0 = x0 + ox, y0 + oy
                    xa, ya, xb, yb = max(X0, 0), max(Y0, 0), min(X0 + w, tw), min(Y0 + h, th)
                    if xa < xb and ya < yb:
                        tile[ya:yb, xa:xb] = np.maximum(tile[ya:yb, xa:xb], a[ya - Y0:yb - Y0, xa - X0:xb - X0])
    mos = np.tile(tile, (H // th + 4, W // tw + 4))
    glow = np.asarray(Image.fromarray((mos * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    _TILES[key] = (Image.fromarray((mos * 255).astype(np.uint8)), Image.fromarray((glow * 255).astype(np.uint8)), tw, th)
    return _TILES[key]

def scroll_tile_layer(key_tuple, ph, name):
    mos, glow, tw, th = key_tuple
    dx, dy = STD_DIR.get(name, (-1, 1))
    c, f = tw * 1.2 - dx * tw * ph, th * 1.05 - dy * th * ph
    ln = np.asarray(mos.transform((W, H), Image.AFFINE, (1, 0, c, 0, 1, f), resample=Image.BICUBIC), np.float32) / 255
    gl = np.asarray(glow.transform((W, H), Image.AFFINE, (1, 0, c, 0, 1, f), resample=Image.BICUBIC), np.float32) / 255
    return ln, gl

# ---------------- Design 17: Pet Pals ----------------
PET_STOPS = {"blue": [(0.0, "#3de1fd"), (0.145, "#2ecefc"), (0.29, "#18b4fd"), (0.454, "#018afd"), (0.636, "#0170f8"),
                      (0.78, "#005bf1"), (0.908, "#0047ec"), (1.0, "#003de9")]}   # measured from client reference
PET_LINE = {"blue": "#7fe6ff"}
PET_OPACITY = 0.32
def pet_pals(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    tl = build_tile("pets", [D.dog, D.cat, D.bear, D.bunny], [D.paw, D.bone, D.dot, D.paw, D.bone, D.dot],
                    big_size=150, small_size=70, rot=14, fill_icons=(D.paw, D.dot), size_scale={D.dot: 0.32, D.bone: 1.45})
    img = stops_radial(PET_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph, yscale=1.31 if name in PET_STOPS else 1.0)
    line_col = hexc(PET_LINE[name]) if name in PET_LINE else (np.float32([1, 1, 1]) * 0.45 + P["accent"] * 0.55)
    ln, gl = scroll_tile_layer(tl, ph, name)
    img = img + (line_col - img) * (np.clip(gl * 1.2, 0, 1) * 0.06)[..., None]
    img = img + (line_col - img) * (ln * PET_OPACITY)[..., None]
    return img

# ---------------- Design 18: Dream Home ----------------
HOME_OPACITY = 0.32
def dream_home(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    # compact 4 x 2 tile -> shorter repeat distance -> slower scroll (~41 px/s) while still seamless
    tl = build_tile("home2", [D.house, D.armchair, D.picture_hang, D.plant],
                    [D.lamp, D.sparkle4, D.picture, D.dot],
                    cols=4, rows=2, big_size=135, small_size=46, rot=0, seed=18,
                    fill_icons=(D.lamp, D.sparkle4, D.dot, D.armchair, D.house),
                    size_scale={D.dot: 0.4, D.lamp: 2.9, D.picture: 2.6}, stroke=7.0, no_dilate=(D.dot, D.sparkle4, D.lamp))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln, gl = scroll_tile_layer(tl, ph, name)
    img = img + (line_col - img) * (ln * HOME_OPACITY)[..., None]
    return img

# ---------------- even lattice layout (equal icon size + equal spacing, like client reference) ----------------
_LAT = {}
def _prep_icon(fn, target, stroke, keep_fill, rot):
    from PIL import ImageFilter
    im = fn().rotate(rot, resample=Image.BICUBIC, expand=True)
    a = np.asarray(im, np.float32) / 255
    if not keep_fill: a = np.clip((a - 0.35) / 0.65, 0, 1)
    im = Image.fromarray((a * 255).astype(np.uint8)); im = im.crop(im.getbbox())
    w0, h0 = im.size
    sc = target / np.sqrt(w0 * h0)                      # equal visual size (area based)
    sc = min(sc, target * 1.35 / max(w0, h0))            # but never too long
    im = im.resize((max(1, int(w0 * sc)), max(1, int(h0 * sc))), Image.LANCZOS)
    k = max(1, int(round(stroke - 3.2 * 4.5 * sc)) + 1) | 1
    if k > 1 and stroke > 0: im = im.filter(ImageFilter.MaxFilter(k))
    return np.asarray(im, np.float32) / 255

def build_lattice(key, icons, smalls, dx=220, dy=190, size=118, small_size=30, rot=10, stroke=7.0, fill=(), seed=21):
    """Big icons on a regular grid; type = (col + row) mod n, so each diagonal shares a type and neighbours differ.
    Smalls sit exactly at the centre of every 4 icons. Tile = n*dx by n*dy, invariant under (dx, -dy)."""
    if key in _LAT: return _LAT[key]
    n = len(icons); tw, th = n * dx, n * dy
    tile = np.zeros((th, tw), np.float32); g = np.random.default_rng(seed)
    sprites = {fn: _prep_icon(fn, size, stroke, fn in fill, 0) for fn in icons}
    rots = [g.uniform(-rot, rot) for _ in range(n)]
    sprites = {fn: _prep_icon(fn, size, stroke, fn in fill, rots[i]) for i, fn in enumerate(icons)}
    small_spr = [_prep_icon(fn, small_size, 0, True, 0) for fn in smalls]
    def put(a, x, y):
        h, w = a.shape; x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
        for ox in (-tw, 0, tw):
            for oy in (-th, 0, th):
                X0, Y0 = x0 + ox, y0 + oy
                xa, ya, xb, yb = max(X0, 0), max(Y0, 0), min(X0 + w, tw), min(Y0 + h, th)
                if xa < xb and ya < yb:
                    tile[ya:yb, xa:xb] = np.maximum(tile[ya:yb, xa:xb], a[ya - Y0:yb - Y0, xa - X0:xb - X0])
    for r in range(n):
        for c in range(n):
            put(sprites[icons[(c + r) % n]], c * dx + dx / 2, r * dy + dy / 2)
            put(small_spr[(c + r) % len(small_spr)], c * dx + dx, r * dy + dy)
    mos = np.tile(tile, (H // th + 4, W // tw + 4))
    _LAT[key] = (Image.fromarray((mos * 255).astype(np.uint8)), tw, th, dx, dy)
    return _LAT[key]

# scroll vectors in grid steps per 21 s loop (all are symmetries of the lattice -> seamless)
LAT_DIR = {"blue": (-2, 2),     # top-right -> bottom-left   (~28 px/s)
           "green": (2, -2),    # bottom-left -> top-right
           "purple": (2, -2),   # bottom-left -> top-right
           "orange": (3, 2),    # top-left -> bottom-right   (~36 px/s)
           "pink": (-3, -2)}    # bottom-right -> top-left
def lattice_layer(lat, ph, name, dirs=None):
    mos, tw, th, dx, dy = lat
    sx, sy = (dirs or LAT_DIR).get(name, (-2, 2))
    c, f = tw * 1.2 - sx * dx * ph, th * 1.05 - sy * dy * ph
    return np.asarray(mos.transform((W, H), Image.AFFINE, (1, 0, c, 0, 1, f), resample=Image.BICUBIC), np.float32) / 255

# ---------------- Design 19: Snack Attack (food icons) ----------------
SNACK_OPACITY = 0.10
# shuffled per-colour motion for this design (each colour moves differently; grid steps per 21 s loop)
SNACK_DIR = {"blue": (-3, -2),    # ↖ bottom-right -> top-left
             "green": (3, 2),     # ↘ top-left -> bottom-right
             "purple": (-2, 2),   # ↙ top-right -> bottom-left
             "orange": (2, -2),   # ↗ bottom-left -> top-right
             "pink": (0, -5)}     # ↑ bottom -> top
def _PIZZA_SMALL(): return doodles.pizza()      # separate handle so the small-slot pizza can be sized on its own
def snack_attack(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    lat = build_lattice("snack-lat", [D.burger, D.pizza, D.fries, D.hotdog, D.sandwich], [D.star5, D.dot],
                        dx=220, dy=190, size=112, small_size=26, rot=10, stroke=7.0,
                        fill=(D.burger, D.pizza, D.fries, D.hotdog, D.sandwich))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln = lattice_layer(lat, ph, name, SNACK_DIR)
    return img + (line_col - img) * (ln * SNACK_OPACITY)[..., None]

# ---------------- Design 20: Sound Wave (music & sound icons, even lattice) ----------------
SOUND_OPACITY = 0.12
SOUND_DIR = {"blue": (3, 2),      # ↘ top-left -> bottom-right
             "green": (0, -5),    # ↑ bottom -> top
             "purple": (-3, -2),  # ↖ bottom-right -> top-left
             "orange": (-2, 2),   # ↙ top-right -> bottom-left
             "pink": (2, -2)}     # ↗ bottom-left -> top-right
def sound_wave(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.headphones2, D.notes, D.mic, D.speaker, D.vinyl]
    lat = build_lattice("sound-lat", icons, [D.star5, D.dot], dx=220, dy=190, size=112, small_size=26, rot=10, stroke=7.0, fill=tuple(icons))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln = lattice_layer(lat, ph, name, SOUND_DIR)
    return img + (line_col - img) * (ln * SOUND_OPACITY)[..., None]

# ---------------- Design 21: World Explorer (travel & geography, even lattice) ----------------
WORLD_OPACITY = 0.12
WORLD_DIR = {"blue": (2, -2),     # ↗ bottom-left -> top-right
             "green": (-2, 2),    # ↙ top-right -> bottom-left
             "purple": (0, 5),    # ↓ top -> bottom
             "orange": (-3, -2),  # ↖ bottom-right -> top-left
             "pink": (3, 2)}      # ↘ top-left -> bottom-right
def world_explorer(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.globe, D.airplane, D.compass, D.pin, D.suitcase]
    lat = build_lattice("world-lat", icons, [D.star5, D.dot], dx=220, dy=190, size=112, small_size=26, rot=10, stroke=7.0, fill=tuple(icons))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln = lattice_layer(lat, ph, name, WORLD_DIR)
    return img + (line_col - img) * (ln * WORLD_OPACITY)[..., None]

# ---------------- Design 22: Science Lab (even lattice) ----------------
LAB_OPACITY = 0.12
LAB_DIR = {"blue": (0, -5),      # ↑ bottom -> top
           "green": (3, 2),      # ↘ top-left -> bottom-right
           "purple": (2, -2),    # ↗ bottom-left -> top-right
           "orange": (0, 5),     # ↓ top -> bottom
           "pink": (-2, 2)}      # ↙ top-right -> bottom-left
def science_lab(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.atom, D.flask, D.microscope, D.dna, D.magnet]
    lat = build_lattice("lab-lat", icons, [D.star5, D.dot], dx=220, dy=190, size=112, small_size=26, rot=10, stroke=7.0, fill=tuple(icons))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln = lattice_layer(lat, ph, name, LAB_DIR)
    return img + (line_col - img) * (ln * LAB_OPACITY)[..., None]

# ---------------- Design 23: Culinary Risk (food science & culinary risks, even lattice) ----------------
RISK_OPACITY = 0.12
RISK_DIR = {"blue": (-2, 2),     # ↙ top-right -> bottom-left
            "green": (0, -5),    # ↑ bottom -> top
            "purple": (3, 2),    # ↘ top-left -> bottom-right
            "orange": (2, -2),   # ↗ bottom-left -> top-right
            "pink": (0, 5)}      # ↓ top -> bottom
def culinary_risk(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.chili, D.mushroom, D.pufferfish, D.thermometer, D.flame]
    lat = build_lattice("risk-lat", icons, [D.star5, D.dot], dx=220, dy=190, size=112, small_size=26, rot=10, stroke=7.0, fill=tuple(icons))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln = lattice_layer(lat, ph, name, RISK_DIR)
    return img + (line_col - img) * (ln * RISK_OPACITY)[..., None]

# ---------------- Design 24: Car Quiz (generic car icons, no brand logos; even lattice) ----------------
CAR_OPACITY = 0.12
CAR_DIR = {"blue": (0, 5),      # ↓ top -> bottom
           "green": (-3, -2),   # ↖ bottom-right -> top-left
           "purple": (-2, 2),   # ↙ top-right -> bottom-left
           "orange": (3, 2),    # ↘ top-left -> bottom-right
           "pink": (2, -2)}     # ↗ bottom-left -> top-right
def car_quiz(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.car, D.steering, D.tyre, D.carkey, D.speedo]
    lat = build_lattice("car-lat", icons, [D.star5, D.dot], dx=220, dy=190, size=112, small_size=26, rot=8, stroke=7.0, fill=tuple(icons))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln = lattice_layer(lat, ph, name, CAR_DIR)
    return img + (line_col - img) * (ln * CAR_OPACITY)[..., None]

# ---------------- Design 25: Bible Quiz (no cross symbol; even lattice) ----------------
BIBLE_OPACITY = 0.12
BIBLE_DIR = {"blue": (2, -2),     # ↗ bottom-left -> top-right
             "green": (0, 5),     # ↓ top -> bottom
             "purple": (0, -5),   # ↑ bottom -> top
             "orange": (-2, 2),   # ↙ top-right -> bottom-left
             "pink": (-3, -2)}    # ↖ bottom-right -> top-left
def bible_quiz(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.openbook, D.dove, D.oillamp, D.scroll, D.ark]
    lat = build_lattice("bible-lat", icons, [D.star5, D.dot], dx=220, dy=190, size=112, small_size=26, rot=8, stroke=7.0, fill=tuple(icons))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln = lattice_layer(lat, ph, name, BIBLE_DIR)
    return img + (line_col - img) * (ln * BIBLE_OPACITY)[..., None]

# ---------------- Design 26: Movie Lover (cinema icons; even lattice) ----------------
MOVIE_OPACITY = 0.12
MOVIE_DIR = {"blue": (-3, -2),    # ↖ bottom-right -> top-left
             "green": (2, -2),    # ↗ bottom-left -> top-right
             "purple": (0, 5),    # ↓ top -> bottom
             "orange": (0, -5),   # ↑ bottom -> top
             "pink": (3, 2)}      # ↘ top-left -> bottom-right
def movie_lover(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.clapper, D.reel, D.popcorn, D.moviecam, D.ticket]
    lat = build_lattice("movie-lat", icons, [D.star5, D.dot], dx=220, dy=190, size=112, small_size=26, rot=8, stroke=7.0, fill=tuple(icons))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln = lattice_layer(lat, ph, name, MOVIE_DIR)
    return img + (line_col - img) * (ln * MOVIE_OPACITY)[..., None]

# ---------------- Design 27: Football Star (generic football icons; even lattice) ----------------
FOOT_OPACITY = 0.05
FOOT_DIR = {"pitch": (2, -2),     # ↗ bottom-left -> top-right
            "navy": (3, 2),       # ↘ top-left -> bottom-right
            "ember": (-3, -2),    # ↖ bottom-right -> top-left
            "blue": (3, 2),       # ↘ top-left -> bottom-right
            "green": (0, 5),      # ↓ top -> bottom
            "purple": (-3, -2),   # ↖ bottom-right -> top-left
            "orange": (2, -2),    # ↗ bottom-left -> top-right
            "pink": (0, -5)}      # ↑ bottom -> top
PITCH_STOPS = [(0.0, "#1f7a34"), (0.35, "#17602a"), (0.7, "#0e401b"), (1.0, "#061f0c")]
NAVY_STOPS = [(0.0, "#1d4596"), (0.35, "#153476"), (0.7, "#0c2150"), (1.0, "#050e29")]
EMBER_STOPS = [(0.0, "#8f3d0d"), (0.35, "#6e2d08"), (0.7, "#461c05"), (1.0, "#1e0b02")]
STADIUM = {"pitch": (PITCH_STOPS, [0.85, 1.0, 0.85]), "navy": (NAVY_STOPS, [0.80, 0.90, 1.0]), "ember": (EMBER_STOPS, [1.0, 0.88, 0.75])}
_BOKEH_TOP = None
def _pitch_extras():
    """mowed-grass stripes (static) + floodlight bokeh positions."""
    global _BOKEH_TOP
    if _BOKEH_TOP is None:
        stripes = (((X // 128) % 2) * 2 - 1).astype(np.float32)                    # alternating bands
        fade = smooth(0.15, 0.75, Y / H)                                            # stronger lower down (pitch)
        g = np.random.default_rng(27)
        bk = [(g.uniform(80, W - 80), g.uniform(20, 300), g.uniform(40, 110), g.uniform(0.25, 0.6), g.uniform(0, 1)) for _ in range(14)]
        _BOKEH_TOP = (stripes * fade, bk)
    return _BOKEH_TOP

def football_star(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.football, D.jersey, D.boot, D.goal, D.crest]
    lat = build_lattice("foot-lat", icons, [D.star5, D.dot], dx=220, dy=190, size=112, small_size=26, rot=8, stroke=7.0, fill=tuple(icons))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    if name in STADIUM:
        stops_, tint_ = STADIUM[name]; tint_ = np.float32(tint_)
        img = stops_radial(stops_, ph, yscale=1.2)
        img = img * (0.72 + 0.28 * smooth(0.0, 0.6, Y / H))[..., None]             # darker top (stadium)
        stripes, bk = _pitch_extras()
        img = img * (1 + 0.045 * stripes)[..., None]
        glow = np.zeros((H, W), np.float32)
        for x, y, r, a, p0 in bk:                                                  # soft floodlight bokeh, gentle twinkle
            tw = 0.7 + 0.3 * np.sin(TAU * (2 * ph + p0))
            glow += np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (r * r)) * a * tw
        img = img + (tint_ - img) * (np.clip(glow, 0, 1) * 0.10)[..., None]
        line_col = tint_
    ln = lattice_layer(lat, ph, name, FOOT_DIR)
    return img + (line_col - img) * (ln * FOOT_OPACITY)[..., None]

# ---------------- Design 28: Christmas Feast (Christmas food; even lattice) ----------------
XMAS_OPACITY = 0.05
XMAS_STOPS = {"xred": [(0.0, "#c21f32"), (0.4, "#951426"), (0.75, "#600b17"), (1.0, "#2c0409")],
              "xgreen": [(0.0, "#22803f"), (0.4, "#17602f"), (0.75, "#0d3d1f"), (1.0, "#04190d")],
              "xorange": [(0.0, "#f9b95c"), (0.22, "#f1a450"), (0.44, "#d87a3a"), (0.65, "#c25122"), (0.86, "#aa2d11"), (1.0, "#9c1d0f")]}   # measured from client reference
XMAS_LINE = {"xred": [1.0, 0.94, 0.86], "xgreen": [1.0, 0.95, 0.82], "xorange": [1.0, 0.88, 0.72]}
XMAS_DIR = {"xred": (3, 2),       # ↘ top-left -> bottom-right
            "xgreen": (-2, 2),    # ↙ top-right -> bottom-left
            "xorange": (2, -2),   # ↗ bottom-left -> top-right
            "blue": (3, 2),       # ↘ top-left -> bottom-right
            "green": (-2, 2),     # ↙ top-right -> bottom-left
            "purple": (0, -5),    # ↑ bottom -> top
            "orange": (-3, -2),   # ↖ bottom-right -> top-left
            "pink": (0, 5)}       # ↓ top -> bottom
def christmas_feast(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.gingerbread, D.candycane, D.pudding, D.turkeyleg, D.cocoa]
    lat = build_lattice("xmas-lat", icons, [D.star5, D.snowflake], dx=220, dy=190, size=112, small_size=30, rot=8, stroke=7.0, fill=tuple(icons))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    if name in XMAS_STOPS:
        img = stops_radial(XMAS_STOPS[name], ph, yscale=1.0 if name == "xorange" else 1.2)
        line_col = np.float32(XMAS_LINE[name])
    ln = lattice_layer(lat, ph, name, XMAS_DIR)
    return img + (line_col - img) * (ln * XMAS_OPACITY)[..., None]

# ---------------- Design 29: Birthday Guess ("Guess when they were born"; even lattice) ----------------
BDAY_OPACITY = 0.12
BDAY_DIR = {"blue": (-2, 2),      # ↙ top-right -> bottom-left
            "green": (0, -5),     # ↑ bottom -> top
            "purple": (3, 2),     # ↘ top-left -> bottom-right
            "orange": (-3, -2),   # ↖ bottom-right -> top-left
            "pink": (2, -2)}      # ↗ bottom-left -> top-right
def birthday_guess(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.cake, D.calendar, D.balloon, D.hourglass, D.gift]
    lat = build_lattice("bday-lat", icons, [D.star5, D.sparkle4], dx=220, dy=190, size=112, small_size=30, rot=8, stroke=7.0, fill=tuple(icons))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln = lattice_layer(lat, ph, name, BDAY_DIR)
    return img + (line_col - img) * (ln * BDAY_OPACITY)[..., None]

# ---------------- Design 30: Flag Finder ("Guess the country by flag"; even lattice, generic flags) ----------------
FLAG_OPACITY = 0.12
FLAG_DIR = {"blue": (3, 2),       # ↘ top-left -> bottom-right
            "green": (2, -2),     # ↗ bottom-left -> top-right
            "purple": (0, 5),     # ↓ top -> bottom
            "orange": (-2, 2),    # ↙ top-right -> bottom-left
            "pink": (-3, -2)}     # ↖ bottom-right -> top-left
def flag_finder(t, P):
    ph = t / DUR; name = P.get("name"); D = doodles
    icons = [D.waveflag, D.globe, D.pennant, D.flagmap, D.bunting]
    lat = build_lattice("flag-lat", icons, [D.star5, D.sparkle4], dx=220, dy=190, size=112, small_size=30, rot=8, stroke=7.0, fill=(D.waveflag, D.pennant, D.flagmap))
    img = stops_radial(FRAME_STOPS.get(name, QUIZ_STOPS.get(name, DOODLE_STOPS.get(name, PURPLE_REF))), ph)
    line_col = np.float32([1, 1, 1]) * 0.45 + (hexc(FRAME_LINE[name]) if name in FRAME_LINE else P["accent"]) * 0.55
    ln = lattice_layer(lat, ph, name, FLAG_DIR)
    return img + (line_col - img) * (ln * FLAG_OPACITY)[..., None]

DESIGNS = {"hex-pulse": hex_pulse, "radar-rings": radar_rings, "geo-tiles": geo_tiles, "doodle-play": doodle_play, "quiz-doodles": quiz_doodles, "spotlight-stage": spotlight_stage, "neon-arena": neon_arena, "quiz-pop": quiz_pop, "diagonal-slash": diagonal_slash, "icon-frame": icon_frame_scroll, "icon-frame-float": icon_frame, "pet-pals": pet_pals, "dream-home": dream_home, "snack-attack": snack_attack, "sound-wave": sound_wave, "world-explorer": world_explorer, "science-lab": science_lab, "culinary-risk": culinary_risk, "car-quiz": car_quiz, "bible-quiz": bible_quiz, "movie-lover": movie_lover, "football-star": football_star, "christmas-feast": christmas_feast, "birthday-guess": birthday_guess, "flag-finder": flag_finder,
           "bokeh-sparkle": lambda t, P: bokeh_sparkle(t, P, canva_radial(P["c0"], P["c1"]) if "c0" in P else backdrop(P))}

def frame(design, color, t):
    P = pal(color)
    img = DESIGNS[design](t, P)
    vig = 1 if ('stops' in P or design in ('doodle-play', 'quiz-doodles', 'spotlight-stage', 'neon-arena', 'quiz-pop', 'diagonal-slash', 'icon-frame', 'icon-frame-float', 'pet-pals', 'dream-home', 'snack-attack', 'sound-wave', 'world-explorer', 'science-lab', 'culinary-risk', 'car-quiz', 'bible-quiz', 'movie-lover', 'football-star', 'christmas-feast', 'birthday-guess', 'flag-finder')) else 1 - 0.28 * smooth(0.55, 1.15, np.hypot((X - CX) / (W / 2), (Y - CY) / (H / 2)))[..., None]
    img = np.clip(img * vig + GRAIN, 0, 1)
    return (img * 255 + 0.5).astype(np.uint8)

if __name__ == "__main__":
    a = sys.argv
    design, color, out = a[1], a[2], a[3]
    if "--frame" in a:
        from PIL import Image
        Image.fromarray(frame(design, color, float(a[a.index("--frame") + 1]))).save(a[a.index("--frame") + 2]); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(FPS * DUR):
        p.stdin.write(frame(design, color, i / FPS).tobytes())
    p.stdin.close(); p.wait()
