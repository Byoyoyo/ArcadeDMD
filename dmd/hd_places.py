"""Pieces shared by the places of the Metal Slug games, in the real look of dmd/hd_real.py: the sky and its
lights, what grows, the rock and the water. Our own drawings, nothing comes from a game.
/ Des pièces communes aux lieux des Metal Slug : le ciel et ses lumières, ce qui pousse, la roche et l'eau."""
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from . import hd_bg
from .hd_bg import vgrad
from .hd_real import MOODS, Sheet, cloud_layer, crate, drum, fractal, grey3, lut, sandbags, settled, shade
from .hd_real import puff as _puff

ANG7 = [math.tau * i / 7 for i in range(7)]
LEAF = ((66, 98, 54), (82, 112, 58), (54, 84, 50), (96, 122, 62))
DEEP = ((40, 70, 50), (50, 82, 54), (34, 60, 46), (60, 92, 58))
DRY = ((116, 124, 70), (98, 110, 62), (132, 130, 76), (84, 100, 60))
BARK = (70, 58, 46)
ROCK = ((116, 112, 104), (104, 102, 98), (128, 122, 110), (96, 96, 94))
OCHRE = ((178, 138, 92), (164, 124, 82), (190, 150, 100), (150, 114, 78))
SNOW = (236, 242, 250)
SAND = (206, 184, 138)


def puff(img, shapes, col, blur, k=0.8):
    """Steam, smoke or mist over a finished plane, which goes round its edge so that the plane still loops.
    / De la vapeur, de la fumée ou de la brume sur un plan fini, qui passe le bord pour que le plan boucle encore."""
    w = img.width
    return _puff(img, [(x + dx, y, r) for x, y, r in shapes for dx in (0, -w, w)], col, blur, k)


# ---------------------------------------------------------------------------- the light of a place / la lumière d'un lieu
def grading(pivot=114, k=1.22, r=(1.0, 0), g=(1.0, 0), b=(1.0, 0), grey=0.0):
    """The grade of a film: a contrast round a pivot, then each colour pushed. / L'étalonnage."""
    def grade(rgb):
        if grey:
            rgb = Image.blend(rgb, grey3(rgb.convert("L")), grey)
        f = lambda v: max(0, min(255, int(pivot + (v - pivot) * k)))
        return lut(rgb, *[(lambda v, m=m, a=a: max(0, min(255, int(f(v) * m + a)))) for m, a in (r, g, b)])
    return grade


def light(name, base="cine", **over):
    MOODS[name] = dict(MOODS[base], **over)
    return MOODS[name]


def begin(W, s, seed):
    return random.Random(seed), int(W + 600 * s)


def heaven(W, H, s, tw, rng, mood, cover=131, stretch=2.4, stars=0, moon=None, disc=(255, 232, 180), glare=1300, k=1.0):
    """The sky, its sun or its moon, its clouds. / Le ciel, son soleil ou sa lune, ses nuages."""
    sky = vgrad(W, H, mood["sky"])
    sun = (int(W * mood["sun"][0]), int(H * mood["sun"][1]))
    twinkle = []
    if stars:
        d = ImageDraw.Draw(sky)
        for _ in range(stars):
            x, y = rng.uniform(0, W), rng.uniform(0, H * 0.55) ** 1.0
            v = int(rng.uniform(110, 235) * max(0.15, 1 - y / (H * 0.62)))
            px = sky.getpixel((int(x), int(y)))
            col = tuple(min(255, c + v) for c in px)
            if rng.random() < 0.16:
                d.ellipse([x - s, y - s, x + s, y + s], fill=col)
            else:
                d.point((x, y), fill=col)
        twinkle = [(rng.uniform(0, W), rng.uniform(0, H * 0.36), rng.uniform(0.6, 2.0), rng.uniform(0, math.tau)) for _ in range(12)]
    if mood["glare"] != (0, 0, 0):
        hd_bg.add_at(sky, hd_bg.radial(int(glare * s), mood["glare"], 2.2), *sun)
        if disc is not None:
            hd_bg.add_at(sky, hd_bg.radial(int(300 * s), disc, 3.0), *sun)
    if moon is not None:
        mx, my, r, cut = moon                                       # cut 0 full, else the bite of the crescent
        mx, my, r = int(W * mx), int(H * my), int(r * s)
        hd_bg.add_at(sky, hd_bg.radial(r * 12, (40, 52, 76), 2.0), mx, my)
        big = Image.new("L", (r * 8, r * 8), 0)
        bd = ImageDraw.Draw(big)
        bd.ellipse([r * 2, r * 2, r * 6, r * 6], fill=255)
        if cut:
            bd.ellipse([r * 2 + r * 4 * cut, r * 2 - r * 0.5, r * 6 + r * 4 * cut, r * 6 - r * 0.5], fill=0)
        m = big.resize((r * 2, r * 2), Image.LANCZOS)
        face = Image.new("RGB", m.size, (236, 232, 214))
        seas = fractal(m.width, m.height, rng, cells=(3, 2, 1, 1), contrast=1.0).point(lambda v: 200 + v // 5)
        sky.paste(ImageChops.multiply(face, grey3(seas)), (mx - r, my - r), m)
    layers = []
    if mood.get("clouds") and cover:
        white, grey, ck = mood["clouds"]
        layers.append(cloud_layer(tw, int(H * 0.52), rng, s, cover=cover, white=white, grey=grey, k=min(1.0, ck * k), stretch=stretch, f=0.02))
    return sky, sun, layers, twinkle


def close(sky, layers, W, tw, mood, amb):
    sky = mood["grade"](sky)
    sky, layers = settled(sky, layers, W)
    return {"sky": sky, "layers": layers, "tw": tw, "amb": amb}


def haze_band(img, y0, y1, col, k=0.5):
    """Air lying low over a finished plane. / De l'air posé bas sur un plan fini."""
    w, h = img.size
    g = Image.new("L", (1, h), 0)
    g.putdata([int(255 * k * max(0.0, 1 - abs((y - (y0 + y1) / 2) / max(1, (y1 - y0) / 2))) ** 1.4) if y0 <= y <= y1 else 0 for y in range(h)])
    over = Image.new("RGBA", (w, h), col + (0,))
    over.putalpha(ImageChops.multiply(g.resize((w, h)), img.getchannel("A")))
    img.alpha_composite(over)
    return img


def beams(img, s, rng, n=4, col=(250, 238, 170), v=70, lean=-130):
    """The day coming down through leaves or smoke. / Le jour qui tombe à travers les feuilles ou la fumée."""
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for _ in range(n):
        bx, bw = rng.uniform(0, w), rng.uniform(40, 90) * s
        for dx in (0, -w, w):
            d.polygon([(bx + dx, 0), (bx + dx + bw, 0), (bx + dx + bw * 1.6 + lean * s, h), (bx + dx + lean * s, h)], fill=v)
    over = Image.new("RGBA", (w, h), col + (0,))
    over.putalpha(ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(14 * s)), img.getchannel("A")))
    img.alpha_composite(over)
    return img


# ---------------------------------------------------------------------------- what grows / ce qui pousse
def leaves(sh, cx, cy, rw, rh, s, rng, greens=LEAF, n=None, tone=1.0, size=(5, 12), cap=None):
    """A mass of leaves: many small ragged tufts, the dark ones under the light ones. / Une masse de feuilles : beaucoup
    de petites touffes déchiquetées, les sombres sous les claires."""
    n = n or max(8, int(rw * rh / (26 * s * s)))
    tufts = []
    for _ in range(n):
        a, d = rng.uniform(0, math.tau), rng.uniform(0, 1) ** 0.6
        px, py = cx + math.cos(a) * rw * d, cy + math.sin(a) * rh * d
        k = 0.54 + 0.60 * (1 - (py - (cy - rh)) / (2 * rh)) + rng.uniform(-0.08, 0.08)
        tufts.append((k, px, py, d))
    tufts.sort()
    for k, px, py, d in tufts:
        r = rng.uniform(*size) * s
        col = shade(rng.choice(greens), k * tone)
        if cap is not None and k > 0.96:
            col = shade(cap, rng.uniform(0.9, 1.0))
        pts = [(px + math.cos(b) * r * rng.uniform(0.6, 1.25), py + math.sin(b) * r * rng.uniform(0.5, 1.0)) for b in ANG7]
        sh.poly(pts, col, "cast" if d < 0.6 else None)
        if px - r * 1.3 < 0 or px + r * 1.3 > sh.tw:                                                    # round the edge, so that the plane loops
            dx = sh.tw if px < sh.tw / 2 else -sh.tw
            sh.poly([(qx + dx, qy) for qx, qy in pts], col, "cast" if d < 0.6 else None)
    for dx in (0, -sh.tw, sh.tw):
        if -rw < cx + dx < sh.tw + rw:
            sh.ellipse(cx + dx - rw * 0.8, cy + rh * 0.2, cx + dx + rw * 0.9, cy + rh * 1.05, None, "dark", 110)


def tree(sh, x, base, h, s, rng, greens=LEAF, bark=BARK, spread=1.0, low=0.40, lianas=0, roots=False, cap=None):
    """A tree: a trunk that forks, boughs, a crown of several masses with the sky between them.
    / Un arbre : un tronc qui se divise, des branches, une cime en plusieurs masses avec du ciel entre elles."""
    bark = shade(bark, rng.uniform(0.85, 1.1))
    w = h * 0.032 + 2 * s
    lean = rng.uniform(-0.06, 0.06) * h
    fx, fy = x + lean, base - h * low
    k0, k1 = (2.6, 2.9) if roots else (1.3, 1.5)
    sh.poly([(x - w * k0, base), (x - w, base - h * 0.09), (fx - w * 0.7, fy), (fx + w * 0.7, fy), (x + w, base - h * 0.09), (x + w * k1, base)], bark, "cast")
    sh.poly([(fx + w * 0.1, fy), (fx + w * 0.7, fy), (x + w, base - h * 0.09), (x + w * k1, base), (x + w * 0.4, base)], None, "dark", 160)
    for _ in range(4):
        bx = x + rng.uniform(-0.8, 0.5) * w
        sh.line([(bx, base - h * rng.uniform(0.03, 0.12)), (bx + lean * 0.5, base - h * rng.uniform(0.2, low))], shade(bark, 0.7), 0.9 * s)
    cx, cy = fx + rng.uniform(-0.04, 0.04) * h, base - h * (low + (1 - low) * 0.56)
    rx, ry = h * 0.27 * spread, h * (1 - low) * 0.46
    clumps = []
    for _ in range(int(6 * spread) + 3):
        a, d = rng.uniform(0, math.tau), rng.uniform(0.2, 1.0) ** 0.7
        clumps.append((cy + math.sin(a) * ry * d * 0.8, cx + math.cos(a) * rx * d * 0.85, rng.uniform(0.09, 0.15) * h))
    clumps.sort(reverse=True)
    for py, px, r in clumps[::2]:                                                                     # the boughs / les branches
        sh.line([(fx, fy), ((fx + px) / 2 + (px - fx) * 0.12, (fy + py) / 2 + 6 * s), (px, py)], bark, max(1.6 * s, w * 0.55))
    for i, (py, px, r) in enumerate(clumps):
        leaves(sh, px, py, r * 1.3, r * 0.78, s, rng, greens, tone=0.78 + 0.32 * i / len(clumps), cap=cap)
    for _ in range(lianas):                                                                           # creepers / des lianes
        lx, ly = cx + rng.uniform(-0.8, 0.8) * rx, cy + rng.uniform(0.0, 0.5) * ry
        L = h * rng.uniform(0.12, 0.30)
        sh.line([(lx + math.sin(i * 0.9) * 3 * s, ly + L * i / 8) for i in range(9)], shade(greens[2], 0.72), 1.1 * s)
    return cx, cy - ry


def pine(sh, x, base, h, s, rng, col=(44, 74, 56), snow=None, bark=(60, 46, 38)):
    """A conifer in ragged tiers. / Un conifère en étages déchiquetés."""
    w = h * 0.19
    sh.rect(x - 2.2 * s, base - h * 0.2, x + 2.2 * s, base, bark, "cast")
    n = 7
    for i in range(n):
        y0 = base - h * (0.12 + i * 0.118)
        ww = w * (1 - i / (n + 0.6)) * rng.uniform(0.86, 1.1)
        tip = y0 - h * 0.25
        c = shade(col, rng.uniform(0.84, 1.1))
        low = [(x - ww + 2 * ww * j / 8, y0 + (4 * s if j % 2 else -1 * s) + rng.uniform(-2, 2) * s) for j in range(9)]
        sh.poly([(x, tip)] + low[::-1], c, "cast")
        sh.poly([(x, tip)] + [p for p in low[5:]][::-1] + [(x + ww * 0.1, y0)], None, "dark", 120)
        if snow is not None:
            sh.poly([(x - ww * 0.72, y0 - h * 0.05), (x, tip), (x + ww * 0.5, y0 - h * 0.07), (x + ww * 0.1, y0 - h * 0.10), (x - ww * 0.3, y0 - h * 0.04)], snow)


def bare(sh, x, base, h, s, rng, col=(56, 48, 46), snow=None):
    """A tree without leaves. / Un arbre nu."""
    def limb(x0, y0, a, L, w, depth):
        x1, y1 = x0 + math.cos(a) * L, y0 - math.sin(a) * L
        sh.line([(x0, y0), ((x0 + x1) / 2 + rng.uniform(-3, 3) * s, (y0 + y1) / 2), (x1, y1)], col, max(0.8 * s, w), "cast" if depth > 2 else None)
        if snow is not None and depth < 3 and abs(math.cos(a)) > 0.5:
            sh.line([(x0, y0 - w * 0.6), (x1, y1 - w * 0.6)], snow, max(0.8 * s, w * 0.5))
        if depth > 0:
            for _ in range(rng.randint(2, 3)):
                limb(x1, y1, a + rng.uniform(-0.75, 0.75), L * rng.uniform(0.55, 0.74), w * 0.62, depth - 1)
    limb(x, base, math.pi / 2 + rng.uniform(-0.12, 0.12), h * 0.36, h * 0.035 + 1.5 * s, 4)


def bush(sh, x, base, w, h, s, rng, greens=LEAF, tone=1.0, cap=None):
    for _ in range(max(1, int(w / (36 * s)))):
        px = x + rng.uniform(0.15, 0.85) * w
        leaves(sh, px, base - h * rng.uniform(0.35, 0.6), w * rng.uniform(0.22, 0.4), h * rng.uniform(0.3, 0.5), s, rng, greens, tone=tone, cap=cap)


def fern(sh, x, base, s, rng, k=1.0, greens=LEAF):
    col = shade(rng.choice(greens), rng.uniform(0.8, 1.15))
    for i in range(7):
        a = math.pi * (0.12 + i / 6 * 0.76)
        L = rng.uniform(22, 40) * s * k
        pts = [(x - math.cos(a) * L * t, base - math.sin(a) * L * t + (t ** 2) * L * 0.5) for t in [j / 6 for j in range(7)]]
        sh.line(pts, col, 2.2 * s * k)
        sh.line(pts[:4], shade(col, 1.25), 0.9 * s * k)


def grass(sh, x0, x1, gy, s, rng, greens=LEAF, k=1.0, step=7):
    """Blades along a line of ground. / Des brins le long d'une ligne de sol."""
    x = x0
    while x < x1:
        y = gy(x) if callable(gy) else gy
        L = rng.uniform(6, 15) * s * k
        sh.line([(x, y + 2 * s), (x + rng.uniform(-4, 4) * s, y - L)], shade(rng.choice(greens), rng.uniform(0.8, 1.2)), 1.3 * s)
        x += rng.uniform(0.5, 1.5) * step * s


def forest(sh, tw, base, h, s, rng, greens=LEAF, dense=1.0, cap=None, trunks=True):
    """A forest seen from far: crowns of all heights one before the other, their trunks lost in the undergrowth.
    / Une forêt vue de loin : des cimes de toutes hauteurs les unes devant les autres, les troncs perdus dans le sous-bois."""
    fn = hd_bg.periodic(tw, rng, 5, h * 0.12)
    sh.poly([(0, base)] + [(x, base - h * 0.52 + fn(x)) for x in range(0, tw + 1, 10)] + [(tw, base)], shade(greens[2], 0.6))
    crowns = []
    x = 0.0
    while x < tw:
        hh = h * rng.uniform(0.55, 1.0) + fn(x)
        crowns.append((hh, x))
        x += rng.uniform(26, 60) * s / dense
    for hh, x in sorted(crowns, reverse=True):                                                        # the tall ones behind
        r = rng.uniform(26, 50) * s
        if trunks and rng.random() < 0.5:
            sh.line([(x, base - h * 0.2), (x + rng.uniform(-6, 6) * s, base - hh + r)], shade(BARK, rng.uniform(0.7, 1.0)), rng.uniform(3, 6) * s)
        leaves(sh, x, base - hh + r * 0.6, r * 1.2, r * 0.8, s, rng, greens, tone=0.62 + 0.42 * (1 - hh / (h * 1.1)) + 0.2, cap=cap)
        leaves(sh, x + rng.uniform(-20, 20) * s, base - hh * 0.62, r * 1.3, r * 0.8, s, rng, greens, tone=0.7, cap=None)
    x = 0.0
    while x < tw:                                                                                     # the undergrowth
        leaves(sh, x, base - h * rng.uniform(0.16, 0.30), 40 * s, 22 * s, s, rng, greens, tone=0.62)
        x += 46 * s
    sh.rect(0, base - h * 0.16, tw, base + 1, None, "Dark", 150)


def pines(sh, x0, x1, gy, s, rng, hmin=110, hmax=230, gap=(34, 96), col=(44, 74, 56), snow=None):
    x = x0
    while x < x1:
        pine(sh, x, (gy(x) if callable(gy) else gy) + rng.uniform(-4, 6) * s, rng.uniform(hmin, hmax) * s, s, rng, col, snow)
        x += rng.uniform(*gap) * s


def hills(tw, h, s, rng, mood, col, depth, y, f, n=4, amp=0.28, stage="far", trees=None, blur=0.8, cap=None, tex=0.5):
    """Rolling country, lit from one side. / Un pays de collines, éclairé d'un côté."""
    sh = Sheet(tw, h, s)
    fn = hd_bg.periodic(tw, rng, n, h * amp)
    top = lambda x: h * 0.42 + fn(x)
    sh.poly([(0, h)] + [(x, top(x)) for x in range(0, tw + 1, 6)] + [(tw, h)], col)
    for x in range(0, tw, int(30 * s)):                                                               # the slopes turned from the light
        if top(x + 20 * s) > top(x):
            sh.poly([(x, top(x)), (x + 30 * s, top(x + 30 * s)), (x + 46 * s, h), (x + 10 * s, h)], None, "Dark", 80)
        else:
            sh.poly([(x, top(x)), (x + 30 * s, top(x + 30 * s)), (x + 20 * s, top(x) + 50 * s), (x - 10 * s, top(x) + 60 * s)], None, "Light", 70)
    if cap is not None:
        sh.poly([(x, top(x)) for x in range(0, tw + 1, 6)] + [(x, top(x) + rng.uniform(4, 16) * s) for x in range(tw, -1, -12)], cap)
    if trees is not None:
        trees(sh, top)
    return {"img": sh.finish(rng, mood, depth=depth, blur=blur, tex=tex), "y": y, "f": f, "stage": stage}


# ---------------------------------------------------------------------------- the rock and the water / la roche et l'eau
def rock(sh, x, base, w, h, s, rng, col=None, cap=None, n=9):
    """A rock in ledges, something lying on its shoulders. / Un rocher à ressauts, quelque chose posé sur ses épaules."""
    col = col or rng.choice(ROCK)
    top = []
    for i in range(n + 1):
        k = i / n
        step = rng.choice((0.0, 0.0, 0.12, -0.10))
        top.append((x + w * k + rng.uniform(-10, 10) * s * min(1, w / (120 * s)), base - h * max(0.12, 0.25 + 0.75 * math.sin(math.pi * k) ** 1.6 + step) + rng.uniform(-6, 6) * s))
    sh.poly([(x - w * 0.10, base)] + top + [(x + w * 1.10, base)], col, "cast")
    for i in range(1, n, 2):
        ax, ay = top[i]
        sh.poly([(ax, ay), (ax + w * 0.10, ay + h * 0.2), (ax + w * 0.04, base), (ax - w * 0.08, base)], None, "dark", rng.randint(60, 120))
        sh.poly([(ax, ay), (ax - w * 0.09, ay + h * 0.16), (ax - w * 0.12, base - h * 0.1)], None, "light", rng.randint(50, 90))
    for (ax, ay), (bx, by) in zip(top, top[1:]):
        if by > ay:
            sh.poly([(ax, ay), (bx, by), (bx - 6 * s, base), (ax + 16 * s, base)], None, "dark", 130)
        if cap is not None:
            sh.poly([(ax, ay), (bx, by), (bx, by + rng.uniform(5, 16) * s), ((ax + bx) / 2, (ay + by) / 2 + rng.uniform(8, 24) * s), (ax, ay + rng.uniform(5, 16) * s)],
                    shade(cap, rng.uniform(0.9, 1.06)))
    for _ in range(max(2, int(w / (50 * s)))):
        cx, cy = x + rng.uniform(0.1, 0.9) * w, base - rng.uniform(0.1, 0.5) * h
        sh.line([(cx, cy), (cx + rng.uniform(-10, 10) * s, cy + rng.uniform(14, 34) * s)], shade(col, 0.6), 1.2 * s)
    return top


def cliff(sh, x0, x1, top, base, s, rng, col=None, cap=None, strata=True, capk=1.0):
    """A wall of rock: buttresses lit and shaded in turn, beds, cracks. / Une paroi : des contreforts tour à tour éclairés
    et à l'ombre, des strates, des fissures."""
    col = col or rng.choice(ROCK)
    xs = list(range(int(x0), int(x1) + 1, max(2, int(6 * s))))
    sh.poly([(x0, base)] + [(x, top(x)) for x in xs] + [(x1, base)], col, "cast")
    x = x0
    while x < x1:                                                                                     # the buttresses / les contreforts
        w = rng.uniform(24, 70) * s
        xa, xb = x, min(x1, x + w)
        ya, yb = top(xa) + 4 * s, top(xb) + 4 * s
        mark, v = (("dark", rng.randint(70, 150)) if rng.random() < 0.5 else ("light", rng.randint(40, 100)))
        sh.poly([(xa, ya), (xb, yb), (xb + rng.uniform(-10, 10) * s, base), (xa + rng.uniform(-10, 10) * s, base)], None, mark, v)
        if rng.random() < 0.5:
            sh.line([(xb, yb + rng.uniform(0, 30) * s), (xb + rng.uniform(-6, 6) * s, yb + rng.uniform(60, 200) * s)], shade(col, 0.5), rng.uniform(1.0, 2.2) * s)
        x += w
    if strata:
        y = min(top(x) for x in xs) + 20 * s
        while y < base:
            x = x0
            while x < x1:
                L = rng.uniform(40, 160) * s
                if y > top(min(x1, x + L / 2)) + 6 * s and rng.random() < 0.7:
                    yy = y + rng.uniform(-3, 3) * s
                    pts = [(x, yy), (x + L * 0.5, yy + rng.uniform(-2, 2) * s), (x + L, yy + rng.uniform(-3, 3) * s)]
                    tone, wide = shade(col, rng.choice((0.66, 0.72, 1.14))), rng.uniform(1.0, 2.4) * s
                    if yy > top(x) + 4 * s and yy > top(min(x1, x + L)) + 4 * s:                       # never past the edge of the rock
                        sh.line(pts, tone, wide)
                x += L + rng.uniform(10, 60) * s
            y += rng.uniform(16, 34) * s
    if cap is not None:
        x = x0
        while x < x1:
            w = rng.uniform(16, 50) * s
            xb = min(x1, x + w)
            sh.poly([(x, top(x) - 2 * s), (xb, top(xb) - 2 * s), (xb, top(xb) + rng.uniform(4, 14) * s * capk), ((x + xb) / 2, top((x + xb) / 2) + rng.uniform(8, 30) * s * capk),
                     (x, top(x) + rng.uniform(4, 14) * s * capk)], shade(cap if isinstance(cap[0], int) else rng.choice(cap), rng.uniform(0.9, 1.08)))
            x += w
    return col


def crest(x0, x1, hgt, base, fn=None, rl=120.0, rr=120.0, p=0.7, rng=None, step=38.0):
    """The top of a mass of rock that rises from x0 and falls back to x1, in facets and ledges. / Le sommet d'un massif
    qui monte de x0 et retombe en x1, en pans et en ressauts."""
    rng = rng or random.Random(int(x0 * 7 + x1))
    n = max(4, int((x1 - x0) / step))
    hs = [0.0]
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        k = max(0.0, min(1.0, (x - x0) / rl, (x1 - x) / rr))
        hs.append(hgt * k ** p * rng.uniform(0.70, 1.0) * (rng.choice((1.0, 1.0, 1.0, 0.84))))
    hs.append(0.0)

    def top(x):
        t = (x - x0) / max(1.0, x1 - x0) * n
        i = max(0, min(n - 1, int(t)))
        f = t - i
        return base - (hs[i] * (1 - f) + hs[i + 1] * f)
    return top


def water(sh, x0, x1, wy, y1, s, rng, col, glints, dense=1.0, sunx=None):
    """Still water: the sky lying on it in streaks, more of them far away. / De l'eau calme : le ciel couché dessus en
    traits, plus serrés au loin."""
    sh.rect(x0, wy, x1, y1, col)
    sh.rect(x0, wy, x1, y1, None, "pool", 120)
    n = int((x1 - x0) * (y1 - wy) / (500 * s * s) * dense)
    for _ in range(n):
        k = rng.random() ** 1.7
        py = wy + 1 * s + k * (y1 - wy - 2 * s)
        px = rng.uniform(x0, x1)
        if sunx is not None and rng.random() < 0.5:
            px = sunx + rng.gauss(0, 30 + 120 * k) * s
            if not x0 < px < x1:
                continue
        rw = rng.uniform(6, 26) * s * (0.5 + 1.6 * k)
        sh.rect(max(x0, px - rw), py, min(x1, px + rw), py + (1.0 + 1.4 * k) * s, rng.choice(glints))
    sh.rect(x0, wy, x1, wy + 5 * s, None, "light", 90)


def sea(tw, h, s, rng, mood, col, glints, y, sunx=None, depth=0.3, f=0.05):
    """The open sea to the horizon, painted into the sky when it hardly moves. / La pleine mer jusqu'à l'horizon."""
    sh = Sheet(tw, h, s)
    water(sh, 0, tw, 0, h, s, rng, col, glints, dense=1.4, sunx=sunx)
    return {"img": sh.finish(rng, mood, depth=depth, tex=0.3, bump_k=0.1), "y": y, "f": f, "stage": "sky"}


def falls(img, x, w, y0, y1, s, rng, col=(226, 240, 240), k=0.9):
    """Water falling: long threads, the wet rock between them, spray at the foot. / De l'eau qui tombe : de longs fils,
    la roche mouillée entre eux, des embruns au pied."""
    m = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(m)
    cx = x + w / 2
    for _ in range(int(w / s * 1.7)):
        px = x + w * min(1.0, max(0.0, rng.gauss(0.5, 0.22)))
        ya = y0 + rng.uniform(0, 0.6) ** 2 * (y1 - y0)
        yb = min(y1, ya + rng.uniform(0.25, 1.0) * (y1 - y0))
        fan = lambda yy: (px - cx) * 0.5 * (yy - y0) / max(1.0, y1 - y0)                              # it opens as it falls
        edge = 1.0 - min(1.0, abs(px - cx) / (w / 2)) ** 2 * 0.6
        d.line([(px + fan(ya), ya), (px + fan(yb) + rng.uniform(-2, 2) * s, yb)], fill=int(rng.randint(70, 255) * edge), width=max(1, int(rng.uniform(0.8, 2.4) * s)))
    m = m.filter(ImageFilter.GaussianBlur(0.8 * s)).point(lambda v: int(v * k))
    over = Image.new("RGBA", img.size, col + (0,))
    over.putalpha(m)
    img.alpha_composite(over)
    puff(img, [(x + w / 2 + rng.uniform(-w * 0.6, w * 0.6), y1 - 8 * s - i * 9 * s, (w * 0.5 + i * 5 * s)) for i in range(5)], col, 12 * s, 0.5)
    return img


def dune_line(sh, tw, base, h, s, rng, col=SAND, n=3):
    """Dunes: a sharp crest, the lee side in the shade. / Des dunes : une crête nette, le versant sous le vent à l'ombre."""
    fn = hd_bg.periodic(tw, rng, n, h * 0.5)
    top = lambda x: base - h * 0.5 + fn(x)
    sh.poly([(0, base + 1)] + [(x, top(x)) for x in range(0, tw + 1, 6)] + [(tw, base + 1)], col)
    step = int(12 * s)
    for x in range(0, tw, step):
        if top(x + step) > top(x) + 0.5:                                                              # going down to the right: the lee
            sh.poly([(x, top(x)), (x + step, top(x + step)), (x + step - 30 * s, base), (x - 60 * s, base)], None, "dark", 150)
        else:
            sh.poly([(x, top(x)), (x + step, top(x + step)), (x + step, top(x + step) + 10 * s), (x, top(x) + 10 * s)], None, "light", 110)
    for _ in range(int(tw / (40 * s))):                                                               # the ripples of the wind
        px, py = rng.uniform(0, tw), 0
        py = top(px) + rng.uniform(14, h * 0.7)
        if py < base:
            sh.line([(px, py), (px + rng.uniform(30, 90) * s, py + rng.uniform(-3, 3) * s)], shade(col, 0.86), 0.9 * s)
    return top


# ---------------------------------------------------------------------------- the ground in front / le sol devant
def front(tw, H, s, rng, mood, col, things=(), h=104, wavy=5, top=0.40, bands=(0.58, 0.80), gap=(90, 260), pools=0, tex=0.7, bump=0.4, lip=None,
          grassy=None, stones=True, sea=None):
    """The plane nearest to the eye: the ground, and a few things standing on it. / Le plan le plus proche : le sol et
    quelques objets posés dessus."""
    h = int(h * s)
    sh = Sheet(tw, h, s)
    fn = hd_bg.periodic(tw, rng, 4, wavy * s)
    gy0 = h * top
    gy = lambda x: gy0 + fn(x)
    sh.poly([(0, h)] + [(x, gy(x)) for x in range(0, tw + 1, 8)] + [(tw, h)], col)
    if lip is not None:                                                                               # a kerb, a sill of stone
        sh.poly([(x, gy(x)) for x in range(0, tw + 1, 8)] + [(x, gy(x) + 7 * s) for x in range(tw, -1, -8)], lip, "cast")
    if sea is not None:
        water(sh, 0, tw, gy0 - wavy * s, h, s, rng, col, sea, dense=1.3)
        bands, stones = (), False
    for band in bands:
        sh.rect(0, h * band, tw, h * band + 8 * s, None, "Dark", 80)
        sh.rect(0, h * band - 6 * s, tw, h * band - 2 * s, None, "Light", 60)
    if stones:
        for _ in range(int(tw / (30 * s))):
            px, py, r = rng.uniform(0, tw), rng.uniform(gy0 + 14 * s, h), rng.uniform(1.4, 4.0) * s
            sh.ellipse(px - r * 1.3, py - r * 0.8, px + r * 1.3, py + r * 0.8, shade(col, rng.uniform(0.7, 1.1)), "cast")
    if grassy is not None:
        grass(sh, 0, tw, gy, s, rng, grassy, 1.2, 5)
        for _ in range(int(tw / (120 * s))):
            px = rng.uniform(0, tw)
            fern(sh, px, gy(px) + rng.uniform(4, 16) * s, s, rng, rng.uniform(0.9, 1.6), grassy)
    x = rng.uniform(30, 120) * s
    while things and x < tw - 200 * s:
        x += rng.choice(things)(sh, x, gy(x), s, rng) + rng.uniform(*gap) * s
    for _ in range(pools):
        px = rng.uniform(0, tw)
        for dx in (0, -tw, tw):
            sh.ellipse(px + dx - 140 * s, gy0 - 30 * s, px + dx + 140 * s, gy0 + 50 * s, None, "pool", 200)
    sh.rect(0, gy0 - 4 * s, tw, gy0 + 9 * s, None, "Dark", 110)
    sh.rect(0, h * 0.86, tw, h + 4, None, "Dark", 150)
    return {"img": sh.finish(rng, mood, tex=tex, bump_k=bump, blur=0.5), "y": H - h, "f": 1.0, "stage": "near"}


def t_bags(cols=((156, 144, 112), (142, 130, 100), (168, 156, 124)), cap=None):
    def put(sh, x, gy, s, rng):
        w = sandbags(sh, x, gy, s, rng, cols=cols, cap=cap)
        sh.rect(x, gy - 30 * s, x + w, gy + 8 * s, None, "cast", 200)
        return w
    return put


def t_drums(sh, x, gy, s, rng):
    k = rng.randint(1, 3)
    for i in range(k):
        drum(sh, x + i * 24 * s, gy, s, rng.choice(((112, 70, 58), (84, 96, 76), (78, 90, 108), (120, 112, 96))))
        sh.rect(x + i * 24 * s, gy - 30 * s, x + i * 24 * s + 20 * s, gy + 6 * s, None, "cast")
        sh.rect(x + i * 24 * s + 12 * s, gy - 30 * s, x + i * 24 * s + 20 * s, gy + 6 * s, None, "dark", 120)
    return k * 24 * s


def t_crates(sh, x, gy, s, rng):
    crate(sh, x, gy + 6 * s, 40 * s, 32 * s, s, (136, 110, 80))
    crate(sh, x + 44 * s, gy + 6 * s, 30 * s, 24 * s, s, (150, 122, 88))
    sh.rect(x, gy - 26 * s, x + 74 * s, gy + 6 * s, None, "cast", 220)
    return 80 * s


def t_rocks(cols=ROCK, cap=None):
    def put(sh, x, gy, s, rng):
        w = rng.uniform(50, 120) * s
        rock(sh, x, gy + 8 * s, w, rng.uniform(22, 44) * s, s, rng, rng.choice(cols), cap, n=5)
        return w
    return put


def t_rubble(cols):
    def put(sh, x, gy, s, rng):
        for _ in range(rng.randint(5, 10)):
            rr, rx = rng.uniform(5, 17) * s, x + rng.uniform(0, 120) * s
            pts = [(rx - rr, gy + 8 * s), (rx - rr * rng.uniform(0.4, 0.8), gy - rr * rng.uniform(0.5, 0.9)), (rx + rr * rng.uniform(0.2, 0.6), gy - rr), (rx + rr, gy + 8 * s)]
            sh.poly(pts, shade(rng.choice(cols), rng.uniform(0.7, 0.95)), "cast")
            sh.poly([pts[2], pts[3], (rx + rr * 0.2, gy + 8 * s)], None, "dark", 150)
        return 120 * s
    return put


def t_bush(greens=LEAF, cap=None):
    def put(sh, x, gy, s, rng):
        w = rng.uniform(70, 150) * s
        bush(sh, x, gy + 12 * s, w, rng.uniform(40, 64) * s, s, rng, greens, cap=cap)
        return w
    return put


def t_logs(cap=None):
    def put(sh, x, gy, s, rng):
        for j in range(3):
            for i in range(3 - j):
                cx, cy = x + (i + j * 0.5) * 24 * s + 12 * s, gy + 4 * s - j * 20 * s - 10 * s
                sh.ellipse(cx - 11 * s, cy - 11 * s, cx + 11 * s, cy + 11 * s, shade((112, 86, 62), rng.uniform(0.8, 1.1)), "cast")
                sh.ellipse(cx - 6 * s, cy - 6 * s, cx + 6 * s, cy + 6 * s, (150, 122, 88))
        if cap is not None:
            sh.ellipse(x + 16 * s, gy - 62 * s, x + 56 * s, gy - 50 * s, cap)
        return 80 * s
    return put


def t_posts(col=(84, 70, 56), wire=True):
    """Stakes and their wire. / Des piquets et leur fil."""
    def put(sh, x, gy, s, rng):
        n = rng.randint(3, 5)
        tops = []
        for i in range(n):
            px = x + i * 34 * s
            sh.line([(px, gy + 8 * s), (px + rng.uniform(-4, 4) * s, gy - 34 * s)], col, 3 * s, "cast")
            tops.append((px, gy - 30 * s))
        if wire:
            for dy in (0, 12):
                sh.line([(px + (3 * s if i % 2 else -3 * s), py + dy * s + (4 * s if i % 2 else 0)) for i, (px, py) in enumerate(tops)], (50, 48, 48), 0.8 * s)
        return n * 34 * s
    return put


def snowcap(layer, s, col=(222, 230, 244), k=0.8, drop=46):
    """Snow on the heights of a range. / La neige des sommets d'une chaîne."""
    img = layer["img"]
    a = img.getchannel("A")
    cap = ImageChops.subtract(a, ImageChops.offset(a, 0, int(drop * s))).filter(ImageFilter.GaussianBlur(3 * s))
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    over.paste(col + (255,), (0, 0), cap.point(lambda v: int(v * k)))
    img.alpha_composite(over)
    return layer


def smoke(img, x, y, s, rng, col=(60, 56, 58), n=9, rise=26, k=0.5, lean=10):
    """A column of smoke over a finished plane. / Une colonne de fumée sur un plan fini."""
    return puff(img, [(x + i * lean * s + rng.uniform(-8, 8) * s, y - i * rise * s, (14 + i * 7) * s) for i in range(n)], col, 10 * s, k)

