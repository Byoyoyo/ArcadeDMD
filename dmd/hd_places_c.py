"""Pieces shared by the places of the Metal Slug games: a camp, wrecks, a harbour, works of iron.
Our own drawings, nothing comes from a game. / Des pièces communes aux lieux : un camp, des épaves, un port, des
ouvrages de fer."""
import math

from .hd_real import INSIDE, IRON, WOOD, rivets, shade
from .hd_places_b import CONCRETE, WARM, lamp_post, masonry

RUST = ((132, 82, 58), (118, 72, 54), (146, 96, 64), (104, 70, 58), (126, 100, 78))
CANVAS = ((112, 116, 84), (126, 122, 92), (98, 104, 78), (138, 130, 100))
CONT = ((124, 62, 48), (52, 92, 100), (166, 130, 62), (72, 84, 100), (110, 116, 104), (150, 84, 50), (60, 96, 70))
STEEL = (98, 104, 106)


def tent(sh, x, base, w, h, s, rng, col=None, cap=None, lit=False):
    """A tent of canvas, its ropes. / Une tente de toile, ses haubans."""
    col = col or rng.choice(CANVAS)
    a, b = (x + w * 0.16, base - h), (x + w * 0.78, base - h)
    sh.poly([(x, base + 1), a, b, (x + w, base + 1)], col, "cast")
    sh.poly([b, (x + w, base + 1), (x + w * 0.58, base + 1)], None, "dark", 150)
    sh.poly([(x, base + 1), a, (a[0] + w * 0.2, a[1]), (x + w * 0.2, base + 1)], None, "light", 60)
    dx = x + w * 0.80
    sh.poly([(b[0] + 1 * s, b[1] + 8 * s), (dx + 10 * s, base + 1), (dx - 14 * s, base + 1)], WARM if lit else INSIDE)
    if lit:
        sh.poly([(b[0] + 1 * s, b[1] + 8 * s), (dx + 10 * s, base + 1), (dx - 14 * s, base + 1)], None, "lamp", 170)
        sh.ellipse(dx - 50 * s, base - h, dx + 60 * s, base + 40 * s, None, "pool", 220)
        sh.lamps.append((dx, base - h * 0.3))
    for k in (0.3, 0.5, 0.66):                                                                       # the seams / les coutures
        sh.line([(a[0] + (b[0] - a[0]) * k, a[1]), (x + w * k * 0.9, base)], shade(col, 0.8), 0.8 * s)
    for px, tx in ((a[0], x - 16 * s), (b[0], x + w + 18 * s)):
        sh.line([(px, a[1]), (tx, base)], (70, 64, 54), 0.7 * s)
    if cap is not None:
        sh.poly([(a[0] - 4 * s, a[1] + 3 * s), (a[0], a[1] - 4 * s), (b[0], b[1] - 4 * s), (b[0] + 6 * s, b[1] + 6 * s), ((a[0] + b[0]) / 2, a[1] + 2 * s)], cap)


def camo_net(sh, x0, x1, top, base, s, rng, cols=((84, 96, 60), (104, 104, 70), (66, 78, 56), (120, 110, 80)), cap=None):
    """A net of camouflage hung between poles. / Un filet de camouflage tendu entre des perches."""
    n = max(2, int((x1 - x0) / (90 * s)))
    xs = [x0 + i * (x1 - x0) / n for i in range(n + 1)]
    for px in xs:
        sh.line([(px, base), (px + rng.uniform(-4, 4) * s, top - 6 * s)], (80, 66, 50), 3 * s, "cast")
    up, low = [], []
    for i in range(n):
        for k in range(8):
            t = k / 8
            px = xs[i] + (xs[i + 1] - xs[i]) * t
            up.append((px, top + 18 * s * 4 * t * (1 - t)))
            low.append((px, top + rng.uniform(34, 70) * s + 26 * s * 4 * t * (1 - t)))
    up.append((xs[-1], top))
    low.append((xs[-1], top + 40 * s))
    sh.poly(up + low[::-1], cols[0], "cast")
    for _ in range(int((x1 - x0) / (7 * s))):                                                        # the patches / les lambeaux
        px = rng.uniform(x0, x1)
        py = top + rng.uniform(6, 60) * s
        r = rng.uniform(4, 10) * s
        sh.poly([(px + math.cos(a) * r * rng.uniform(0.6, 1.3), py + math.sin(a) * r * rng.uniform(0.4, 0.9)) for a in [math.tau * i / 6 for i in range(6)]],
                shade(rng.choice(cols), rng.uniform(0.8, 1.15)) if cap is None or rng.random() < 0.88 or py > top + 30 * s else cap)
    sh.poly([(x0, top + 30 * s), (x1, top + 30 * s), (x1, top + 80 * s), (x0, top + 80 * s)], None, "dark", 70)


def plane_wreck(sh, x, base, w, s, rng, col=(112, 122, 118), cap=None):
    """An aircraft that came down: the body broken in two, a wing in the air. / Un avion tombé : le fuselage en deux,
    une aile en l'air."""
    r = w * 0.065
    k = x + w * 0.46                                                                                 # where it broke / la cassure
    sh.poly([(x + w * 0.18, base - r * 1.5), (x + w * 0.36, base - r * 1.7), (x + w * 0.62, base - r * 5.2), (x + w * 0.52, base - r * 5.4)], shade(col, 0.9), "cast")   # the wing
    sh.poly([(x + w * 0.36, base - r * 1.7), (x + w * 0.62, base - r * 5.2), (x + w * 0.58, base - r * 5.3), (x + w * 0.30, base - r * 1.6)], None, "dark", 130)
    front = [(x, base - r * 0.9), (x + w * 0.03, base - r * 1.6), (x + w * 0.10, base - r * 2.1), (k - 10 * s, base - r * 2.3), (k, base - r * 1.9), (k - 14 * s, base - r * 1.2),
             (k + 4 * s, base - r * 0.5), (k - 8 * s, base + 2 * s), (x + w * 0.04, base + 2 * s)]
    sh.poly(front, col, "cast")
    sh.poly([(x, base - r * 0.9), (k - 14 * s, base - r * 1.2), (k + 4 * s, base - r * 0.5), (k - 8 * s, base + 2 * s), (x + w * 0.04, base + 2 * s)], None, "dark", 140)
    sh.poly([(x + w * 0.04, base - r * 1.7), (x + w * 0.10, base - r * 2.08), (k - 30 * s, base - r * 2.22), (k - 30 * s, base - r * 2.0)], None, "light", 110)
    sh.poly([(x + w * 0.05, base - r * 1.75), (x + w * 0.10, base - r * 2.6), (x + w * 0.17, base - r * 2.7), (x + w * 0.20, base - r * 2.15)], (30, 38, 44))   # the glass
    for kx in (0.09, 0.13):
        sh.line([(x + w * kx, base - r * 2.6), (x + w * (kx + 0.02), base - r * 2.0)], shade(col, 0.7), 1.2 * s)
    sh.poly([(k - 16 * s, base - r * 2.2), (k, base - r * 1.9), (k - 14 * s, base - r * 1.2), (k + 4 * s, base - r * 0.5), (k - 14 * s, base - r * 0.2)], (22, 24, 26))
    sh.ellipse(k - 50 * s, base - r * 3.4, k + 20 * s, base - r * 0.6, None, "Dark", 170)            # it burnt there
    t0 = x + w * 0.54                                                                                # the tail, thrown further
    tail = [(t0, base - r * 0.3), (t0 + 14 * s, base - r * 1.5), (t0 - 4 * s, base - r * 2.2), (t0 + w * 0.2, base - r * 2.6), (x + w * 0.94, base - r * 2.2), (x + w, base - r * 1.5),
            (x + w * 0.9, base + 2 * s), (t0 + 8 * s, base + 2 * s)]
    sh.poly(tail, col, "cast")
    sh.poly([(t0, base - r * 0.3), (t0 + w * 0.2, base - r * 1.3), (x + w, base - r * 1.5), (x + w * 0.9, base + 2 * s), (t0 + 8 * s, base + 2 * s)], None, "dark", 130)
    sh.poly([(x + w * 0.80, base - r * 2.4), (x + w * 0.88, base - r * 6.0), (x + w * 0.96, base - r * 6.0), (x + w * 0.97, base - r * 2.2)], shade(col, 0.96), "cast")   # the fin
    sh.poly([(x + w * 0.92, base - r * 6.0), (x + w * 0.96, base - r * 6.0), (x + w * 0.97, base - r * 2.2), (x + w * 0.93, base - r * 2.2)], None, "dark", 120)
    sh.poly([(x + w * 0.76, base - r * 2.3), (x + w * 0.99, base - r * 2.9), (x + w * 1.03, base - r * 2.7), (x + w * 0.80, base - r * 2.0)], shade(col, 0.8), "cast")
    ex = x + w * 0.30                                                                                # an engine and its blades
    sh.ellipse(ex - 6 * s, base - r * 2.6, ex + 44 * s, base - r * 1.0, shade(col, 0.74), "cast")
    sh.ellipse(ex - 8 * s, base - r * 2.3, ex + 6 * s, base - r * 1.3, (30, 30, 32))
    for a in (0.5, 2.4, 4.4):
        sh.line([(ex, base - r * 1.8), (ex + math.cos(a) * 30 * s, base - r * 1.8 - math.sin(a) * 30 * s)], (40, 40, 42), 2.6 * s)
    for kx in (0.12, 0.22, 0.34, 0.62, 0.74):                                                        # the seams of the skin
        sh.line([(x + w * kx, base - r * 2.2), (x + w * kx - 3 * s, base - r * 0.2)], shade(col, 0.74), 0.8 * s)
    if cap is not None:
        for (ax, ay), (bx, by) in ((front[2], front[3]), (tail[3], tail[4]), ((x + w * 0.52, base - r * 5.4), (x + w * 0.62, base - r * 5.2))):
            sh.poly([(ax, ay - 2 * s), (bx, by - 2 * s), (bx, by + 5 * s), ((ax + bx) / 2, (ay + by) / 2 + 9 * s), (ax, ay + 5 * s)], cap)
    sh.rect(x, base - 10 * s, x + w, base + 2 * s, None, "Dark", 150)


def boat_wreck(sh, x, base, w, s, rng, col=(104, 80, 58)):
    """A fishing boat left on the shore, lying on her side. / Une barque de pêche laissée sur la grève, couchée."""
    h = w * 0.24
    hull = [(x, base - h * 0.74), (x + w * 0.10, base + 1), (x + w * 0.80, base + 3 * s), (x + w, base - h), (x + w * 0.9, base - h * 1.04), (x + w * 0.5, base - h * 0.74),
            (x + w * 0.1, base - h * 0.84)]
    sh.poly(hull, col, "cast")
    for k in (0.25, 0.5, 0.75):                                                                      # the strakes / les bordés
        sh.line([(x + w * 0.03, base - h * (0.74 - k * 0.6)), (x + w * 0.5, base - h * (0.72 - k * 0.72)), (x + w * 0.96, base - h * (1.0 - k * 0.9))], shade(col, 0.7), 0.9 * s)
    sh.poly([(x, base - h * 0.74), (x + w * 0.1, base - h * 0.84), (x + w * 0.5, base - h * 0.74), (x + w * 0.9, base - h * 1.04), (x + w, base - h), (x + w * 0.5, base - h * 0.62),
             (x + w * 0.1, base - h * 0.7)], shade(rng.choice(((70, 104, 110), (150, 70, 56), (200, 190, 166))), 0.8))
    bx = x + w * rng.uniform(0.3, 0.5)                                                               # where she is stove in
    sh.poly([(bx, base - h * 0.5), (bx + w * 0.16, base - h * 0.56), (bx + w * 0.2, base - h * 0.1), (bx + w * 0.02, base - h * 0.06)], (20, 18, 18))
    for i in range(4):
        sh.line([(bx + w * 0.03 + i * w * 0.045, base - h * 0.52), (bx + w * 0.04 + i * w * 0.045, base - h * 0.08)], shade(col, 1.3), 1.6 * s)
    cx = x + w * 0.58                                                                                # what is left of the cabin
    sh.poly([(cx, base - h * 0.76), (cx + 4 * s, base - h * 1.5), (cx + w * 0.2, base - h * 1.62), (cx + w * 0.22, base - h * 0.9)], (176, 170, 150), "cast")
    sh.rect(cx + w * 0.05, base - h * 1.42, cx + w * 0.15, base - h * 1.14, INSIDE)
    sh.line([(x + w * 0.34, base - h * 0.76), (x + w * 0.22, base - h * 2.3)], shade(WOOD, 0.9), 2.4 * s, "cast")
    sh.poly([(x, base - h * 0.3), (x + w * 0.10, base + 1), (x + w * 0.80, base + 3 * s), (x + w * 0.9, base - h * 0.3)], None, "Dark", 110)


def bow_wreck(sh, x, base, w, h, s, rng, cols=RUST):
    """The bow of a ship of iron standing out of the sand, eaten by rust. / L'étrave d'un navire de fer qui sort du
    sable, mangée de rouille."""
    col = cols[0]
    pts = [(x, base + 2 * s), (x + w * 0.10, base - h * 0.62), (x + w * 0.30, base - h * 0.92), (x + w * 0.52, base - h), (x + w * 0.66, base - h * 0.5), (x + w * 0.72, base - h * 0.56),
           (x + w * 0.84, base - h * 0.2), (x + w, base + 2 * s)]
    sh.poly(pts, col, "cast")
    sh.poly([(x + w * 0.52, base - h), (x + w * 0.66, base - h * 0.5), (x + w * 0.72, base - h * 0.56), (x + w * 0.84, base - h * 0.2), (x + w, base + 2 * s), (x + w * 0.6, base + 2 * s)],
            None, "dark", 150)
    def roof(px):                                                                                    # how high the iron goes at px
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            if ax <= px <= bx:
                return ay + (by - ay) * (px - ax) / max(1e-6, bx - ax)
        return base
    y = base - h * 0.94
    while y < base:                                                                                  # the plates / les tôles
        px = x + rng.uniform(0, 20) * s
        while px < x + w:
            pw = rng.uniform(26, 50) * s
            if y > roof(px) + 2 * s and y > roof(min(x + w, px + pw)) + 2 * s:
                if rng.random() < 0.5:
                    sh.rect(px, y, px + pw, y + 22 * s, shade(rng.choice(cols), rng.uniform(0.84, 1.1)))
                sh.rect(px, y, px + pw, y + 1.2 * s, shade(col, 0.66))
                sh.rect(px + pw - 1.2 * s, y, px + pw, y + 22 * s, shade(col, 0.66))
            px += pw
        y += 22 * s
    sh.poly(pts[:4] + [(x + w * 0.5, base - h * 0.86), (x + w * 0.3, base - h * 0.8), (x + w * 0.12, base - h * 0.5)], shade(col, 0.6))   # the rail gone dark
    for _ in range(3):                                                                               # portholes / des hublots
        px, py = x + rng.uniform(0.2, 0.5) * w, base - rng.uniform(0.3, 0.7) * h
        sh.ellipse(px - 5 * s, py - 5 * s, px + 5 * s, py + 5 * s, (18, 18, 20))
        sh.ellipse(px - 7 * s, py - 7 * s, px + 7 * s, py + 7 * s, None, "hole", 140)
        sh.poly([(px - 3 * s, py + 5 * s), (px + 3 * s, py + 5 * s), (px + 1 * s, py + rng.uniform(30, 60) * s)], None, "Dark", 150)
    sh.poly([(x + w * 0.58, base - h * 0.74), (x + w * 0.66, base - h * 0.5), (x + w * 0.6, base - h * 0.2), (x + w * 0.5, base - h * 0.36)], (20, 18, 18))   # a hole in her side
    for _ in range(7):
        cx = x + rng.uniform(0.1, 0.9) * w
        sh.poly([(cx, base - h * rng.uniform(0.3, 0.8)), (cx + 8 * s, base - h * 0.5), (cx + 3 * s, base - h * rng.uniform(0.0, 0.2))], None, "Dark", 110)
    sh.line([(x + w * 0.3, base - h * 0.92), (x + w * 0.2, base - h * 1.3)], shade(col, 0.7), 2 * s)   # a stanchion left


def pyramid(sh, x, base, w, h, s, rng, cols, steps=7, scaffold=True, masonry_=None):
    """A pyramid in steps, a stair up its middle, a scaffold of timber against it. / Une pyramide à degrés, un escalier
    au milieu, un échafaudage de bois contre elle."""
    sh_ = h / steps
    for i in range(steps):
        k0 = i / steps
        x0, x1 = x + w * 0.5 * k0 * 0.86, x + w - w * 0.5 * k0 * 0.86
        y1, y0 = base - i * sh_, base - (i + 1) * sh_
        masonry(sh, x0, y0, x1, y1 + 1, s, rng, cols, bw=46, bh=sh_ / s / 2.0)
        sh.rect(x0, y0, x1, y1, None, "cast")
        sh.rect(x0 - 3 * s, y0 - 3 * s, x1 + 3 * s, y0 + 2 * s, shade(cols[2], 1.1), "cast")
        sh.rect(x0, y0 + 2 * s, x1, y0 + 12 * s, None, "dark", 100)
        sh.poly([(x1 - w * 0.07, y0), (x1, y0), (x1, y1), (x1 - w * 0.03, y1)], None, "dark", 110)   # the far corner turns from the light
    cx, sw = x + w / 2, w * 0.10                                                                      # the stair / l'escalier
    top = base - h
    sh.poly([(cx - sw, base), (cx - sw * 0.5, top), (cx + sw * 0.5, top), (cx + sw, base)], shade(cols[2], 1.04), "cast")
    y = top
    while y < base:
        k = (y - top) / h
        sh.line([(cx - sw * (0.5 + 0.5 * k), y), (cx + sw * (0.5 + 0.5 * k), y)], shade(cols[0], 0.64), 0.9 * s)
        y += 5 * s
    for sx in (-1, 1):
        sh.poly([(cx + sx * sw, base), (cx + sx * sw * 0.5, top), (cx + sx * (sw * 0.5 + 6 * s), top), (cx + sx * (sw + 9 * s), base)], shade(cols[1], 0.9 if sx > 0 else 1.06), "cast")
    tw_ = w * 0.16                                                                                   # the house on top
    masonry(sh, cx - tw_, top - sh_ * 1.3, cx + tw_, top + 1, s, rng, cols, bw=30, bh=14)
    sh.rect(cx - tw_ - 5 * s, top - sh_ * 1.3 - 6 * s, cx + tw_ + 5 * s, top - sh_ * 1.3, shade(cols[2], 1.1), "cast")
    sh.rect(cx - 12 * s, top - sh_ * 0.9, cx + 12 * s, top, (16, 12, 12))
    sh.rect(cx - 15 * s, top - sh_ * 0.9 - 3 * s, cx + 15 * s, top, None, "hole")
    if scaffold:
        sx0, sx1 = x + w * 0.10, x + w * 0.34
        levels = [base - k * 46 * s for k in range(1, int(h * 0.6 / (46 * s)) + 1)]
        px = sx0
        while px <= sx1 + 1:
            sh.line([(px, base), (px + rng.uniform(-3, 3) * s, levels[-1] - 18 * s)], shade(WOOD, 1.2), 2.6 * s, "cast")
            px += (sx1 - sx0) / 3
        for yy in levels:
            sh.rect(sx0 - 8 * s, yy - 3 * s, sx1 + 8 * s, yy, shade(WOOD, 1.5), "cast")
            sh.line([(sx0, yy), (sx0 + (sx1 - sx0) / 3, yy + 46 * s)], shade(WOOD, 1.0), 1.4 * s)
    for _ in range(int(w / (40 * s))):                                                               # the sand come up against it
        px = x + rng.uniform(-0.05, 1.0) * w
        sh.ellipse(px - rng.uniform(30, 70) * s, base - rng.uniform(6, 20) * s, px + rng.uniform(30, 70) * s, base + 12 * s, (198, 174, 126))


def lattice(sh, a, b, s, col, width=8, n=None, w=1.4):
    """A girder of lattice from a to b. / Une poutre en treillis de a à b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * width * s / 2, dx / L * width * s / 2
    n = n or max(3, int(L / (width * s * 1.2)))
    sh.line([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny)], col, w * s, "cast")
    sh.line([(a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny)], col, w * s)
    pts = []
    for i in range(n + 1):
        t = i / n
        sgn = 1 if i % 2 else -1
        pts.append((a[0] + dx * t + nx * sgn, a[1] + dy * t + ny * sgn))
    sh.line(pts, shade(col, 0.86), max(0.8, w * 0.7) * s)


def crane(sh, x, base, h, s, rng, col=None, to=1, blinks=None, load=True):
    """A crane of the quay on its portal, its jib over the water. / Une grue de quai sur son portique."""
    col = col or rng.choice(((150, 90, 56), (166, 132, 60), (96, 110, 108), (140, 70, 54)))
    pw = h * 0.20
    py = base - h * 0.34
    for sx in (-1, 1):
        sh.line([(x + sx * pw, base), (x + sx * pw * 0.62, py)], col, 5 * s, "cast")
    sh.line([(x - pw * 0.9, base - h * 0.08), (x + pw * 0.7, py - 4 * s)], shade(col, 0.8), 1.8 * s)
    sh.line([(x + pw * 0.9, base - h * 0.08), (x - pw * 0.7, py - 4 * s)], shade(col, 0.8), 1.8 * s)
    sh.rect(x - pw * 0.8, py - 7 * s, x + pw * 0.8, py + 3 * s, col, "cast")
    sh.rect(x - pw * 0.8, py - 7 * s, x + pw * 0.8, py - 5 * s, shade(col, 1.3))
    cab0, cab1 = x - to * pw * 0.9, x + to * pw * 0.7                                                # the house of the machine
    sh.rect(min(cab0, cab1), py - 46 * s, max(cab0, cab1), py - 7 * s, shade(col, 0.8), "cast")
    sh.rect(max(cab0, cab1) - 10 * s, py - 46 * s, max(cab0, cab1), py - 7 * s, None, "dark", 130)
    wx = x + to * pw * 0.42
    sh.rect(wx - 9 * s, py - 38 * s, wx + 9 * s, py - 22 * s, WARM)
    sh.rect(wx - 9 * s, py - 38 * s, wx + 9 * s, py - 22 * s, None, "lamp", 170)
    sh.ellipse(wx - 50 * s, py - 70 * s, wx + 50 * s, py + 30 * s, None, "pool", 200)
    sh.lamps.append((wx, py - 30 * s))
    sh.rect(x - to * pw * 1.3, py - 34 * s, x - to * pw * 0.9, py - 10 * s, (40, 40, 44), "cast")     # the counterweight
    apex = (x - to * pw * 0.3, base - h)
    foot = (x + to * pw * 0.6, py - 42 * s)
    tip = (x + to * h * 0.64, base - h * 0.90)
    sh.line([(x - to * pw * 0.8, py - 46 * s), apex], col, 3 * s, "cast")
    sh.line([(x + to * pw * 0.2, py - 46 * s), apex], col, 3 * s, "cast")
    lattice(sh, foot, tip, s, col, width=9)
    mid = ((foot[0] + tip[0]) / 2, (foot[1] + tip[1]) / 2)
    for p in (tip, mid):
        sh.line([apex, p], (36, 36, 40), 0.8 * s)
    hy = base - h * rng.uniform(0.36, 0.56)
    sh.line([tip, (tip[0], hy)], (36, 36, 40), 0.8 * s)
    sh.rect(tip[0] - 4 * s, hy, tip[0] + 4 * s, hy + 8 * s, (50, 48, 48), "cast")
    sh.d.arc([(tip[0] - 4 * s) * 2, (hy + 6 * s) * 2, (tip[0] + 4 * s) * 2, (hy + 16 * s) * 2], 0, 200, fill=(50, 48, 48), width=max(1, int(1.6 * s * 2)))
    if load and rng.random() < 0.5:
        container(sh, tip[0] - 40 * s, hy + 50 * s, s, rng, w=80, h=34)
        for dx in (-34, 34):
            sh.line([(tip[0], hy + 8 * s), (tip[0] + dx * s, hy + 16 * s)], (36, 36, 40), 0.8 * s)
    if blinks is not None:
        blinks.append(apex)
    return tip


def container(sh, x, base, s, rng, w=118, h=46, col=None):
    col = shade(col or rng.choice(CONT), rng.uniform(0.86, 1.08))
    w, h = w * s, h * s
    sh.rect(x, base - h, x + w, base, col, "cast")
    px = x + 4 * s
    while px < x + w - 12 * s:
        sh.rect(px, base - h + 3 * s, px + 2 * s, base - 3 * s, shade(col, 0.8))
        px += 5 * s
    sh.rect(x, base - h, x + w, base - h + 3 * s, shade(col, 1.2))
    sh.rect(x, base - 3 * s, x + w, base, shade(col, 0.6))
    sh.rect(x + w - 12 * s, base - h, x + w, base, shade(col, 0.74))
    for dx in (9, 4):
        sh.rect(x + w - dx * s, base - h + 3 * s, x + w - dx * s + 1.2 * s, base - 3 * s, shade(col, 1.3))
    if rng.random() < 0.6:
        px = x + rng.uniform(0.1, 0.7) * w
        sh.poly([(px, base - h), (px + rng.uniform(10, 26) * s, base - h), (px + rng.uniform(2, 12) * s, base - h * rng.uniform(0.2, 0.6))], None, "Dark", 110)
    return w


def stack(sh, x, base, s, rng, cols=3, rows=3, w=118, h=46):
    for c in range(cols):
        for r in range(rng.randint(1, rows)):
            container(sh, x + c * (w + 3) * s + rng.uniform(-3, 3) * s, base - r * h * s, s, rng, w, h)
    return cols * (w + 3) * s


def ship(sh, x, wy, w, s, rng, mood, hull=(52, 56, 64), band=(120, 52, 44), blinks=None):
    """A cargo ship alongside: the long flank, its portholes, a white castle, a funnel. / Un cargo à quai : le long
    flanc, ses hublots, un château blanc, une cheminée."""
    hh = w * 0.10
    deck = wy - hh
    pts = [(x + w * 0.015, wy + 8 * s), (x, deck - hh * 0.12), (x + w * 0.06, deck), (x + w * 0.80, deck), (x + w * 0.86, deck - hh * 0.26), (x + w, deck - hh * 0.36), (x + w * 0.93, wy + 8 * s)]
    sh.poly(pts, hull, "cast")
    sh.poly([(x + w * 0.015, wy + 8 * s), (x + w * 0.012, wy - 6 * s), (x + w * 0.945, wy - 6 * s), (x + w * 0.93, wy + 8 * s)], band)
    sh.poly([(x, deck - hh * 0.12), (x + w * 0.06, deck), (x + w * 0.80, deck), (x + w * 0.86, deck - hh * 0.26), (x + w, deck - hh * 0.36), (x + w * 0.99, deck - hh * 0.2),
             (x + w * 0.86, deck - hh * 0.1), (x + w * 0.8, deck + 5 * s), (x + w * 0.06, deck + 5 * s)], shade(hull, 1.5))
    sh.poly([(x + w * 0.86, deck), (x + w, deck - hh * 0.36), (x + w * 0.93, wy + 8 * s), (x + w * 0.84, wy + 8 * s)], None, "dark", 120)
    px = x + w * 0.05
    while px < x + w * 0.9:                                                                          # the plates and what runs down them
        sh.line([(px, deck + 6 * s), (px, wy - 6 * s)], shade(hull, 0.8), 0.7 * s)
        if rng.random() < 0.3:
            sh.poly([(px, deck + 8 * s), (px + 6 * s, deck + 8 * s), (px + 2 * s, wy - rng.uniform(4, 20) * s)], None, "Dark", 120)
        px += rng.uniform(26, 44) * s
    px = x + w * 0.08
    while px < x + w * 0.78:                                                                         # portholes / des hublots
        lit = rng.random() < mood["lamps"] * 0.7
        sh.ellipse(px - 3 * s, deck + hh * 0.36, px + 3 * s, deck + hh * 0.36 + 6 * s, WARM if lit else (20, 22, 26))
        if lit:
            sh.ellipse(px - 5 * s, deck + hh * 0.36 - 2 * s, px + 5 * s, deck + hh * 0.36 + 8 * s, None, "lamp", 190)
            sh.lamps.append((px, deck + hh * 0.36 + 3 * s))
        px += rng.uniform(18, 30) * s
    white = (198, 196, 186)
    c0, c1 = x + w * 0.10, x + w * 0.36                                                              # the castle aft / le château
    for i, (a, b, hgt) in enumerate(((c0, c1, 30), (c0 + 14 * s, c1 - 16 * s, 26), (c0 + 30 * s, c1 - 44 * s, 22))):
        y1 = deck - sum((30, 26, 22)[:i]) * s
        sh.rect(a, y1 - hgt * s, b, y1, shade(white, 1.0 - i * 0.03), "cast")
        sh.rect(b - 10 * s, y1 - hgt * s, b, y1, None, "dark", 110)
        sh.rect(a - 4 * s, y1 - hgt * s - 2 * s, b + 4 * s, y1 - hgt * s, shade(white, 0.7), "cast")
        wx = a + 8 * s
        while wx < b - 12 * s:
            lit = rng.random() < mood["lamps"] * (1.4 if i == 2 else 0.7)
            sh.rect(wx, y1 - hgt * s + 7 * s, wx + 8 * s, y1 - hgt * s + 15 * s, WARM if lit else (30, 36, 44))
            if lit:
                sh.rect(wx, y1 - hgt * s + 7 * s, wx + 8 * s, y1 - hgt * s + 15 * s, None, "lamp", 170)
            wx += 14 * s
    fx, fy = c0 + 52 * s, deck - 78 * s                                                              # the funnel / la cheminée
    sh.poly([(fx, fy), (fx + 4 * s, fy - 46 * s), (fx + 34 * s, fy - 46 * s), (fx + 34 * s, fy)], shade(hull, 0.8), "cast")
    sh.poly([(fx + 2 * s, fy - 22 * s), (fx + 3.4 * s, fy - 36 * s), (fx + 34 * s, fy - 36 * s), (fx + 34 * s, fy - 22 * s)], band)
    sh.rect(fx + 24 * s, fy - 46 * s, fx + 34 * s, fy, None, "dark", 130)
    for mx, mh in ((x + w * 0.44, 120), (x + w * 0.70, 104)):                                        # masts and their booms
        sh.line([(mx, deck), (mx, deck - mh * s)], (150, 140, 110), 3 * s, "cast")
        sh.line([(mx - 14 * s, deck - mh * s + 16 * s), (mx + 14 * s, deck - mh * s + 16 * s)], (150, 140, 110), 1.6 * s)
        for sx in (-1, 1):
            sh.line([(mx, deck - 8 * s), (mx + sx * mh * 0.6 * s, deck - mh * 0.62 * s)], (150, 140, 110), 2 * s)
            sh.line([(mx, deck - mh * s + 6 * s), (mx + sx * mh * 0.6 * s, deck - mh * 0.62 * s)], (40, 40, 44), 0.7 * s)
        if blinks is not None:
            blinks.append((mx, deck - mh * s))
    px = x + w * 0.38                                                                                # hatches, a rail
    while px < x + w * 0.80:
        if abs(px - (x + w * 0.44)) > 16 * s and abs(px - (x + w * 0.70)) > 16 * s:
            sh.rect(px, deck - 9 * s, px + 40 * s, deck, (86, 84, 80), "cast")
        px += 56 * s
    sh.line([(x + w * 0.02, deck - 9 * s - hh * 0.1), (x + w * 0.08, deck - 9 * s), (x + w * 0.80, deck - 9 * s), (x + w * 0.99, deck - hh * 0.36 - 9 * s)], (200, 196, 180), 0.8 * s)
    return deck


def jetty(sh, x0, x1, deck, wy, s, rng, mood, col=STEEL, span=130, lamps=True, pipe=True):
    """A long jetty of steel on its piles, over the water. / Une longue jetée d'acier sur ses pieux, au-dessus de l'eau."""
    sh.rect(x0, deck, x1, deck + 13 * s, col, "cast")
    sh.rect(x0, deck, x1, deck + 2.6 * s, shade(col, 1.36))
    sh.rect(x0, deck + 10.6 * s, x1, deck + 13 * s, shade(col, 0.6))
    px = x0 + 6 * s
    while px < x1:
        sh.rect(px, deck + 2.6 * s, px + 1.4 * s, deck + 10.6 * s, shade(col, 0.72))
        px += 22 * s
    rivets(sh, x0 + 3 * s, x1, deck + 6.6 * s, s, 11)
    if pipe:
        sh.rect(x0, deck + 16 * s, x1, deck + 22 * s, (132, 96, 66), "cast")
        sh.rect(x0, deck + 16 * s, x1, deck + 17.6 * s, (176, 136, 96))
    px = x0 + span * s * 0.3
    i = 0
    while px < x1 - 20 * s:
        for dx in (-13, 13):
            sh.line([(px + dx * s, deck + 13 * s), (px + dx * 1.5 * s, wy + 34 * s)], shade(col, 0.86), 5.4 * s, "cast")
            sh.line([(px + dx * s + 1.6 * s, deck + 13 * s), (px + dx * 1.5 * s + 1.6 * s, wy + 34 * s)], shade(col, 0.5), 1.6 * s)
        yy = deck + 30 * s
        while yy + 40 * s < wy:
            sh.line([(px - 14 * s, yy), (px + 15 * s, yy + 40 * s)], shade(col, 0.7), 1.6 * s)
            sh.line([(px + 14 * s, yy), (px - 15 * s, yy + 40 * s)], shade(col, 0.7), 1.6 * s)
            yy += 44 * s
        sh.rect(px - 24 * s, wy - 6 * s, px + 24 * s, wy + 12 * s, None, "Dark", 200)                # wet at the water line
        if lamps and i % 2 == 0:
            lamp_post(sh, px, deck, 56, s, arm=12, pool=80)
        px += span * s
        i += 1
    px = x0
    while px < x1:                                                                                   # the rail / le garde-corps
        sh.line([(px, deck), (px, deck - 20 * s)], shade(col, 0.7), 1.2 * s)
        px += 26 * s
    for dy in (20, 11):
        sh.line([(x0, deck - dy * s), (x1, deck - dy * s)], shade(col, 0.8), 1.2 * s)


def tank(sh, x, base, w, h, s, rng, col=(150, 150, 144), dome=True, bands=4, ladder=True, legs=0):
    """A tank of sheet iron, round: one side in the light, the other not. / Un réservoir de tôle, rond."""
    col = shade(col, rng.uniform(0.9, 1.06))
    if legs:
        for k in (0.1, 0.5, 0.9):
            sh.line([(x + w * k, base), (x + w * k, base - legs * s)], IRON, 3 * s, "cast")
        base -= legs * s
    sh.rect(x, base - h, x + w, base, col, "cast")
    sh.rect(x + w * 0.62, base - h, x + w, base, None, "dark", 150)
    sh.rect(x + w * 0.86, base - h, x + w, base, None, "dark", 110)
    sh.rect(x + w * 0.14, base - h, x + w * 0.30, base, None, "light", 90)
    if dome:
        hg = w * 0.16
        sh.d.chord([x * 2, (base - h - hg) * 2, (x + w) * 2, (base - h + hg) * 2], 180, 360, fill=shade(col, 1.06))
        sh.md["cast"].chord([x, base - h - hg, x + w, base - h + hg], 180, 360, fill=255)
        sh.md["dark"].chord([x + w * 0.5, base - h - hg, x + w, base - h + hg], 180, 360, fill=130)
    for i in range(1, bands + 1):
        yy = base - h * i / (bands + 1)
        sh.line([(x, yy), (x + w, yy)], shade(col, 0.66), 1.0 * s)
        if rng.random() < 0.6:
            px = x + rng.uniform(0.1, 0.8) * w
            sh.poly([(px, yy), (px + 8 * s, yy), (px + 3 * s, yy + rng.uniform(20, 50) * s)], None, "Dark", 120)
    if ladder:
        lx = x + w * 0.72
        for dx in (0, 7):
            sh.line([(lx + dx * s, base), (lx + dx * s, base - h - 6 * s)], IRON, 0.9 * s)
        yy = base - 6 * s
        while yy > base - h:
            sh.line([(lx, yy), (lx + 7 * s, yy)], IRON, 0.8 * s)
            yy -= 7 * s
    sh.rect(x, base - 10 * s, x + w, base, None, "Dark", 120)
    return base - h


def rocket(sh, x, base, h, s, rng, mood, blinks=None):
    """A rocket on its table and the tower that serves it. / Une fusée sur sa table et la tour qui la sert."""
    bw = h * 0.085
    tx0, tx1 = x - bw * 4.2, x - bw * 2.4                                                            # the tower / la tour
    th = h * 1.06
    for px in (tx0, tx1):
        sh.line([(px, base), (px, base - th)], (124, 60, 50), 3 * s, "cast")
    yy = base
    i = 0
    while yy > base - th + 20 * s:
        sh.line([(tx0, yy), (tx1, yy - 26 * s)] if i % 2 else [(tx1, yy), (tx0, yy - 26 * s)], (110, 54, 46), 1.4 * s)
        sh.line([(tx0, yy), (tx1, yy)], (110, 54, 46), 1.2 * s)
        yy -= 26 * s
        i += 1
    for k in (0.30, 0.56, 0.80):                                                                     # the arms / les bras
        sh.rect(tx1, base - h * k - 4 * s, x - bw * 0.9, base - h * k, (124, 60, 50), "cast")
        sh.line([(tx1, base - h * k + 16 * s), (x - bw * 1.4, base - h * k)], (110, 54, 46), 1.2 * s)
    sh.rect(x - bw * 2.6, base - 22 * s, x + bw * 2.6, base - 12 * s, (60, 60, 64), "cast")           # the table
    for dx in (-2.2, 2.2):
        sh.rect(x + bw * dx - 4 * s, base - 12 * s, x + bw * dx + 4 * s, base, (60, 60, 64), "cast")
    b0 = base - 22 * s
    white = (214, 212, 204)
    for sx in (-1, 1):                                                                               # two boosters
        bx = x + sx * bw * 1.5
        sh.rect(bx - bw * 0.5, b0 - h * 0.40, bx + bw * 0.5, b0, shade(white, 0.92), "cast")
        sh.poly([(bx - bw * 0.5, b0 - h * 0.40), (bx, b0 - h * 0.48), (bx + bw * 0.5, b0 - h * 0.40)], shade(white, 0.92), "cast")
        sh.rect(bx + bw * 0.12, b0 - h * 0.40, bx + bw * 0.5, b0, None, "dark", 140)
        sh.rect(bx - bw * 0.5, b0 - h * 0.10, bx + bw * 0.5, b0 - h * 0.08, (50, 50, 54))
    sh.rect(x - bw, b0 - h * 0.76, x + bw, b0, white, "cast")                                         # the body / le corps
    sh.poly([(x - bw, b0 - h * 0.76), (x - bw * 0.5, b0 - h * 0.88), (x, b0 - h * 0.94), (x + bw * 0.5, b0 - h * 0.88), (x + bw, b0 - h * 0.76)], white, "cast")
    sh.poly([(x + bw * 0.3, b0 - h * 0.90), (x + bw, b0 - h * 0.76), (x + bw, b0), (x + bw * 0.3, b0)], None, "dark", 150)
    sh.rect(x - bw * 0.7, b0 - h * 0.76, x - bw * 0.3, b0, None, "light", 80)
    for k in (0.30, 0.56):
        sh.rect(x - bw, b0 - h * k - 5 * s, x + bw, b0 - h * k, (46, 46, 50))
    sh.rect(x - bw, b0 - h * 0.74, x + bw, b0 - h * 0.70, (150, 60, 50))
    for sx in (-1, 1):
        sh.poly([(x + sx * bw, b0 - h * 0.12), (x + sx * bw * 2.4, b0), (x + sx * bw, b0)], (60, 60, 64), "cast")
    if blinks is not None:
        blinks.append((tx0, base - th))
    return (x, b0 - h * 0.94)


def control_tower(sh, x, base, h, s, rng, mood, col=None, blinks=None):
    """The tower of a base: a shaft of concrete, a room of glass on top. / La tour d'une base."""
    col = col or rng.choice(CONCRETE)
    sh.rect(x - 15 * s, base - h, x + 15 * s, base, col, "cast")
    sh.rect(x + 4 * s, base - h, x + 15 * s, base, None, "dark", 140)
    sh.rect(x - 11 * s, base - h, x - 5 * s, base, None, "light", 70)
    yy = base - h + 30 * s
    while yy < base - 30 * s:
        sh.rect(x - 4 * s, yy, x + 4 * s, yy + 12 * s, (28, 32, 36))
        yy += 44 * s
    y = base - h
    sh.poly([(x - 15 * s, y), (x - 40 * s, y - 16 * s), (x + 40 * s, y - 16 * s), (x + 15 * s, y)], shade(col, 0.9), "cast")
    sh.poly([(x - 40 * s, y - 16 * s), (x - 46 * s, y - 40 * s), (x + 46 * s, y - 40 * s), (x + 40 * s, y - 16 * s)], (190, 230, 210))
    sh.poly([(x - 40 * s, y - 16 * s), (x - 46 * s, y - 40 * s), (x + 46 * s, y - 40 * s), (x + 40 * s, y - 16 * s)], None, "lamp", 150)
    sh.ellipse(x - 90 * s, y - 80 * s, x + 90 * s, y + 30 * s, None, "pool", 200)
    for k in range(-3, 4):
        sh.line([(x + k * 13 * s, y - 16 * s), (x + k * 14.6 * s, y - 40 * s)], (40, 44, 48), 1.4 * s)
    sh.rect(x - 50 * s, y - 45 * s, x + 50 * s, y - 40 * s, shade(col, 1.06), "cast")
    sh.rect(x - 44 * s, y - 19 * s, x + 44 * s, y - 15 * s, shade(col, 1.1), "cast")
    sh.line([(x + 10 * s, y - 45 * s), (x + 10 * s, y - 86 * s)], IRON, 1.4 * s)
    sh.line([(x - 22 * s, y - 45 * s), (x - 22 * s, y - 58 * s)], IRON, 1.4 * s)
    sh.d.arc([(x - 34 * s) * 2, (y - 70 * s) * 2, (x - 10 * s) * 2, (y - 52 * s) * 2], 200, 340, fill=IRON, width=max(1, int(2.4 * s * 2)))
    sh.lamps.append((x, y - 28 * s))
    if blinks is not None:
        blinks.append((x + 10 * s, y - 86 * s))


def sheeting(sh, x0, y0, x1, y1, s, rng, cols=RUST, pw=28):
    """Sheets of corrugated iron, each of its own rust. / Des tôles ondulées, chacune de sa rouille."""
    x = x0
    while x < x1:
        xb = min(x1, x + pw * s * rng.uniform(0.8, 1.3))
        col = shade(rng.choice(cols), rng.uniform(0.86, 1.1))
        sh.rect(x, y0, xb, y1, col)
        px = x + 2 * s
        while px < xb:
            sh.rect(px, y0, px + 1 * s, y1, shade(col, 0.82))
            px += 4 * s
        if rng.random() < 0.4:
            sh.poly([(x, y0), (xb, y0), (x + rng.uniform(0, 1) * (xb - x), y0 + rng.uniform(0.2, 0.7) * (y1 - y0))], None, "Dark", 100)
        x = xb
    yy = y0 + 54 * s
    while yy < y1:
        sh.rect(x0, yy, x1, yy + 1.4 * s, (60, 44, 38))
        yy += 54 * s


def factory(sh, x, base, w, h, s, rng, mood, cols=RUST, stacks=None, fires=None, teeth=None):
    """A works of rusty iron: a roof in saw teeth, tall stacks, furnaces glowing inside. / Une usine de fer rouillé :
    un toit en dents de scie, de hautes cheminées, des fours qui rougeoient dedans."""
    top = base - h
    sheeting(sh, x, top, x + w, base + 1, s, rng, cols)
    sh.rect(x + w - 10 * s, top, x + w, base + 1, None, "dark", 150)
    n = teeth or max(2, int(w / (110 * s)))
    tw_ = w / n
    for i in range(n):                                                                               # the saw teeth / les sheds
        a = x + i * tw_
        lit = rng.random() < mood["lamps"]
        sh.poly([(a, top + 1), (a, top - 34 * s), (a + tw_, top + 1)], shade(cols[1], 0.8), "cast")
        sh.poly([(a + 2 * s, top - 2 * s), (a + 2 * s, top - 30 * s), (a + 10 * s, top - 24 * s), (a + 10 * s, top - 2 * s)], (255, 190, 110) if lit else (40, 46, 50))
        if lit:
            sh.poly([(a + 2 * s, top - 2 * s), (a + 2 * s, top - 30 * s), (a + 10 * s, top - 24 * s), (a + 10 * s, top - 2 * s)], None, "lamp", 190)
    sh.rect(x - 3 * s, top - 2 * s, x + w + 3 * s, top + 4 * s, (60, 44, 38), "cast")
    k = 0
    px = x + rng.uniform(30, 60) * s
    while px < x + w - 60 * s:                                                                       # the mouths of the furnaces
        if k % 2 == 0:
            mw, mh = rng.uniform(44, 70) * s, rng.uniform(60, 96) * s
            sh.rect(px - 4 * s, base - mh - 4 * s, px + mw + 4 * s, base, None, "hole")
            sh.rect(px - 5 * s, base - mh - 5 * s, px + mw + 5 * s, base + 1, (50, 40, 38))
            sh.rect(px, base - mh, px + mw, base + 1, (255, 150, 60))
            sh.rect(px + mw * 0.2, base - mh * 0.6, px + mw * 0.8, base + 1, (255, 214, 130))
            sh.rect(px, base - mh, px + mw, base + 1, None, "glowR", 160)
            sh.rect(px, base - mh, px + mw, base + 1, None, "lamp", 200)
            sh.ellipse(px - 70 * s, base - mh - 60 * s, px + mw + 70 * s, base + 60 * s, None, "pool", 240)
            sh.lamps.append((px + mw / 2, base - mh * 0.5))
            if fires is not None:
                fires.append((px + mw / 2, base - mh * 0.3))
            for bx in (px + mw * 0.33, px + mw * 0.66):
                sh.rect(bx - 1.5 * s, base - mh, bx + 1.5 * s, base, (40, 30, 30))
            px += mw
        else:
            opening_w = rng.uniform(26, 40) * s
            sh.rect(px, base - 150 * s, px + opening_w, base - 110 * s, (30, 34, 38))
            for j in range(1, 3):
                sh.rect(px + j * opening_w / 3 - 0.8 * s, base - 150 * s, px + j * opening_w / 3 + 0.8 * s, base - 110 * s, (60, 44, 38))
            px += opening_w
        px += rng.uniform(50, 110) * s
        k += 1
    for _ in range(max(1, int(w / (240 * s)))):                                                      # the stacks / les cheminées
        cx, ch = x + rng.uniform(0.1, 0.9) * w, h * rng.uniform(0.7, 1.1)
        cw = rng.uniform(16, 24) * s
        sh.poly([(cx - cw, top), (cx - cw * 0.7, top - ch), (cx + cw * 0.7, top - ch), (cx + cw, top)], shade(cols[3], 0.9), "cast")
        sh.poly([(cx + cw * 0.1, top - ch), (cx + cw * 0.7, top - ch), (cx + cw, top), (cx + cw * 0.2, top)], None, "dark", 150)
        for kk in (0.2, 0.5, 0.8):
            sh.line([(cx - cw * (1 - 0.3 * kk), top - ch * kk), (cx + cw * (1 - 0.3 * kk), top - ch * kk)], (50, 40, 38), 1.4 * s)
        sh.rect(cx - cw * 0.8, top - ch - 4 * s, cx + cw * 0.8, top - ch, (50, 40, 38), "cast")
        if stacks is not None:
            stacks.append((cx, top - ch - 6 * s))
    py = base - h * rng.uniform(0.4, 0.6)                                                            # a pipe along the wall
    sh.rect(x, py, x + w, py + 8 * s, (120, 96, 76), "cast")
    sh.rect(x, py, x + w, py + 2 * s, (166, 136, 104))
    sh.rect(x, base - 24 * s, x + w, base + 1, None, "Dark", 150)


def viaduct(sh, x0, x1, deck, base, s, rng, mood, cols=CONCRETE, span=240, lamps=True, gap=None, rail=None):
    """A road carried on piers of concrete. / Une route portée par des piles de béton."""
    col = cols[0]
    g0, g1 = gap if gap else (None, None)
    for a, b in (((x0, g0), (g1, x1)) if gap else ((x0, x1),)):
        sh.rect(a, deck, b, deck + 20 * s, col, "cast")
        sh.rect(a, deck, b, deck + 3 * s, shade(col, 1.2))
        sh.rect(a, deck + 20 * s, b, deck + 34 * s, shade(col, 0.74))
        sh.rect(a, deck - 12 * s, b, deck, shade(col, 1.06), "cast")                                  # the parapet
        sh.rect(a, deck + 20 * s, b, deck + 44 * s, None, "Dark", 110)
        px = a + rng.uniform(10, 40) * s
        while px < b:
            sh.poly([(px, deck + 3 * s), (px + 6 * s, deck + 3 * s), (px + 2 * s, deck + rng.uniform(12, 30) * s)], None, "Dark", 110)
            px += rng.uniform(40, 120) * s
    if gap:                                                                                          # where it fell / là où elle est tombée
        for gx, sx in ((g0, 1), (g1, -1)):
            for _ in range(5):
                yy = deck + rng.uniform(2, 30) * s
                sh.line([(gx, yy), (gx + sx * rng.uniform(10, 40) * s, yy + rng.uniform(4, 30) * s)], IRON, 1.2 * s)
            sh.poly([(gx, deck - 12 * s), (gx + sx * 14 * s, deck + 6 * s), (gx + sx * 4 * s, deck + 34 * s), (gx, deck + 34 * s)], shade(col, 0.6))
    px = x0 + span * s * 0.5
    i = 0
    while px < x1:
        if not gap or not (g0 - 30 * s < px < g1 + 30 * s):
            sh.poly([(px - 46 * s, deck + 34 * s), (px + 46 * s, deck + 34 * s), (px + 16 * s, deck + 60 * s), (px + 16 * s, base + 1), (px - 16 * s, base + 1), (px - 16 * s, deck + 60 * s)],
                    cols[1], "cast")
            sh.poly([(px + 4 * s, deck + 34 * s), (px + 46 * s, deck + 34 * s), (px + 16 * s, deck + 60 * s), (px + 16 * s, base + 1), (px + 4 * s, base + 1)], None, "dark", 130)
            sh.rect(px - 16 * s, base - 30 * s, px + 16 * s, base + 1, None, "Dark", 130)
            if lamps:
                lamp_post(sh, px, deck - 12 * s, 64, s, arm=16 * (1 if i % 2 else -1), pool=110, lit=rng.random() < 0.8)
        px += span * s
        i += 1


def quay(sh, x0, x1, top, base, s, rng, cols=None, rings=True):
    """The wall of a quay, wet at the foot. / Le mur d'un quai, mouillé au pied."""
    masonry(sh, x0, top, x1, base + 1, s, rng, cols or CONCRETE, bw=60, bh=20)
    sh.rect(x0, top, x1, top + 5 * s, shade((cols or CONCRETE)[2], 1.14), "cast")
    sh.rect(x0, top + 5 * s, x1, top + 18 * s, None, "Dark", 80)
    sh.rect(x0, base - 22 * s, x1, base + 1, None, "Dark", 200)
    px = x0 + rng.uniform(20, 60) * s
    while px < x1 - 20 * s:
        q = rng.random()
        if q < 0.4 and rings:                                                                        # a tyre for a fender
            sh.ellipse(px - 9 * s, top + 12 * s, px + 9 * s, top + 30 * s, (26, 26, 28), "cast")
            sh.ellipse(px - 4 * s, top + 17 * s, px + 4 * s, top + 25 * s, shade((cols or CONCRETE)[0], 0.5))
            sh.line([(px, top), (px, top + 12 * s)], (60, 56, 50), 1.0 * s)
        elif q < 0.6:                                                                                # a ladder
            for dx in (0, 9):
                sh.line([(px + dx * s, top), (px + dx * s, base)], IRON, 1.2 * s)
            yy = top + 6 * s
            while yy < base:
                sh.line([(px, yy), (px + 9 * s, yy)], IRON, 1.0 * s)
                yy += 8 * s
        elif q < 0.8:                                                                                # what ran out of a drain
            sh.ellipse(px - 6 * s, top + 16 * s, px + 6 * s, top + 28 * s, (18, 18, 20))
            sh.poly([(px - 5 * s, top + 26 * s), (px + 5 * s, top + 26 * s), (px + 3 * s, base), (px - 8 * s, base)], None, "Dark", 150)
        px += rng.uniform(60, 150) * s
    px = x0 + 30 * s
    while px < x1:                                                                                   # bollards / des bittes
        sh.rect(px - 5 * s, top - 12 * s, px + 5 * s, top, (40, 40, 44), "cast")
        sh.rect(px - 7 * s, top - 14 * s, px + 7 * s, top - 10 * s, (40, 40, 44))
        px += rng.uniform(120, 200) * s
