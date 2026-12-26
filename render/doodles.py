"""Line-art 'doodle' gaming icon tile (original drawings, no text)."""
import math, numpy as np
from PIL import Image, ImageDraw

SS = 4.5          # px per layout unit while drawing (3x supersample x 1.5 scale)
LW = 3.2          # line width at 1x

from PIL import ImageFilter
def _canvas(sz):
    im = Image.new("L", (int(sz * SS), int(sz * SS)), 0); return im, ImageDraw.Draw(im)

def _ln(d, pts, w=LW, v=255):
    pts = [(x * SS, y * SS) for x, y in pts]
    d.line(pts, fill=v, width=int(w * SS), joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = w * SS / 2; d.ellipse([x - r, y - r, x + r, y + r], fill=v)

def _rr(d, box, r, w=LW, fill=None, v=255):
    b = [c * SS for c in box]
    d.rounded_rectangle(b, radius=r * SS, outline=v, width=int(w * SS), fill=fill)

def _el(d, box, w=LW, fill=None, v=255):
    d.ellipse([c * SS for c in box], outline=v, width=int(w * SS), fill=fill)

def _poly(d, pts, w=LW, fill=None, v=255):
    p = [(x * SS, y * SS) for x, y in pts]
    if fill is not None: d.polygon(p, fill=fill)
    _ln(d, pts + [pts[0]], w, v)

def _arc(d, box, a0, a1, w=LW, v=255):
    d.arc([c * SS for c in box], a0, a1, fill=v, width=int(w * SS))

def _arcp(d, cx, cy, rx, ry, a0, a1, w=LW):
    n = 40; _ln(d, [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], w)

def _outline_shape(im, shape, w=LW):
    """shape: L image of a filled union -> paste soft fill + clean outline."""
    k = int(w * SS) | 1
    inner = shape.filter(ImageFilter.MinFilter(k))
    sa, ia = np.asarray(shape, np.float32), np.asarray(inner, np.float32)
    out = np.maximum(np.asarray(im, np.float32), np.maximum(sa - ia, ia * F / 255))
    return Image.fromarray(out.astype(np.uint8))

def _curve(d, p0, p1, p2, p3, w=LW):
    pts = []
    for i in range(41):
        t = i / 40; u = 1 - t
        pts.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    _ln(d, pts, w)

F = 70   # soft fill level for 'filled' doodles

def gamepad():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.rounded_rectangle([20 * SS, 48 * SS, 140 * SS, 98 * SS], radius=25 * SS, fill=255)
    ds.ellipse([12 * SS, 62 * SS, 62 * SS, 128 * SS], fill=255); ds.ellipse([98 * SS, 62 * SS, 148 * SS, 128 * SS], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(42, 62), (42, 88)]); _ln(d, [(29, 75), (55, 75)])
    for (x, y) in [(115, 64), (127, 75), (103, 75), (115, 86)]: _el(d, [x - 5, y - 5, x + 5, y + 5])
    _ln(d, [(70, 74), (77, 74)]); _ln(d, [(84, 74), (91, 74)])
    _curve(d, (80, 48), (80, 25), (120, 35), (140, 12))
    return im

def headphones():
    im, d = _canvas(160)
    _arcp(d, 80, 75, 54, 56, 180, 360)
    _rr(d, [18, 72, 46, 128], 12, fill=F); _rr(d, [114, 72, 142, 128], 12, fill=F)
    _el(d, [24, 86, 40, 114]); _el(d, [120, 86, 136, 114])
    _curve(d, (32, 128), (30, 145), (55, 150), (70, 140)); _el(d, [68, 134, 80, 146], fill=255)
    return im

def trophy():
    im, d = _canvas(160)
    _poly(d, [(45, 25), (115, 25), (108, 80), (80, 95), (52, 80)], fill=F)
    _arc(d, [22, 30, 58, 70], 90, 270); _arc(d, [102, 30, 138, 70], 270, 90)
    _ln(d, [(80, 95), (80, 120)]); _rr(d, [55, 120, 105, 138], 4)
    _poly(d, [(80, 42), (85, 54), (97, 54), (88, 62), (91, 74), (80, 67), (69, 74), (72, 62), (63, 54), (75, 54)])
    return im

def joystick():
    im, d = _canvas(160)
    _rr(d, [35, 105, 125, 135], 10, fill=F)
    _ln(d, [(80, 105), (80, 50)]); _el(d, [62, 22, 98, 58], fill=F)
    _el(d, [100, 112, 114, 126]); _arc(d, [70, 25, 92, 47], 200, 260)
    return im

def handheld():
    im, d = _canvas(160)
    _rr(d, [42, 10, 118, 150], 12, fill=F)
    _rr(d, [52, 22, 108, 72], 4)
    _ln(d, [(62, 98), (62, 118)]); _ln(d, [(52, 108), (72, 108)])
    _el(d, [90, 96, 102, 108]); _el(d, [100, 110, 112, 122])
    _ln(d, [(70, 136), (78, 132)]); _ln(d, [(84, 136), (92, 132)])
    _ln(d, [(60, 40), (75, 30)]); _ln(d, [(60, 52), (88, 32)])
    return im

def bolt():
    im, d = _canvas(120)
    _poly(d, [(62, 8), (30, 64), (56, 64), (42, 112), (90, 46), (62, 46), (78, 8)], fill=F)
    return im

def heart():
    im, d = _canvas(100)
    pts = []
    for i in range(60):
        t = i / 60 * 2 * math.pi
        pts.append((50 + 2.2 * 16 * math.sin(t) ** 3, 48 - 2.2 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    _poly(d, pts)
    return im

def play():
    im, d = _canvas(130)
    _el(d, [12, 12, 118, 118]); _poly(d, [(52, 40), (52, 90), (92, 65)], fill=F)
    _arc(d, [24, 24, 106, 106], 200, 250)
    return im

def star():
    im, d = _canvas(110)
    p = []
    for i in range(10):
        r = 46 if i % 2 == 0 else 20; a = -math.pi / 2 + i * math.pi / 5
        p.append((55 + r * math.cos(a), 57 + r * math.sin(a)))
    _poly(d, p); return im

def dpad():
    im, d = _canvas(130)
    a, b = 45, 85
    _poly(d, [(a, 12), (b, 12), (b, a), (118, a), (118, b), (b, b), (b, 118), (a, 118), (a, b), (12, b), (12, a), (a, a)], fill=F)
    _el(d, [56, 56, 74, 74])
    return im

def arrow():
    im, d = _canvas(120)
    _ln(d, [(100, 60), (20, 60)]); _ln(d, [(45, 35), (20, 60), (45, 85)])
    for x in (105, 115): pass
    return im

def vr():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.rounded_rectangle([20 * SS, 45 * SS, 150 * SS, 115 * SS], radius=26 * SS, fill=255)
    ds.ellipse([62 * SS, 96 * SS, 108 * SS, 136 * SS], fill=0)          # nose notch
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _rr(d, [34, 58, 78, 98], 14); _rr(d, [92, 58, 136, 98], 14)
    _ln(d, [(20, 72), (6, 66)]); _ln(d, [(150, 72), (164, 66)])
    return im

def coin():
    im, d = _canvas(100)
    _el(d, [10, 10, 90, 90], fill=F); _el(d, [24, 24, 76, 76]); _ln(d, [(50, 36), (50, 64)])
    return im

def speaker():
    im, d = _canvas(140)
    _rr(d, [30, 8, 110, 132], 6, fill=F); _el(d, [50, 24, 90, 64]); _el(d, [44, 76, 96, 126]); _el(d, [62, 92, 78, 108])
    return im

def dice():
    im, d = _canvas(110)
    _rr(d, [15, 15, 95, 95], 14, fill=F)
    for x, y in [(35, 35), (75, 35), (55, 55), (35, 75), (75, 75)]: _el(d, [x - 6, y - 6, x + 6, y + 6], fill=255)
    return im

def dots(n=3):
    im, d = _canvas(70)
    for i in range(n): r = 5 + i * 2; _el(d, [10 + i * 18 - r / 2, 35 - r / 2, 10 + i * 18 + r / 2, 35 + r / 2])
    return im

def cable():
    im, d = _canvas(160)
    _curve(d, (10, 120), (40, 20), (110, 150), (150, 40)); return im

def sparkle():
    im, d = _canvas(60)
    _ln(d, [(30, 8), (30, 52)]); _ln(d, [(8, 30), (52, 30)]); return im

# (icon fn, x, y, rotation deg) inside a 640 x 640 tile
LAYOUT = [
    (gamepad, 70, 60, -12), (headphones, 300, 40, 8), (trophy, 510, 70, -6),
    (bolt, 210, 190, 10), (handheld, 400, 200, -10), (heart, 560, 250, 12),
    (joystick, 40, 270, 6), (play, 230, 330, -8), (vr, 450, 390, 5),
    (dpad, 70, 470, 14), (speaker, 290, 470, -4), (coin, 590, 520, 0),
    (star, 170, 560, 18), (dice, 470, 560, -14),
    (dots, 150, 140, 0), (sparkle, 380, 330, 0), (cable, 600, 160, 20), (arrow, 360, 600, 0), (sparkle, 20, 380, 0),
]
TILE = 960        # px at 1x (layout units are 640 -> x1.5)
U = 1.5

def tile(layout=None):
    layout = layout or LAYOUT
    T = TILE * 3
    big = np.zeros((T, T), np.float32)
    for fn, x, y, rot in layout:
        ic = fn().rotate(rot, resample=Image.BICUBIC, expand=True)
        a = np.asarray(ic, np.float32) / 255
        h, w = a.shape
        x0, y0 = int(x * SS - w / 2), int(y * SS - h / 2)   # SS == 3 * U
        for ox in (-T, 0, T):
            for oy in (-T, 0, T):
                X0, Y0 = x0 + ox, y0 + oy
                xa, ya = max(X0, 0), max(Y0, 0); xb, yb = min(X0 + w, T), min(Y0 + h, T)
                if xa < xb and ya < yb:
                    big[ya:yb, xa:xb] = np.maximum(big[ya:yb, xa:xb], a[ya - Y0:yb - Y0, xa - X0:xb - X0])
    return Image.fromarray((big * 255).astype(np.uint8)).resize((TILE, TILE), Image.LANCZOS)


# ======================= Quiz Doodles (design 14) =======================
def qmark(scale=1.0):
    im, d = _canvas(130)
    _arcp(d, 65, 45, 28, 26, 200, 360 + 40)
    _curve(d, (65 + 28 * math.cos(math.radians(40)), 45 + 26 * math.sin(math.radians(40))), (72, 75), (64, 72), (64, 92), w=LW * 1.6)
    _el(d, [58, 104, 70, 116], fill=255)
    return im

def exclaim():
    im, d = _canvas(90)
    _poly(d, [(38, 12), (54, 12), (50, 60), (42, 60)], fill=F); _el(d, [40, 68, 52, 80], fill=255)
    return im

def bulb():
    im, d = _canvas(140)
    sh, ds = _canvas(140)
    ds.ellipse([35 * SS, 18 * SS, 105 * SS, 88 * SS], fill=255)
    ds.polygon([(50 * SS, 78 * SS), (90 * SS, 78 * SS), (84 * SS, 100 * SS), (56 * SS, 100 * SS)], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(57, 108), (83, 108)]); _ln(d, [(60, 117), (80, 117)])
    _ln(d, [(62, 92), (62, 70), (70, 62), (78, 70), (78, 92)], w=2.4)
    for a in (-150, -120, -90, -60, -30):
        r0, r1 = 46, 58; c = math.radians(a)
        _ln(d, [(70 + r0 * math.cos(c), 53 + r0 * math.sin(c)), (70 + r1 * math.cos(c), 53 + r1 * math.sin(c))])
    return im

def stopwatch():
    im, d = _canvas(140)
    _el(d, [25, 32, 115, 122], fill=F); _el(d, [38, 45, 102, 109])
    _rr(d, [60, 12, 80, 24], 3); _ln(d, [(70, 24), (70, 32)]); _ln(d, [(104, 34), (112, 26)])
    _ln(d, [(70, 77), (70, 55)]); _ln(d, [(70, 77), (86, 86)]); _el(d, [66, 73, 74, 81], fill=255)
    return im

def buzzer():
    im, d = _canvas(150)
    _rr(d, [22, 88, 128, 122], 8, fill=F)
    sh, ds = _canvas(150)
    ds.pieslice([38 * SS, 48 * SS, 112 * SS, 122 * SS], 180, 360, fill=255)
    ds.rectangle([38 * SS, 84 * SS, 112 * SS, 89 * SS], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _arcp(d, 75, 84, 24, 20, 215, 260, w=2.4)
    for a in (-140, -90, -40):
        c = math.radians(a); _ln(d, [(75 + 48 * math.cos(c), 80 + 48 * math.sin(c)), (75 + 60 * math.cos(c), 80 + 60 * math.sin(c))])
    return im

def check():
    im, d = _canvas(110)
    _el(d, [10, 10, 100, 100], fill=F); _ln(d, [(32, 56), (48, 72), (78, 38)], w=LW * 1.5)
    return im

def cross():
    im, d = _canvas(110)
    _el(d, [10, 10, 100, 100]); _ln(d, [(37, 37), (73, 73)], w=LW * 1.4); _ln(d, [(73, 37), (37, 73)], w=LW * 1.4)
    return im

def bubble():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.rounded_rectangle([14 * SS, 22 * SS, 146 * SS, 108 * SS], radius=30 * SS, fill=255)
    ds.polygon([(40 * SS, 100 * SS), (34 * SS, 138 * SS), (70 * SS, 104 * SS)], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    for x in (55, 80, 105): _el(d, [x - 7, 58, x + 7, 72], fill=255)
    return im

def puzzle():
    im, d = _canvas(140)
    sh, ds = _canvas(140)
    ds.rectangle([28 * SS, 38 * SS, 102 * SS, 112 * SS], fill=255)
    ds.ellipse([52 * SS, 18 * SS, 78 * SS, 44 * SS], fill=255)      # top knob
    ds.ellipse([96 * SS, 62 * SS, 122 * SS, 88 * SS], fill=255)     # right knob
    ds.ellipse([52 * SS, 100 * SS, 78 * SS, 126 * SS], fill=0)      # bottom socket
    im = _outline_shape(im, sh)
    return im

def magnifier():
    im, d = _canvas(140)
    _el(d, [20, 20, 90, 90], fill=F); _arcp(d, 55, 55, 24, 24, 200, 260, w=2.4)
    _ln(d, [(82, 82), (118, 118)], w=LW * 2.6)
    return im

def pencil():
    im, d = _canvas(150)
    _poly(d, [(30, 120), (36, 98), (108, 26), (124, 42), (52, 114)], fill=F)
    _ln(d, [(96, 38), (112, 54)]); _ln(d, [(36, 98), (52, 114)])
    return im

def medal():
    im, d = _canvas(130)
    _poly(d, [(40, 8), (58, 8), (70, 48), (52, 48)]); _poly(d, [(90, 8), (72, 8), (60, 48), (78, 48)])
    _el(d, [33, 50, 97, 114], fill=F); _el(d, [46, 63, 84, 101])
    return im

QUIZ_LAYOUT = [
    (qmark, 70, 70, -14), (bulb, 260, 60, 8), (stopwatch, 470, 80, -6),
    (check, 600, 220, 0), (bubble, 380, 230, -4), (exclaim, 190, 200, 12),
    (buzzer, 70, 300, 4), (puzzle, 250, 380, 10), (qmark, 480, 370, 16),
    (magnifier, 80, 500, -10), (pencil, 330, 520, 0), (medal, 560, 500, 8),
    (cross, 190, 590, -8), (star, 460, 590, 14),
    (dots, 160, 130, 0), (sparkle, 340, 140, 0), (sparkle, 600, 360, 0), (heart, 620, 620, 10), (dots, 400, 610, 0),
]


# ======================= Quiz Pop (design 15) extra icons =======================
def flag():
    im, d = _canvas(150)
    _ln(d, [(30, 140), (30, 18)], w=LW * 1.3)
    # waving flag outline
    top = [(30 + i * 1.0, 20 + 8 * math.sin(i / 90 * 2 * math.pi)) for i in range(0, 91, 5)]
    bot = [(30 + i * 1.0, 78 + 8 * math.sin(i / 90 * 2 * math.pi)) for i in range(90, -1, -5)]
    pts = top + bot
    p = [(x * SS, y * SS) for x, y in pts]
    d.polygon(p, fill=F)
    # checker squares
    for r in range(4):
        for c in range(6):
            if (r + c) % 2 == 0:
                x0 = 30 + c * 15; yo = 8 * math.sin((c * 15 + 7.5) / 90 * 2 * math.pi)
                y0 = 20 + r * 14.5 + yo
                d.polygon([((x0) * SS, (y0) * SS), ((x0 + 15) * SS, (y0) * SS), ((x0 + 15) * SS, (y0 + 14.5) * SS), (x0 * SS, (y0 + 14.5) * SS)], fill=255)
    _ln(d, pts + [pts[0]])
    return im

def qbubble():
    im, d = _canvas(150)
    sh, ds = _canvas(150)
    ds.rounded_rectangle([14 * SS, 18 * SS, 136 * SS, 104 * SS], radius=28 * SS, fill=255)
    ds.polygon([(96 * SS, 96 * SS), (120 * SS, 132 * SS), (70 * SS, 102 * SS)], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _arcp(d, 75, 48, 15, 14, 200, 400, w=LW * 1.4)
    _ln(d, [(75 + 15 * math.cos(math.radians(40)), 48 + 14 * math.sin(math.radians(40))), (75, 68), (75, 74)], w=LW * 1.4)
    _el(d, [71, 82, 79, 90], fill=255)
    return im

def burst():
    im, d = _canvas(90)
    for a in (-60, -30, 0):
        c = math.radians(a - 90); _ln(d, [(45 + 14 * math.cos(c), 70 + 14 * math.sin(c)), (45 + 44 * math.cos(c), 70 + 44 * math.sin(c))], w=LW * 1.3)
    return im

def ring():
    im, d = _canvas(60)
    _el(d, [12, 12, 48, 48], w=LW * 1.2); return im

def bigq():
    im, d = _canvas(140)
    _arcp(d, 70, 48, 30, 28, 200, 400, w=LW * 2.4)
    _curve(d, (70 + 30 * math.cos(math.radians(40)), 48 + 28 * math.sin(math.radians(40))), (72, 80), (70, 84), (70, 96), w=LW * 2.4)
    _el(d, [62, 108, 78, 124], fill=255)
    return im

QUIZPOP_LAYOUT = [
    (bigq, 60, 60, -14), (bulb, 220, 70, 10), (flag, 380, 60, -12), (qbubble, 560, 90, 6),
    (stopwatch, 120, 230, -10), (star, 260, 200, 15), (trophy, 420, 240, 4), (burst, 560, 230, -20),
    (flag, 70, 400, 10), (qbubble, 230, 380, -8), (bigq, 400, 420, 12), (bulb, 560, 400, -8),
    (trophy, 120, 560, -6), (stopwatch, 300, 580, 8), (star, 470, 560, -10), (flag, 600, 590, 6),
    (ring, 170, 140, 0), (ring, 480, 330, 0), (ring, 30, 300, 0), (sparkle, 330, 320, 0), (sparkle, 620, 300, 0),
    (dots, 340, 130, 0), (burst, 30, 480, 30), (ring, 380, 500, 0), (sparkle, 200, 480, 0),
]


# ======================= Icon Frame (design 16) extra icons =======================
def rocket():
    im, d = _canvas(150)
    sh, ds = _canvas(150)
    body = [(75, 10), (98, 40), (100, 100), (50, 100), (52, 40)]
    ds.polygon([(x * SS, y * SS) for x, y in body], fill=255)
    ds.ellipse([50 * SS, 10 * SS, 100 * SS, 70 * SS], fill=255)
    im2 = _outline_shape(Image.new("L", im.size, 0), sh); a = np.asarray(im2, np.float32); a[a < 200] = 0
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    _el(d, [64, 46, 86, 68])
    _poly(d, [(52, 72), (32, 104), (52, 98)]); _poly(d, [(98, 72), (118, 104), (98, 98)])
    _ln(d, [(66, 108), (62, 128)]); _ln(d, [(75, 108), (75, 136)]); _ln(d, [(84, 108), (88, 128)])
    return im

def target():
    im, d = _canvas(150)
    for r in (56, 38, 20): _el(d, [70 - r, 80 - r, 70 + r, 80 + r])
    _el(d, [66, 76, 74, 84], fill=255)
    _ln(d, [(70, 80), (128, 22)]); _ln(d, [(116, 22), (128, 22), (128, 34)]); _ln(d, [(112, 16), (122, 28)])
    return im

def gear():
    im, d = _canvas(140)
    pts = []; n = 8
    for i in range(n):
        c = i / n * 2 * math.pi; tw = math.pi / n * 0.42
        for ang, r in [(c - tw * 1.35, 44), (c - tw, 58), (c + tw, 58), (c + tw * 1.35, 44)]:
            pts.append((70 + r * math.cos(ang), 70 + r * math.sin(ang)))
        mid = c + math.pi / n
        pts.append((70 + 44 * math.cos(mid), 70 + 44 * math.sin(mid)))
    _poly(d, pts); _el(d, [52, 52, 88, 88])
    return im

def plane():
    im, d = _canvas(150)
    _poly(d, [(14, 70), (136, 20), (96, 128), (74, 88)])
    _ln(d, [(74, 88), (136, 20)]); _ln(d, [(74, 88), (70, 118), (84, 100)])
    return im

def palette():
    im, d = _canvas(150)
    sh, ds = _canvas(150)
    ds.ellipse([15 * SS, 25 * SS, 135 * SS, 125 * SS], fill=255)
    ds.ellipse([86 * SS, 78 * SS, 112 * SS, 104 * SS], fill=0)
    im2 = _outline_shape(Image.new("L", im.size, 0), sh); a = np.asarray(im2, np.float32); a[a < 200] = 0
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    for x, y in [(45, 70), (62, 48), (90, 48), (48, 98)]: _el(d, [x - 9, y - 9, x + 9, y + 9])
    return im

def hexa():
    im, d = _canvas(120)
    _poly(d, [(60 + 46 * math.cos(math.radians(a)), 60 + 46 * math.sin(math.radians(a))) for a in range(0, 360, 60)]); return im

def tri():
    im, d = _canvas(110)
    _poly(d, [(55, 14), (98, 90), (12, 90)]); return im

def square():
    im, d = _canvas(110)
    _rr(d, [20, 20, 90, 90], 6); return im

def diamond():
    im, d = _canvas(110)
    _poly(d, [(55, 10), (100, 55), (55, 100), (10, 55)]); return im

def zigzag():
    im, d = _canvas(130)
    _ln(d, [(10 + i * 18, 70 + (-16 if i % 2 else 16)) for i in range(7)]); return im

def xcross():
    im, d = _canvas(80)
    _ln(d, [(22, 22), (58, 58)]); _ln(d, [(58, 22), (22, 58)]); return im

def blob():
    im, d = _canvas(120)
    pts = [(60 + (40 + 6 * math.cos(4 * a)) * math.cos(a), 60 + (40 + 6 * math.cos(4 * a)) * math.sin(a)) for a in [i / 40 * 2 * math.pi for i in range(40)]]
    _poly(d, pts); return im

def dashed_path():
    im, d = _canvas(160)
    pts = []
    for i in range(61):
        t = i / 60; pts.append((20 + 120 * t, 140 - 120 * t + 50 * math.sin(t * math.pi)))
    for i in range(0, 60, 6): _ln(d, pts[i:i + 3])
    return im

def bigring():
    im, d = _canvas(120)
    _el(d, [14, 14, 106, 106]); return im


# ---------- refined icons for Icon Frame (closer to client reference) ----------
def trophy2():
    im, d = _canvas(150)
    sh, ds = _canvas(150)
    ds.rectangle([42 * SS, 22 * SS, 108 * SS, 52 * SS], fill=255)
    ds.pieslice([42 * SS, 8 * SS, 108 * SS, 96 * SS], 0, 180, fill=255)
    a = np.asarray(_outline_shape(Image.new("L", im.size, 0), sh), np.float32); a[a < 200] = 0
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    _arcp(d, 42, 44, 16, 16, 90, 270); _arcp(d, 108, 44, 16, 16, -90, 90)
    _ln(d, [(58, 34), (58, 64)]); _ln(d, [(68, 34), (68, 58)])
    _ln(d, [(75, 96), (75, 112)]); _ln(d, [(62, 112), (88, 112)]); _rr(d, [52, 114, 98, 130], 4)
    return im

def rocket2():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.ellipse([55 * SS, 10 * SS, 105 * SS, 120 * SS], fill=255)
    ds.rectangle([55 * SS, 70 * SS, 105 * SS, 112 * SS], fill=255)
    a = np.asarray(_outline_shape(Image.new("L", im.size, 0), sh), np.float32); a[a < 200] = 0
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    _el(d, [68, 42, 92, 66]); _el(d, [75, 49, 85, 59])
    _poly(d, [(55, 80), (35, 112), (35, 126), (55, 112)]); _poly(d, [(105, 80), (125, 112), (125, 126), (105, 112)])
    _ln(d, [(80, 112), (80, 128)])
    _poly(d, [(68, 114), (80, 150), (92, 114)])
    _ln(d, [(55, 98), (105, 98)], w=2.4)
    return im

def puzzle2():
    im, d = _canvas(150)
    sh, ds = _canvas(150)
    ds.rounded_rectangle([30 * SS, 40 * SS, 110 * SS, 120 * SS], radius=6 * SS, fill=255)
    for box in [(57, 18, 83, 44), (106, 67, 132, 93)]: ds.ellipse([c * SS for c in box], fill=255)
    for box in [(57, 106, 83, 132), (16, 67, 42, 93)]: ds.ellipse([c * SS for c in box], fill=0)
    a = np.asarray(_outline_shape(Image.new("L", im.size, 0), sh), np.float32); a[a < 200] = 0
    return Image.fromarray(a.astype(np.uint8))

def bulb2():
    im, d = _canvas(150)
    sh, ds = _canvas(150)
    ds.ellipse([35 * SS, 18 * SS, 115 * SS, 98 * SS], fill=255)
    ds.polygon([(52 * SS, 84 * SS), (98 * SS, 84 * SS), (92 * SS, 108 * SS), (58 * SS, 108 * SS)], fill=255)
    a = np.asarray(_outline_shape(Image.new("L", im.size, 0), sh), np.float32); a[a < 200] = 0
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    _rr(d, [58, 110, 92, 122], 4); _rr(d, [62, 124, 88, 134], 4)
    _el(d, [64, 46, 86, 68]); _ln(d, [(70, 68), (70, 106)]); _ln(d, [(80, 68), (80, 106)])
    _arcp(d, 75, 58, 30, 30, 200, 250, w=2.4)
    for a_ in (-150, -120, -60, -30):
        c = math.radians(a_); _ln(d, [(75 + 50 * math.cos(c), 58 + 50 * math.sin(c)), (75 + 62 * math.cos(c), 58 + 62 * math.sin(c))])
    return im

def dash_curve():
    im, d = _canvas(160)
    pts = [(40 + 60 * math.sin(t * math.pi) , 10 + 140 * t) for t in [i / 80 for i in range(81)]]
    for i in range(0, 80, 8): _ln(d, pts[i:i + 4])
    return im

def dot():
    im, d = _canvas(40)
    _el(d, [8, 8, 32, 32], fill=255); return im


# ======================= Pet Pals (design 17): cute animal faces =======================
def _face(d, cx, cy, mouth=True):
    _el(d, [cx - 22, cy - 6, cx - 12, cy + 4], fill=255); _el(d, [cx + 12, cy - 6, cx + 22, cy + 4], fill=255)   # eyes
    _el(d, [cx - 6, cy + 12, cx + 6, cy + 20], fill=255)                                                          # nose
    if mouth:
        _arcp(d, cx - 6, cy + 22, 6, 6, 0, 180); _arcp(d, cx + 6, cy + 22, 6, 6, 0, 180)

def cat():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.ellipse([22 * SS, 40 * SS, 138 * SS, 140 * SS], fill=255)
    ds.polygon([(30 * SS, 70 * SS), (36 * SS, 18 * SS), (70 * SS, 46 * SS)], fill=255)
    ds.polygon([(130 * SS, 70 * SS), (124 * SS, 18 * SS), (90 * SS, 46 * SS)], fill=255)
    a = np.asarray(_outline_shape(Image.new("L", im.size, 0), sh), np.float32); a[a < 200] = 0
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    _face(d, 80, 86)
    for s_ in (-1, 1):
        for k in (-1, 0, 1):
            _ln(d, [(80 + s_ * 34, 104 + k * 7), (80 + s_ * 60, 100 + k * 12)], w=2.4)
    return im

def dog():
    im, d = _canvas(170)
    _el(d, [35, 30, 135, 140])
    _poly(d, [(42, 50), (14, 70), (20, 120), (40, 110)]); _poly(d, [(128, 50), (156, 70), (150, 120), (130, 110)])
    _face(d, 85, 82)
    _el(d, [66, 92, 104, 124])
    return im

def bear():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.ellipse([22 * SS, 34 * SS, 138 * SS, 140 * SS], fill=255)
    ds.ellipse([18 * SS, 20 * SS, 58 * SS, 60 * SS], fill=255); ds.ellipse([102 * SS, 20 * SS, 142 * SS, 60 * SS], fill=255)
    a = np.asarray(_outline_shape(Image.new("L", im.size, 0), sh), np.float32); a[a < 200] = 0
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    _el(d, [29, 31, 47, 49]); _el(d, [113, 31, 131, 49])
    _face(d, 80, 82); _el(d, [58, 94, 102, 130])
    return im

def bunny():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.ellipse([35 * SS, 70 * SS, 135 * SS, 160 * SS], fill=255)
    ds.ellipse([46 * SS, 6 * SS, 78 * SS, 96 * SS], fill=255); ds.ellipse([92 * SS, 6 * SS, 124 * SS, 96 * SS], fill=255)
    a = np.asarray(_outline_shape(Image.new("L", im.size, 0), sh), np.float32); a[a < 200] = 0
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    _el(d, [55, 22, 69, 74]); _el(d, [101, 22, 115, 74])
    _face(d, 85, 112)
    return im

def paw():
    im, d = _canvas(110)
    _el(d, [30, 52, 80, 94], fill=255)
    for x, y in [(22, 40), (42, 22), (68, 22), (88, 40)]: _el(d, [x - 10, y - 12, x + 10, y + 12], fill=255)
    return im

def bone():
    im, d = _canvas(150)
    sh, ds = _canvas(150)
    ds.rectangle([38 * SS, 62 * SS, 112 * SS, 88 * SS], fill=255)
    for x, y in [(30, 56), (30, 94), (120, 56), (120, 94)]: ds.ellipse([(x - 17) * SS, (y - 17) * SS, (x + 17) * SS, (y + 17) * SS], fill=255)
    a = np.asarray(_outline_shape(Image.new("L", im.size, 0), sh), np.float32); a[a < 200] = 0
    return Image.fromarray(a.astype(np.uint8))


# ======================= Dream Home (design 18) =======================
def house():
    im, d = _canvas(160)
    _poly(d, [(80, 18), (140, 72), (128, 72), (128, 140), (32, 140), (32, 72), (20, 72)])
    _ln(d, [(108, 38), (108, 22), (120, 22), (120, 50)])
    _rr(d, [46, 86, 76, 116], 3); _ln(d, [(61, 86), (61, 116)]); _ln(d, [(46, 101), (76, 101)])
    sh, ds = _canvas(160)
    ds.rectangle([88 * SS, 100 * SS, 114 * SS, 140 * SS], fill=255); ds.ellipse([88 * SS, 87 * SS, 114 * SS, 113 * SS], fill=255)
    return _outline_shape(im, sh)

def armchair():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.rounded_rectangle([40 * SS, 30 * SS, 130 * SS, 100 * SS], radius=22 * SS, fill=255)
    ds.rounded_rectangle([14 * SS, 66 * SS, 52 * SS, 128 * SS], radius=18 * SS, fill=255)
    ds.rounded_rectangle([118 * SS, 66 * SS, 156 * SS, 128 * SS], radius=18 * SS, fill=255)
    ds.rounded_rectangle([40 * SS, 90 * SS, 130 * SS, 128 * SS], radius=8 * SS, fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(52, 96), (118, 96)])
    _ln(d, [(30, 128), (30, 140)]); _ln(d, [(140, 128), (140, 140)])
    return im

def picture(hanging=False):
    im, d = _canvas(160)
    top = 46 if hanging else 30
    _rr(d, [20, top, 140, top + 90], 6)
    _poly(d, [(32, top + 78), (62, top + 44), (82, top + 64), (100, top + 46), (128, top + 78)])
    _el(d, [96, top + 14, 114, top + 32])
    if hanging:
        _ln(d, [(36, top), (80, 16), (124, top)]); _el(d, [75, 11, 85, 21], fill=255)
    return im

def picture_hang():
    return picture(True)

def plant():
    im, d = _canvas(150)
    _poly(d, [(48, 92), (102, 92), (94, 138), (56, 138)], fill=F); _ln(d, [(44, 92), (106, 92)])
    _ln(d, [(75, 92), (75, 44)])
    for sx, ang in [(-1, 0), (1, 0)]:
        _poly(d, [(75, 72), (75 + sx * 22, 58), (75 + sx * 40, 34), (75 + sx * 18, 44)])
    _poly(d, [(75, 46), (64, 24), (75, 6), (86, 24)])
    return im

def lamp():
    im, d = _canvas(150)
    _poly(d, [(50, 18), (100, 18), (116, 64), (34, 64)], fill=255)
    _ln(d, [(75, 64), (75, 126)], w=LW * 1.4)
    _rr(d, [50, 124, 100, 136], 6, fill=255)
    return im

def sparkle4():
    im, d = _canvas(90)
    p = []
    for i in range(8):
        r = 40 if i % 2 == 0 else 9; a = i * math.pi / 4 - math.pi / 2
        p.append((45 + r * math.cos(a), 45 + r * math.sin(a)))
    d.polygon([(x * SS, y * SS) for x, y in p], fill=255)
    return im


# ======================= Snack Attack (design 19): food icons =======================
def burger():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.pieslice([22 * SS, 22 * SS, 138 * SS, 112 * SS], 180, 360, fill=255)            # top bun
    a = np.asarray(_outline_shape(Image.new("L", im.size, 0), sh), np.float32)
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    _ln(d, [(22, 67), (138, 67)])
    for x, y in [(56, 44), (80, 36), (104, 44), (68, 56), (94, 56)]: _el(d, [x - 3, y - 2, x + 3, y + 3], fill=255)
    _ln(d, [(22 + i * 9.66, 78 + (6 if i % 2 else -2)) for i in range(13)])               # lettuce
    _rr(d, [24, 86, 136, 104], 9, fill=F)                                                 # patty
    _rr(d, [22, 110, 138, 132], 10)                                                       # bottom bun
    return im

def pizza():
    im, d = _canvas(160)
    _poly(d, [(80, 146), (22, 40), (138, 40)], fill=F)
    _arcp(d, 80, 120, 92, 90, 236, 304, w=LW)
    _ln(d, [(28, 52), (132, 52)])
    for x, y, r in [(62, 70, 9), (96, 72, 9), (80, 100, 8), (78, 122, 5)]: _el(d, [x - r, y - r, x + r, y + r])
    return im

def fries():
    im, d = _canvas(160)
    for i, (x, h) in enumerate([(52, 24), (66, 14), (80, 22), (94, 10), (108, 26)]):
        _rr(d, [x - 6, h, x + 6, 80], 3)
    sh, ds = _canvas(160)
    ds.polygon([(34 * SS, 66 * SS), (126 * SS, 66 * SS), (114 * SS, 146 * SS), (46 * SS, 146 * SS)], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _arcp(d, 80, 66, 20, 16, 0, 180)
    return im

def hotdog():
    im, d = _canvas(170)
    _rr(d, [10, 70, 160, 106], 18)                                                        # sausage
    sh, ds = _canvas(170)
    ds.rounded_rectangle([20 * SS, 84 * SS, 150 * SS, 128 * SS], radius=22 * SS, fill=255)  # bun
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(30 + i * 11, 86 + (-6 if i % 2 else 0)) for i in range(11)], w=LW * 0.9)     # mustard zigzag
    return im

def sandwich():
    im, d = _canvas(160)
    _poly(d, [(22, 128), (138, 128), (60, 30)], fill=F)
    _poly(d, [(30, 140), (146, 140), (138, 128), (22, 128)])
    _ln(d, [(34 + i * 10, 116 + (6 if i % 2 else 0)) for i in range(10)])                 # filling edge
    _ln(d, [(44, 100), (110, 100)], w=2.4)
    return im


def star5():
    im, d = _canvas(100)
    p = []
    for i in range(10):
        r = 42 if i % 2 == 0 else 19; a = -math.pi / 2 + i * math.pi / 5
        p.append((50 + r * math.cos(a), 54 + r * math.sin(a)))
    d.polygon([(x * SS, y * SS) for x, y in p], fill=255)
    return im


# ======================= Sound Wave (design 20): music & sound =======================
def headphones2():
    im, d = _canvas(160)
    _arcp(d, 80, 84, 56, 60, 180, 360)
    sh, ds = _canvas(160)
    ds.rounded_rectangle([16 * SS, 80 * SS, 46 * SS, 138 * SS], radius=13 * SS, fill=255)
    ds.rounded_rectangle([114 * SS, 80 * SS, 144 * SS, 138 * SS], radius=13 * SS, fill=255)
    return _outline_shape(im, sh)

def notes():
    im, d = _canvas(160)
    for x, y in [(46, 118), (112, 104)]:
        im2 = Image.new("L", im.size, 0); d2 = ImageDraw.Draw(im2)
        d2.ellipse([(x - 18) * SS, (y - 12) * SS, (x + 18) * SS, (y + 12) * SS], fill=255)
        im2 = im2.rotate(20, center=(x * SS, y * SS), resample=Image.BICUBIC)
        im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(im2)))
    d = ImageDraw.Draw(im)
    _ln(d, [(62, 112), (62, 30)], w=LW * 1.2); _ln(d, [(128, 98), (128, 16)], w=LW * 1.2)
    _poly(d, [(62, 30), (128, 16), (128, 34), (62, 48)], fill=255)
    return im

def mic():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.rounded_rectangle([56 * SS, 14 * SS, 104 * SS, 96 * SS], radius=24 * SS, fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    for y in (40, 56, 72): _ln(d, [(60, y), (100, y)], w=2.4)
    _arcp(d, 80, 72, 40, 40, 0, 180)
    _ln(d, [(80, 112), (80, 134)]); _ln(d, [(56, 136), (104, 136)])
    return im

def speaker():
    im, d = _canvas(170)
    _poly(d, [(20, 62), (48, 62), (84, 30), (84, 140), (48, 108), (20, 108)], fill=F)
    for r in (22, 40, 58):
        _arcp(d, 86, 85, r, r * 1.05, -50, 50)
    return im

def vinyl():
    im, d = _canvas(160)
    _el(d, [14, 14, 146, 146])
    _el(d, [56, 56, 104, 104], fill=F); _el(d, [75, 75, 85, 85], fill=255)
    _arcp(d, 80, 80, 50, 50, 200, 250, w=2.4); _arcp(d, 80, 80, 38, 38, 20, 70, w=2.4)
    return im


# ======================= World Explorer (design 21): travel & geography =======================
def globe():
    im, d = _canvas(160)
    _el(d, [20, 20, 140, 140])
    _arcp(d, 80, 80, 28, 60, -90, 90); _arcp(d, 80, 80, 28, 60, 90, 270)
    _ln(d, [(80, 20), (80, 140)])
    _ln(d, [(22, 80), (138, 80)])
    _arcp(d, 80, 20, 56, 30, 30, 150, w=2.4); _arcp(d, 80, 140, 56, 30, 210, 330, w=2.4)
    return im

def airplane():
    im, d = _canvas(160)
    pts = [(80, 10), (88, 22), (88, 62), (148, 92), (148, 104), (88, 88), (86, 124), (106, 138), (106, 148),
           (80, 142), (54, 148), (54, 138), (74, 124), (72, 88), (12, 104), (12, 92), (72, 62), (72, 22)]
    _poly(d, pts, fill=F)
    return im

def compass():
    im, d = _canvas(160)
    _el(d, [18, 18, 142, 142]); _el(d, [30, 30, 130, 130], w=2.4)
    _poly(d, [(80, 38), (94, 80), (80, 122), (66, 80)])
    sh, ds = _canvas(160)
    ds.polygon([(80 * SS, 38 * SS), (94 * SS, 80 * SS), (66 * SS, 80 * SS)], fill=255)
    a = np.maximum(np.asarray(im, np.float32), np.asarray(sh, np.float32) * 0.6)
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    _el(d, [75, 75, 85, 85], fill=255)
    for ang in (0, 90, 180, 270):
        c = math.radians(ang); _ln(d, [(80 + 52 * math.cos(c), 80 + 52 * math.sin(c)), (80 + 60 * math.cos(c), 80 + 60 * math.sin(c))])
    return im

def pin():
    im, d = _canvas(150)
    sh, ds = _canvas(150)
    ds.ellipse([33 * SS, 12 * SS, 117 * SS, 96 * SS], fill=255)
    ds.polygon([(38 * SS, 72 * SS), (112 * SS, 72 * SS), (75 * SS, 140 * SS)], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _el(d, [60, 39, 90, 69])
    return im

def suitcase():
    im, d = _canvas(160)
    _rr(d, [20, 46, 140, 136], 12, fill=F)
    _rr(d, [58, 22, 102, 46], 8)
    _ln(d, [(50, 46), (50, 136)]); _ln(d, [(110, 46), (110, 136)])
    _el(d, [34, 136, 46, 148]); _el(d, [114, 136, 126, 148])
    return im


# ======================= Science Lab (design 22) =======================
def atom():
    im, d = _canvas(160)
    for ang in (0, 60, 120):
        e = Image.new("L", im.size, 0); de = ImageDraw.Draw(e)
        de.ellipse([20 * SS, 58 * SS, 140 * SS, 102 * SS], outline=255, width=int(LW * SS))
        e = e.rotate(ang, center=(80 * SS, 80 * SS), resample=Image.BICUBIC)
        im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(e)))
    d = ImageDraw.Draw(im); _el(d, [70, 70, 90, 90], fill=255)
    return im

def flask():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.polygon([(64 * SS, 20 * SS), (96 * SS, 20 * SS), (96 * SS, 64 * SS), (138 * SS, 132 * SS), (132 * SS, 142 * SS),
                (28 * SS, 142 * SS), (22 * SS, 132 * SS), (64 * SS, 64 * SS)], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(56, 20), (104, 20)])
    _ln(d, [(44, 104), (116, 104)], w=2.4)
    for x, y, r in [(70, 122, 6), (92, 116, 4), (82, 90, 4)]: _el(d, [x - r, y - r, x + r, y + r])
    return im

def microscope():
    im, d = _canvas(160)
    _rr(d, [30, 132, 130, 144], 5)
    _arcp(d, 92, 92, 36, 40, -90, 90); _ln(d, [(92, 132), (92, 132)])
    _ln(d, [(60, 132), (92, 132)])
    _poly(d, [(56, 26), (74, 16), (100, 64), (82, 74)], fill=F)
    _ln(d, [(80, 72), (88, 88)], w=LW * 1.4)
    _ln(d, [(54, 100), (108, 100)])
    _ln(d, [(92, 52), (110, 62)])
    return im

def dna():
    im, d = _canvas(160)
    a = [(80 + 34 * math.sin(t / 40 * 2 * math.pi), 14 + t * 3.3) for t in range(41)]
    b = [(80 - 34 * math.sin(t / 40 * 2 * math.pi), 14 + t * 3.3) for t in range(41)]
    _ln(d, a); _ln(d, b)
    for t in range(2, 40, 4):
        _ln(d, [a[t], b[t]], w=2.4)
    return im

def magnet():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.pieslice([24 * SS, 20 * SS, 136 * SS, 132 * SS], 180, 360, fill=255)
    ds.rectangle([24 * SS, 76 * SS, 136 * SS, 140 * SS], fill=255)
    ds.pieslice([54 * SS, 50 * SS, 106 * SS, 102 * SS], 180, 360, fill=0)
    ds.rectangle([54 * SS, 76 * SS, 106 * SS, 142 * SS], fill=0)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(24, 116), (54, 116)]); _ln(d, [(106, 116), (136, 116)])
    return im


# ======================= Culinary Risk (design 23): food science & culinary risks =======================
def chili():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    # tapered pepper body following a curve
    ctrl = [(48, 44), (70, 100), (112, 130), (146, 120)]
    def bez(t):
        u = 1 - t
        return (u**3*ctrl[0][0] + 3*u*u*t*ctrl[1][0] + 3*u*t*t*ctrl[2][0] + t**3*ctrl[3][0],
                u**3*ctrl[0][1] + 3*u*u*t*ctrl[1][1] + 3*u*t*t*ctrl[2][1] + t**3*ctrl[3][1])
    left, right = [], []
    for i in range(41):
        t = i / 40; x, y = bez(t); x2, y2 = bez(min(1, t + 0.01)); x1, y1 = bez(max(0, t - 0.01))
        nx, ny = -(y2 - y1), (x2 - x1); n = math.hypot(nx, ny) or 1; nx, ny = nx / n, ny / n
        w = 22 * (1 - t) ** 0.7 + 1
        left.append((x + nx * w, y + ny * w)); right.append((x - nx * w, y - ny * w))
    poly = left + right[::-1]
    ds.polygon([(x * SS, y * SS) for x, y in poly], fill=255)
    ds.ellipse([26 * SS, 24 * SS, 70 * SS, 64 * SS], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _poly(d, [(28, 36), (44, 22), (66, 30), (60, 48), (36, 52)])          # calyx
    _curve(d, (44, 24), (40, 10), (52, 4), (66, 8))                       # stem
    _curve(d, (62, 66), (72, 92), (92, 108), (112, 116), w=2.4)           # shine line
    return im

def mushroom():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.pieslice([16 * SS, 20 * SS, 144 * SS, 120 * SS], 180, 360, fill=255)
    ds.rounded_rectangle([16 * SS, 62 * SS, 144 * SS, 74 * SS], radius=6 * SS, fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    for x, y, r in [(52, 44, 9), (86, 34, 7), (112, 52, 8), (74, 58, 5)]: _el(d, [x - r, y - r, x + r, y + r], fill=255)
    _poly(d, [(64, 74), (96, 74), (102, 140), (58, 140)])           # stem
    _arcp(d, 80, 92, 22, 8, 0, 180, w=2.4)                          # ring
    return im

def pufferfish():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.ellipse([28 * SS, 46 * SS, 128 * SS, 122 * SS], fill=255)                     # body (wide oval)
    ds.polygon([(122 * SS, 84 * SS), (158 * SS, 60 * SS), (150 * SS, 84 * SS), (158 * SS, 108 * SS)], fill=255)   # tail
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    for a_ in range(-150, -20, 22):                                                   # short spikes top
        c = math.radians(a_); _ln(d, [(78 + 50 * math.cos(c), 84 + 38 * math.sin(c)), (78 + 60 * math.cos(c), 84 + 48 * math.sin(c))], w=2.6)
    for a_ in range(30, 160, 22):                                                     # short spikes bottom
        c = math.radians(a_); _ln(d, [(78 + 50 * math.cos(c), 84 + 38 * math.sin(c)), (78 + 60 * math.cos(c), 84 + 48 * math.sin(c))], w=2.6)
    _el(d, [44, 66, 60, 82]); _el(d, [50, 72, 56, 78], fill=255)                     # eye
    _el(d, [22, 84, 34, 96])                                                          # pouty mouth
    _poly(d, [(80, 84), (100, 72), (102, 96)])                                       # side fin
    return im

def thermometer():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.ellipse([50 * SS, 100 * SS, 92 * SS, 142 * SS], fill=255)
    ds.rounded_rectangle([60 * SS, 14 * SS, 82 * SS, 116 * SS], radius=11 * SS, fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _el(d, [60, 110, 82, 132], fill=255); _ln(d, [(71, 110), (71, 56)], w=LW * 1.4)
    for y in (34, 50, 66, 82): _ln(d, [(90, y), (104, y)], w=2.4)
    return im

def flame():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    outer = [(80 + 46 * math.sin(t) * (1 - 0.15 * math.cos(t)) , 0) for t in []]
    pts = []
    for i in range(61):
        t = i / 60
        y = 146 - 130 * t
        w = 50 * math.sin(math.pi * min(1, t * 1.15)) ** 0.8 * (1 - 0.55 * t)
        pts.append((80 + w + 10 * math.sin(t * 7), y))
    for i in range(60, -1, -1):
        t = i / 60
        y = 146 - 130 * t
        w = 50 * math.sin(math.pi * min(1, t * 1.15)) ** 0.8 * (1 - 0.55 * t)
        pts.append((80 - w + 10 * math.sin(t * 7), y))
    ds.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
    ds.ellipse([34 * SS, 92 * SS, 126 * SS, 150 * SS], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _curve(d, (80, 140), (56, 124), (66, 96), (82, 86)); _curve(d, (82, 86), (88, 104), (104, 118), (80, 140))
    return im


# ======================= Car Quiz (design 24): generic car icons (no brand logos) =======================
def car():
    im, d = _canvas(180)
    sh, ds = _canvas(180)
    body = [(12, 112), (14, 92), (34, 84), (62, 58), (112, 56), (140, 80), (164, 86), (170, 104), (168, 112)]
    ds.polygon([(x * SS, y * SS) for x, y in body], fill=255)
    for cx in (48, 136): ds.ellipse([(cx - 22) * SS, 92 * SS, (cx + 22) * SS, 136 * SS], fill=0)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    for cx in (48, 136): _el(d, [cx - 17, 97, cx + 17, 131]); _el(d, [cx - 6, 108, cx + 6, 120], fill=255)
    _poly(d, [(70, 64), (92, 62), (92, 82), (50, 82)]); _poly(d, [(100, 62), (110, 62), (130, 82), (100, 82)])
    _ln(d, [(156, 92), (166, 92)])
    return im

def steering():
    im, d = _canvas(160)
    _el(d, [16, 16, 144, 144]); _el(d, [32, 32, 128, 128], w=2.4)
    _el(d, [64, 64, 96, 96], fill=F)
    _ln(d, [(32, 76), (64, 80)], w=LW * 1.6); _ln(d, [(128, 76), (96, 80)], w=LW * 1.6); _ln(d, [(80, 96), (80, 130)], w=LW * 1.6)
    return im

def tyre():
    im, d = _canvas(160)
    _el(d, [14, 14, 146, 146]); _el(d, [40, 40, 120, 120])
    _el(d, [66, 66, 94, 94], fill=F)
    for i in range(5):
        a = math.radians(-90 + i * 72); _ln(d, [(80 + 14 * math.cos(a), 80 + 14 * math.sin(a)), (80 + 40 * math.cos(a), 80 + 40 * math.sin(a))])
    for i in range(16):
        a = math.radians(i * 22.5); _ln(d, [(80 + 54 * math.cos(a), 80 + 54 * math.sin(a)), (80 + 64 * math.cos(a), 80 + 64 * math.sin(a))], w=2.4)
    return im

def carkey():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.rounded_rectangle([20 * SS, 30 * SS, 80 * SS, 110 * SS], radius=18 * SS, fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _el(d, [38, 46, 62, 62]); _el(d, [38, 72, 62, 88])
    _ln(d, [(80, 70), (140, 70)]); _ln(d, [(140, 70), (140, 84)]); _ln(d, [(124, 70), (124, 80)]); _ln(d, [(110, 70), (110, 82)])
    _el(d, [42, 14, 58, 30])
    return im

def speedo():
    im, d = _canvas(160)
    _arcp(d, 80, 96, 62, 62, 160, 380)
    for i in range(9):
        a = math.radians(160 + i * 27.5)
        _ln(d, [(80 + 50 * math.cos(a), 96 + 50 * math.sin(a)), (80 + 60 * math.cos(a), 96 + 60 * math.sin(a))], w=2.4 if i % 2 else LW)
    _ln(d, [(80, 96), (116, 62)], w=LW * 1.3); _el(d, [72, 88, 88, 104], fill=255)
    _ln(d, [(40, 132), (120, 132)])
    return im


# ======================= Bible Quiz (design 25): no cross symbol =======================
def openbook():
    im, d = _canvas(170)
    _poly(d, [(85, 44), (60, 32), (18, 34), (18, 128), (60, 126), (85, 138)])
    _poly(d, [(85, 44), (110, 32), (152, 34), (152, 128), (110, 126), (85, 138)])
    _ln(d, [(85, 44), (85, 138)])
    for y in (56, 72, 88, 104): _ln(d, [(30, y), (72, y + 3)], w=2.2); _ln(d, [(98, y + 3), (140, y)], w=2.2)
    return im

def dove():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    body = [(30, 98), (56, 84), (84, 80), (112, 86), (134, 80), (150, 84), (138, 94), (118, 106), (88, 116), (58, 114)]
    ds.polygon([(x * SS, y * SS) for x, y in body], fill=255)
    ds.ellipse([118 * SS, 66 * SS, 150 * SS, 96 * SS], fill=255)                        # head
    ds.polygon([(66 * SS, 88 * SS), (60 * SS, 30 * SS), (96 * SS, 52 * SS), (104 * SS, 86 * SS)], fill=255)   # wing
    ds.polygon([(30 * SS, 98 * SS), (8 * SS, 86 * SS), (14 * SS, 104 * SS), (8 * SS, 120 * SS), (40 * SS, 108 * SS)], fill=255)   # tail
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _poly(d, [(150, 78), (164, 82), (150, 86)])                                          # beak
    _el(d, [134, 74, 140, 80], fill=255)                                                 # eye
    _curve(d, (158, 84), (154, 104), (146, 120), (136, 134))                             # olive branch
    for t, s_ in [(0.35, 1), (0.6, -1), (0.85, 1)]:
        x, y = 158 - 22 * t, 84 + 50 * t
        _poly(d, [(x, y), (x + s_ * 16, y - 4), (x + s_ * 6, y + 6)], fill=255)
    return im

def oillamp():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.ellipse([24 * SS, 84 * SS, 124 * SS, 134 * SS], fill=255)
    ds.polygon([(110 * SS, 96 * SS), (156 * SS, 92 * SS), (156 * SS, 106 * SS), (112 * SS, 122 * SS)], fill=255)   # spout
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _arcp(d, 26, 108, 14, 14, 90, 270)                                                   # handle
    _el(d, [62, 90, 86, 100])                                                            # filling hole
    _rr(d, [54, 134, 94, 142], 3)                                                        # base
    flame_pts = [(150, 90), (142, 74), (146, 56), (154, 40), (162, 58), (164, 74), (158, 90)]
    _poly(d, flame_pts, fill=F)
    return im

def scroll():
    im, d = _canvas(170)
    _rr(d, [36, 40, 134, 130], 4, fill=F)
    for x in (30, 140):
        _rr(d, [x - 10, 28, x + 10, 142], 10)
        _ln(d, [(x, 16), (x, 28)], w=LW * 1.2); _ln(d, [(x, 142), (x, 154)], w=LW * 1.2)
    for y in (58, 74, 90, 106): _ln(d, [(52, y), (118, y)], w=2.2)
    return im

def ark():
    im, d = _canvas(180)
    _poly(d, [(14, 100), (166, 100), (148, 140), (32, 140)], fill=F)                     # hull
    _ln(d, [(22, 118), (158, 118)], w=2.4)
    _rr(d, [50, 64, 130, 100], 3)                                                        # cabin
    _poly(d, [(42, 66), (90, 38), (138, 66)])                                            # roof
    for x in (66, 90, 114): _rr(d, [x - 7, 74, x + 7, 88], 2)                            # windows
    _ln(d, [(10, 150), (40, 144), (70, 150), (100, 144), (130, 150), (160, 144), (172, 148)], w=2.6)   # water
    return im


# ======================= Movie Lover (design 26) =======================
def clapper():
    im, d = _canvas(170)
    _rr(d, [22, 66, 148, 146], 6, fill=F)                                     # board
    sh, ds = _canvas(170)
    ds.polygon([(20 * SS, 62 * SS), (142 * SS, 28 * SS), (150 * SS, 52 * SS), (28 * SS, 86 * SS)], fill=255)   # clapper stick (raised)
    a = np.asarray(_outline_shape(Image.new("L", im.size, 0), sh), np.float32); a[a < 200] = 0
    im = Image.fromarray(np.maximum(np.asarray(im), a.astype(np.uint8))); d = ImageDraw.Draw(im)
    for i in range(5):                                                        # diagonal stripes on stick
        x = 40 + i * 24; _ln(d, [(x, 56 - i * 6.7), (x + 12, 78 - i * 6.7)], w=2.6)
    _ln(d, [(22, 92), (148, 92)], w=2.4)
    for y in (108, 124): _ln(d, [(36, y), (134, y)], w=2.2)
    return im

def reel():
    im, d = _canvas(160)
    _el(d, [16, 16, 144, 144]); _el(d, [70, 70, 90, 90], fill=255)
    for i in range(5):
        a = math.radians(-90 + i * 72); cx, cy = 80 + 38 * math.cos(a), 80 + 38 * math.sin(a)
        _el(d, [cx - 15, cy - 15, cx + 15, cy + 15])
    _ln(d, [(80, 144), (150, 144)], w=LW)                                    # film tail
    return im

def popcorn():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.polygon([(30 * SS, 70 * SS), (130 * SS, 70 * SS), (114 * SS, 148 * SS), (46 * SS, 148 * SS)], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    for x in (60, 80, 100): _ln(d, [(x, 72), (x - (x - 80) * 0.25, 146)], w=2.6)          # stripes
    for x, y, r in [(42, 58, 15), (64, 44, 17), (90, 42, 17), (114, 56, 16), (78, 26, 14), (54, 66, 10), (104, 68, 10)]:
        _el(d, [x - r, y - r, x + r, y + r])
    return im

def moviecam():
    im, d = _canvas(180)
    _rr(d, [22, 78, 120, 140], 8, fill=F)
    _poly(d, [(120, 94), (162, 74), (162, 144), (120, 124)])                  # lens hood
    _el(d, [18, 20, 66, 68]); _el(d, [70, 20, 118, 68])                       # reels
    _el(d, [38, 40, 46, 48], fill=255); _el(d, [90, 40, 98, 48], fill=255)
    _ln(d, [(52, 140), (40, 168)]); _ln(d, [(90, 140), (102, 168)])           # tripod legs
    return im

def ticket():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.rounded_rectangle([14 * SS, 48 * SS, 156 * SS, 122 * SS], radius=8 * SS, fill=255)
    ds.ellipse([2 * SS, 73 * SS, 26 * SS, 97 * SS], fill=0); ds.ellipse([144 * SS, 73 * SS, 168 * SS, 97 * SS], fill=0)   # side notches
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    for y in range(56, 118, 12): _ln(d, [(118, y), (118, y + 5)], w=2.4)     # perforation
    p = []
    for i in range(10):
        r = 18 if i % 2 == 0 else 8; a = -math.pi / 2 + i * math.pi / 5
        p.append((66 + r * math.cos(a), 86 + r * math.sin(a)))
    _poly(d, p, fill=255)                                                     # star instead of text
    return im


# ======================= Football Star (design 27): generic football icons (no real clubs/numbers) =======================
def football():
    im, d = _canvas(160)
    _el(d, [16, 16, 144, 144])
    pent = [(80 + 22 * math.cos(math.radians(-90 + i * 72)), 80 + 22 * math.sin(math.radians(-90 + i * 72))) for i in range(5)]
    _poly(d, pent, fill=255)
    for i in range(5):
        a = math.radians(-90 + i * 72); x, y = pent[i]
        x2, y2 = 80 + 50 * math.cos(a), 80 + 50 * math.sin(a); _ln(d, [(x, y), (x2, y2)])
        for s_ in (-1, 1):
            b = a + s_ * math.radians(30); _ln(d, [(x2, y2), (80 + 64 * math.cos(b), 80 + 64 * math.sin(b))])
    return im

def jersey():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    pts = [(58, 20), (72, 30), (98, 30), (112, 20), (150, 42), (138, 72), (122, 64), (122, 150), (48, 150), (48, 64), (32, 72), (20, 42)]
    ds.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _arcp(d, 85, 26, 14, 12, 0, 180)                          # collar
    _ln(d, [(48, 90), (122, 90)], w=LW * 1.2); _ln(d, [(48, 104), (122, 104)], w=LW * 1.2)   # chest stripes
    return im

def boot():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    pts = [(40, 34), (78, 34), (80, 80), (120, 92), (152, 104), (156, 124), (30, 124), (28, 90)]
    ds.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
    ds.ellipse([132 * SS, 98 * SS, 160 * SS, 126 * SS], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    for x in (88, 100, 112): _ln(d, [(x - 4, 84), (x + 6, 94)], w=2.4)          # laces
    _ln(d, [(30, 124), (156, 124)], w=LW * 1.3)
    for x in (44, 70, 104, 136): _rr(d, [x - 5, 124, x + 5, 136], 2, fill=255)    # studs
    return im

def goal():
    im, d = _canvas(180)
    _ln(d, [(22, 144), (22, 40), (158, 40), (158, 144)], w=LW * 1.6)                 # posts + crossbar
    _ln(d, [(22, 40), (40, 62), (140, 62), (158, 40)], w=2.4)                        # net depth top
    _ln(d, [(40, 62), (40, 144)], w=2.2); _ln(d, [(140, 62), (140, 144)], w=2.2)
    for x in (66, 90, 114): _ln(d, [(x, 62), (x, 144)], w=2.0)
    for y in (90, 118): _ln(d, [(40, y), (140, y)], w=2.0)
    _ln(d, [(8, 146), (172, 146)])
    return im

def crest():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    pts = [(80, 14), (136, 30), (132, 92), (80, 146), (28, 92), (24, 30)]
    ds.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _poly(d, [(80, 30), (122, 42), (119, 90), (80, 130), (41, 90), (38, 42)], w=2.4)
    p = []
    for i in range(10):
        r = 22 if i % 2 == 0 else 9; a = -math.pi / 2 + i * math.pi / 5
        p.append((80 + r * math.cos(a), 76 + r * math.sin(a)))
    _poly(d, p, fill=255)
    return im


# ======================= Christmas Feast (design 28): Christmas food =======================
def gingerbread():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.ellipse([60 * SS, 10 * SS, 110 * SS, 58 * SS], fill=255)                                         # head
    ds.rounded_rectangle([56 * SS, 50 * SS, 114 * SS, 118 * SS], radius=20 * SS, fill=255)             # body
    for pts in [[(60, 62), (18, 78), (24, 96), (62, 86)], [(110, 62), (152, 78), (146, 96), (108, 86)],  # arms
                [(62, 106), (40, 150), (62, 158), (82, 116)], [(108, 106), (130, 150), (108, 158), (88, 116)]]:  # legs
        ds.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _el(d, [72, 26, 80, 34], fill=255); _el(d, [90, 26, 98, 34], fill=255)                              # eyes
    _arcp(d, 85, 38, 10, 7, 20, 160, w=2.4)                                                             # smile
    for y in (70, 86, 102): _el(d, [81, y - 4, 89, y + 4], fill=255)                                    # buttons
    _ln(d, [(28, 82), (34, 90), (40, 82)], w=2.2); _ln(d, [(142, 82), (136, 90), (130, 82)], w=2.2)    # icing
    return im

def candycane():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.rounded_rectangle([82 * SS, 52 * SS, 108 * SS, 150 * SS], radius=13 * SS, fill=255)             # stick
    a = Image.new("L", im.size, 0); da = ImageDraw.Draw(a)
    da.arc([40 * SS, 14 * SS, 108 * SS, 82 * SS], 180, 360, fill=255, width=int(26 * SS))              # hook
    sh = Image.fromarray(np.maximum(np.asarray(sh), np.asarray(a)))
    ds = ImageDraw.Draw(sh); ds.ellipse([40 * SS, 36 * SS, 66 * SS, 62 * SS], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    for y in range(66, 150, 18): _ln(d, [(84, y + 10), (106, y)], w=LW * 1.1)                          # stripes
    for ang in (200, 240, 280, 320): c = math.radians(ang); _ln(d, [(74 + 22 * math.cos(c), 48 + 22 * math.sin(c)), (74 + 40 * math.cos(c), 48 + 40 * math.sin(c))], w=LW * 1.1)
    return im

def pudding():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.pieslice([24 * SS, 40 * SS, 146 * SS, 176 * SS], 180, 360, fill=255)                 # dome
    ds.rectangle([24 * SS, 106 * SS, 146 * SS, 116 * SS], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _rr(d, [10, 116, 160, 128], 6)                                                        # plate
    drip = [(32, 78), (44, 92), (56, 80), (68, 96), (82, 80), (96, 94), (110, 80), (124, 92), (138, 78)]
    _ln(d, drip)                                                                          # custard edge
    for x, y in [(46, 104), (104, 102), (128, 108), (76, 108)]: _el(d, [x - 4, y - 3, x + 4, y + 3], fill=255)   # raisins (low)
    _poly(d, [(85, 44), (62, 32), (54, 44), (70, 48), (58, 56)], fill=255)                # holly leaves
    _poly(d, [(85, 44), (108, 32), (116, 44), (100, 48), (112, 56)], fill=255)
    for x in (79, 91): _el(d, [x - 6, 34, x + 6, 46], fill=255)                          # berries
    return im

def turkeyleg():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.ellipse([18 * SS, 30 * SS, 112 * SS, 118 * SS], fill=255)                                      # meat
    ds.polygon([(86 * SS, 96 * SS), (100 * SS, 82 * SS), (138 * SS, 120 * SS), (124 * SS, 134 * SS)], fill=255)   # bone
    for cx, cy in [(140, 118), (126, 140)]: ds.ellipse([(cx - 13) * SS, (cy - 13) * SS, (cx + 13) * SS, (cy + 13) * SS], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _arcp(d, 62, 72, 28, 24, 200, 260, w=2.4)                                                          # shine
    return im

def cocoa():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.rounded_rectangle([30 * SS, 60 * SS, 120 * SS, 146 * SS], radius=14 * SS, fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _arcp(d, 120, 102, 20, 22, -90, 90)                                                               # handle
    _rr(d, [48, 48, 76, 70], 6, fill=F); _rr(d, [74, 44, 100, 66], 6, fill=F)                         # marshmallows
    for x in (56, 76, 96): _curve(d, (x, 36), (x - 8, 26), (x + 8, 18), (x, 6), w=2.6)                # steam
    _ln(d, [(44, 92), (106, 92)], w=2.4)
    return im

def snowflake():
    im, d = _canvas(100)
    for k in range(6):
        a = math.radians(k * 60); x2, y2 = 50 + 40 * math.cos(a), 50 + 40 * math.sin(a)
        _ln(d, [(50, 50), (x2, y2)], w=LW * 1.3)
        for s_ in (-1, 1):
            b = a + s_ * math.radians(40); xm, ym = 50 + 26 * math.cos(a), 50 + 26 * math.sin(a)
            _ln(d, [(xm, ym), (xm + 12 * math.cos(b), ym + 12 * math.sin(b))], w=LW * 1.1)
    return im


# ======================= Birthday Guess (design 29): when were they born? =======================
def calendar():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.rounded_rectangle([22 * SS, 30 * SS, 138 * SS, 140 * SS], radius=12 * SS, fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(22, 58), (138, 58)])                                                  # header bar
    for x in (50, 110): _rr(d, [x - 5, 18, x + 5, 42], 4, fill=255)                # rings
    for r in range(3):
        for c in range(4):
            x, y = 40 + c * 27, 76 + r * 22
            if (r, c) == (1, 2): _el(d, [x - 10, y - 10, x + 10, y + 10], w=2.6); _el(d, [x - 4, y - 4, x + 4, y + 4], fill=255)   # circled day
            else: _el(d, [x - 3, y - 3, x + 3, y + 3], fill=255)
    return im

def cake():
    im, d = _canvas(170)
    sh, ds = _canvas(170)
    ds.rounded_rectangle([30 * SS, 92 * SS, 140 * SS, 146 * SS], radius=8 * SS, fill=255)   # bottom tier
    ds.rounded_rectangle([48 * SS, 58 * SS, 122 * SS, 96 * SS], radius=8 * SS, fill=255)    # top tier
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(32, 108), (46, 118), (60, 108), (74, 118), (88, 108), (102, 118), (116, 108), (130, 118), (138, 110)], w=2.6)   # icing
    _rr(d, [16, 146, 154, 156], 5)                                                  # plate
    for x in (68, 85, 102):
        _rr(d, [x - 4, 32, x + 4, 58], 3)                                           # candles
        _poly(d, [(x, 12), (x - 6, 24), (x, 30), (x + 6, 24)], w=2.2, fill=255)     # flames
    return im

def hourglass():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.polygon([(46 * SS, 30 * SS), (114 * SS, 30 * SS), (84 * SS, 80 * SS), (114 * SS, 130 * SS), (46 * SS, 130 * SS), (76 * SS, 80 * SS)], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _rr(d, [34, 18, 126, 30], 5, fill=F); _rr(d, [34, 130, 126, 142], 5, fill=F)   # caps
    _poly(d, [(62, 128), (80, 108), (98, 128)], w=2.2, fill=255)                   # sand heap
    _ln(d, [(80, 84), (80, 104)], w=2.0)                                           # falling sand
    _poly(d, [(64, 44), (96, 44), (80, 64)], w=2.2, fill=255)                       # top sand
    return im

def gift():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.rounded_rectangle([30 * SS, 72 * SS, 130 * SS, 142 * SS], radius=8 * SS, fill=255)
    ds.rounded_rectangle([22 * SS, 52 * SS, 138 * SS, 76 * SS], radius=7 * SS, fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(80, 52), (80, 142)], w=LW * 1.6)                                       # ribbon
    _curve(d, (80, 52), (56, 22), (38, 44), (80, 52))                               # bow loops
    _curve(d, (80, 52), (104, 22), (122, 44), (80, 52))
    return im

def balloon():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.ellipse([38 * SS, 14 * SS, 122 * SS, 112 * SS], fill=255)
    ds.polygon([(72 * SS, 110 * SS), (88 * SS, 110 * SS), (80 * SS, 120 * SS)], fill=255)   # knot
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _arcp(d, 80, 63, 30, 36, 200, 250, w=2.6)                                       # shine
    _curve(d, (80, 120), (64, 132), (96, 140), (78, 154), w=2.4)                    # string
    return im


# ======================= Flag Finder (design 30): guess the country by flag =======================
# Generic flag shapes only: no real country's colours, stripes or emblems.
def _wave_pts(x0, y0, w, h, amp, n=24):
    top = [(x0 + w * i / n, y0 + amp * math.sin(math.pi * 2 * i / n)) for i in range(n + 1)]
    bot = [(x0 + w * i / n, y0 + h + amp * math.sin(math.pi * 2 * i / n)) for i in range(n, -1, -1)]
    return top + bot

def waveflag():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.polygon([(x * SS, y * SS) for x, y in _wave_pts(44, 28, 96, 62, 7)], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(40, 18), (40, 148)], w=LW * 1.3)                                  # pole
    _el(d, [34, 10, 46, 22], fill=255)                                           # finial
    _rr(d, [26, 144, 54, 152], 3)                                                # base
    return im

def pennant():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.polygon([(46 * SS, 26 * SS), (136 * SS, 56 * SS), (46 * SS, 86 * SS)], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(42, 16), (42, 148)], w=LW * 1.3)
    _el(d, [36, 8, 48, 20], fill=255)
    _rr(d, [28, 144, 56, 152], 3)
    return im

def bunting():
    im, d = _canvas(170)
    _curve(d, (10, 40), (55, 70), (115, 70), (160, 40), w=LW)                   # string
    for t in (0.18, 0.5, 0.82):
        u = 1 - t
        x = u**3 * 10 + 3 * u * u * t * 55 + 3 * u * t * t * 115 + t**3 * 160
        y = u**3 * 40 + 3 * u * u * t * 70 + 3 * u * t * t * 70 + t**3 * 40
        _poly(d, [(x - 20, y), (x + 20, y), (x, y + 52)], fill=F)
    return im

def flagmap():
    im, d = _canvas(160)
    sh, ds = _canvas(160)
    ds.polygon([(p[0] * SS, p[1] * SS) for p in [(18, 50), (58, 38), (102, 50), (142, 38), (142, 132), (102, 144), (58, 132), (18, 144)]], fill=255)
    im = _outline_shape(im, sh); d = ImageDraw.Draw(im)
    _ln(d, [(58, 38), (58, 132)], w=2.4); _ln(d, [(102, 50), (102, 144)], w=2.4)   # folds
    _ln(d, [(80, 112), (80, 16)], w=2.6)                                          # flag pin
    _poly(d, [(80, 16), (114, 26), (80, 38)], w=2.4, fill=255)
    _el(d, [74, 106, 86, 118], fill=255)
    return im
