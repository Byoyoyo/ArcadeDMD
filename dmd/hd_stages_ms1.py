"""The places of the first Metal Slug, one per mission, in the real look of dmd/hd_real.py and the light of the
cinema. Our own drawings, nothing comes from a game."""
import math

from .hd_real import (crate, door, drum, FIRES, INSIDE, IRON, lantern, LIGHTS, lut, MOODS, mountains, PLASTER, sandbags,
                      shade, Sheet, some, wheel, WOOD)
from .hd_places import (bare, beams, begin, bush, cliff, close, crest, DEEP, DRY, falls, fern, forest, front, grading,
                        grass, haze_band, heaven, hills, leaves, light, OCHRE, pine, pines, puff, rock, sea, smoke,
                        SNOW, snowcap, t_bags, t_bush, t_crates, t_drums, t_logs, t_posts, t_rocks, t_rubble, tree,
                        water)
from .hd_places_b import (ASHLAR, euro_house, fort, gutted, lamp_post, masonry, ruin_wall, skyline, station_hall,
                          stone_bridge, STUCCO, TILE, WARM)
from .hd_places_c import camo_net, jetty, sheeting, tank, tent

from . import hd_bg
from . import hd_stages_ms2 as M2


# ---------------------------------------------------------------------------- mission 1, a jungle at dusk / une jungle au crépuscule
def grade_jungle(rgb):
    f = lambda v: max(0, min(255, int(112 + (v - 112) * 1.22)))
    return lut(rgb, lambda v: int(f(v) * 0.95), lambda v: min(255, int(f(v) * 1.02 + 3)), lambda v: int(f(v) * 0.92 + 6))


MOODS["jungle"] = dict(sky=[(0.0, (30, 52, 70)), (0.22, (64, 98, 104)), (0.42, (150, 170, 140)), (0.56, (236, 214, 150)), (0.68, (214, 186, 124)), (1.0, (60, 78, 62))],
                       sun=(0.56, 0.50), glare=(120, 110, 50), haze=(150, 172, 138), dust=(230, 240, 180), cast=(30, 12), soft=5.0,
                       shadow=(84, 104, 108), shadow_k=0.88, soot=(34, 44, 40), sunc=(250, 236, 170), rim=None, lamps=0.5,
                       wall=(0.46, 0.56, 0.48), lampc=(255, 222, 160), pool_r=36, pool_k=1.8,
                       clouds=((250, 236, 190), (110, 132, 126), 0.86), grade=grade_jungle, dim=1.0)
MOSS = ((66, 98, 54), (82, 112, 58), (54, 84, 50), (96, 122, 62))
STONE = ((126, 122, 104), (112, 110, 96), (138, 132, 110), (104, 104, 92))
BAMBOO = ((150, 128, 76), (134, 114, 68), (166, 142, 86), (120, 102, 62))


def blocks(sh, x0, y0, x1, y1, s, rng, bw=58, bh=30, moss=0.3, cols=None):
    """Courses of old stone, moss on some. / Des assises de vieille pierre, de la mousse sur certaines."""
    y, j = y0, 0
    while y < y1:
        yb = min(y1, y + bh * s)
        x = x0 - (j % 2) * bw * 0.5 * s
        while x < x1:
            w = bw * s * rng.uniform(0.8, 1.25)
            xa, xb = max(x0, x), min(x1, x + w)
            if xb > xa:
                col = shade(rng.choice(cols or STONE), rng.uniform(0.9, 1.08))
                if rng.random() < moss:
                    col = tuple(int(c * 0.6 + m * 0.4) for c, m in zip(col, rng.choice(MOSS)))
                sh.rect(xa, y, xb, yb, col)
                sh.rect(xa, y, xb, y + 1.3 * s, shade(col, 1.16))
                sh.rect(xb - 1.5 * s, y, xb, yb, shade(col, 0.58))
                sh.rect(xa, yb - 1.5 * s, xb, yb, shade(col, 0.52))
            x += w
        y, j = yb, j + 1


def ruin(sh, x, base, w, h, s, rng):
    """What is left of a temple: a stepped wall, a doorway, roots over it. / Les restes d'un temple."""
    steps = rng.randint(2, 4)
    for i in range(steps):
        k = i / steps
        x0, x1 = x + w * 0.5 * k * 0.8, x + w - w * 0.5 * k * 0.8
        y1, y0 = base - h * k, base - h * (i + 1) / steps
        blocks(sh, x0, y0, x1, y1, s, rng)
        sh.rect(x0, y0, x1, y1, None, "cast")
        sh.rect(x0 - 4 * s, y0 - 5 * s, x1 + 4 * s, y0, shade(STONE[2], 1.06), "cast")
        sh.rect(x0, y0, x1, y0 + 12 * s, None, "dark", 110)
        for _ in range(3):                                                                           # moss hangs from the ledge
            mx = rng.uniform(x0, x1 - 20 * s)
            sh.poly([(mx, y0 - 5 * s), (mx + rng.uniform(16, 40) * s, y0 - 5 * s), (mx + rng.uniform(4, 18) * s, y0 + rng.uniform(8, 24) * s)], rng.choice(MOSS))
    dw, dh = min(w * 0.22, 60 * s), min(h * 0.4, 84 * s)
    cx = x + w * 0.5
    sh.rect(cx - dw / 2 - 3 * s, base - dh - 3 * s, cx + dw / 2 + 3 * s, base, None, "hole")
    sh.rect(cx - dw / 2 - 8 * s, base - dh - 10 * s, cx + dw / 2 + 8 * s, base, shade(STONE[2], 1.04), "cast")
    sh.rect(cx - dw / 2, base - dh, cx + dw / 2, base, (10, 14, 12))
    for sx in (-1, 1):                                                                               # roots run down the stone
        rx = cx + sx * w * rng.uniform(0.2, 0.42)
        pts = [(rx + math.sin(i * 0.8 + sx) * 6 * s, base - h * 0.9 + i * h * 0.1) for i in range(10)]
        sh.line(pts, (84, 70, 52), 4 * s, "cast")
        sh.line(pts[2:], (96, 80, 60), 2 * s)
    sh.rect(x, base - 16 * s, x + w, base + 1, None, "Dark", 130)


def wreck(sh, x, base, w, s, rng):
    """The hull of something big, long fallen, the forest over it. / La coque d'un grand engin tombé, la forêt dessus."""
    col = (82, 96, 98)
    h = w * 0.17
    top = [(x + w * k, base - h * (0.30 + 0.70 * math.sin(math.pi * k) ** 0.6) + rng.uniform(-6, 6) * s) for k in [i / 14 for i in range(15)]]
    sh.poly([(x, base)] + top + [(x + w, base)], col, "cast")
    sh.poly([(x, base)] + [(px, py + h * 0.44) for px, py in top] + [(x + w, base)], None, "dark", 150)
    for k in (0.16, 0.34, 0.52, 0.70, 0.86):                                                         # the ribs of the hull / les membrures
        rx = x + w * k
        ty = base - h * (0.30 + 0.70 * math.sin(math.pi * k) ** 0.6)
        sh.line([(rx, ty + 4 * s), (rx - 8 * s, base)], shade(col, 0.6), 2.2 * s)
        for yy in range(3):
            sh.ellipse(rx + 6 * s, ty + (14 + yy * 16) * s, rx + 9 * s, ty + (17 + yy * 16) * s, shade(col, 0.5))
    for k0, k1 in ((0.22, 0.30), (0.58, 0.68)):                                                      # where it broke / là où elle s'est ouverte
        x0, x1 = x + w * k0, x + w * k1
        sh.poly([(x0, base - h * 0.2), (x0 + (x1 - x0) * 0.3, base - h * 0.8), (x1 - (x1 - x0) * 0.2, base - h * 0.7), (x1, base - h * 0.1), (x1 - 6 * s, base),
                 (x0 + 6 * s, base)], (14, 18, 18))
        sh.poly([(x0 - 4 * s, base - h * 0.24), (x0 + (x1 - x0) * 0.3, base - h * 0.86), (x0 + (x1 - x0) * 0.3, base - h * 0.8), (x0, base - h * 0.2)], shade(col, 1.2))
    tx = x + w * 0.44                                                                               # a tower on its back / une tourelle
    sh.poly([(tx, base - h * 0.96), (tx + 14 * s, base - h * 1.5), (tx + 84 * s, base - h * 1.42), (tx + 104 * s, base - h * 0.92)], shade(col, 0.94), "cast")
    sh.poly([(tx + 60 * s, base - h * 1.44), (tx + 84 * s, base - h * 1.42), (tx + 104 * s, base - h * 0.92), (tx + 76 * s, base - h * 0.94)], None, "dark", 140)
    for i in range(len(top) - 1):                                                                    # moss and grass over it
        (ax, ay), (bx, by) = top[i], top[i + 1]
        if rng.random() < 0.75:
            m = rng.choice(MOSS)
            sh.poly([(ax, ay - 2 * s), (bx, by - 2 * s), (bx, by + rng.uniform(8, 22) * s), ((ax + bx) / 2, (ay + by) / 2 + rng.uniform(14, 34) * s),
                     (ax, ay + rng.uniform(8, 22) * s)], m)
            if rng.random() < 0.5:
                fern(sh, (ax + bx) / 2, min(ay, by), s, rng, 0.7)
    for _ in range(9):                                                                               # rust has run / la rouille a coulé
        cx = x + rng.uniform(0.05, 0.95) * w
        sh.poly([(cx, base - h * 0.7), (cx + 7 * s, base - h * 0.7), (cx + 3 * s, base - h * rng.uniform(0.1, 0.4))], None, "Dark", 120)
    sh.rect(x, base - 14 * s, x + w, base + 1, None, "Dark", 140)


def stilt_hut(sh, x, wy, s, rng, mood, tall=1.0):
    """A hut of bamboo on stilts over the water, a lamp inside. / Une hutte de bambou sur pilotis, une lampe dedans."""
    w, h = rng.uniform(86, 120) * s, rng.uniform(64, 84) * s
    floor = wy - rng.uniform(70, 110) * s * tall
    for px in (x + 8 * s, x + w * 0.5, x + w - 8 * s):                                               # the stilts / les pilotis
        sh.line([(px, wy + 30 * s), (px + rng.uniform(-4, 4) * s, floor)], rng.choice(BAMBOO), 4.4 * s, "cast")
    sh.line([(x + 8 * s, floor + 30 * s), (x + w - 8 * s, wy - 6 * s)], shade(BAMBOO[1], 0.8), 2.4 * s)
    sh.line([(x + w - 8 * s, floor + 30 * s), (x + 8 * s, wy - 6 * s)], shade(BAMBOO[1], 0.8), 2.4 * s)
    sh.rect(x - 12 * s, floor - 5 * s, x + w + 12 * s, floor, BAMBOO[0], "cast")                      # the floor / le plancher
    sh.rect(x - 12 * s, floor - 5 * s, x + w + 12 * s, floor - 3.6 * s, shade(BAMBOO[0], 1.3))
    px = x
    while px < x + w:                                                                                # the wall of canes / le mur de cannes
        sh.rect(px, floor - 5 * s - h, min(x + w, px + 6 * s), floor - 5 * s, shade(rng.choice(BAMBOO), rng.uniform(0.86, 1.1)))
        px += 6 * s
    sh.rect(x, floor - 5 * s - h, x + w, floor - 5 * s, None, "cast")
    sh.rect(x + w * 0.86, floor - 5 * s - h, x + w, floor - 5 * s, None, "dark", 140)
    ox, oy = x + w * rng.uniform(0.22, 0.5), floor - 5 * s - h * 0.3                                  # the window, lit
    lit = rng.random() < mood["lamps"] + 0.3
    sh.rect(ox - 3 * s, oy - 30 * s, ox + 31 * s, oy + 3 * s, None, "hole")
    sh.rect(ox, oy - 27 * s, ox + 28 * s, oy, (255, 206, 130) if lit else (14, 18, 16))
    if lit:
        sh.rect(ox, oy - 27 * s, ox + 28 * s, oy, None, "lamp")
        sh.ellipse(ox - 44 * s, oy - 70 * s, ox + 72 * s, oy + 50 * s, None, "pool", 220)
        sh.lamps.append((ox + 14 * s, oy - 13 * s))
    rh = h * 0.78                                                                                    # the roof of thatch / le toit de chaume
    sh.poly([(x - 20 * s, floor - 5 * s - h + 4 * s), (x + w * 0.5, floor - 5 * s - h - rh), (x + w + 20 * s, floor - 5 * s - h + 4 * s)], (118, 100, 62), "cast")
    sh.poly([(x + w * 0.5, floor - 5 * s - h - rh), (x + w + 20 * s, floor - 5 * s - h + 4 * s), (x + w * 0.62, floor - 5 * s - h + 4 * s)], None, "dark", 130)
    for i in range(1, 9):
        k = i / 9
        sh.line([(x + w * 0.5, floor - 5 * s - h - rh), (x - 20 * s + (w + 40 * s) * k, floor - 5 * s - h + 4 * s)], (92, 78, 48), 0.9 * s)
    lx = x + w + 4 * s                                                                               # a ladder down to the water
    for dx in (0, 10):
        sh.line([(lx + dx * s, floor), (lx + dx * s + 8 * s, wy + 6 * s)], BAMBOO[3], 1.8 * s)
    n = int((wy - floor) / (13 * s))
    for i in range(1, n):
        k = i / n
        sh.line([(lx + 8 * s * k, floor + (wy + 6 * s - floor) * k), (lx + 10 * s + 8 * s * k, floor + (wy + 6 * s - floor) * k)], BAMBOO[3], 1.4 * s)
    return w


def walkway(sh, x0, x1, y, wy, s, rng):
    """Planks on stilts from one hut to the next. / Des planches sur pilotis d'une hutte à l'autre."""
    sh.rect(x0, y - 4 * s, x1, y, BAMBOO[1], "cast")
    sh.rect(x0, y - 4 * s, x1, y - 2.8 * s, shade(BAMBOO[1], 1.3))
    px = x0 + 10 * s
    while px < x1:
        sh.line([(px, y), (px + rng.uniform(-3, 3) * s, wy + 24 * s)], rng.choice(BAMBOO), 2.6 * s, "cast")
        sh.line([(px, y - 4 * s), (px, y - 26 * s)], BAMBOO[3], 1.6 * s)
        px += rng.uniform(34, 52) * s
    sh.line([(x0, y - 24 * s), (x1, y - 24 * s)], BAMBOO[3], 1.4 * s)




def jungle(W, H, s, seed=211):
    """Mission 1. A jungle at dusk: the stones of a temple, a hull long fallen with the forest over it, huts on stilts
    over a swamp, a waterfall. / Une jungle au crépuscule : les pierres d'un temple, une coque tombée depuis longtemps,
    des huttes sur pilotis au-dessus d'un marais, une cascade."""
    mood = MOODS["jungle"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.70)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=134, stretch=2.8, disc=(255, 244, 196))
    layers.append(mountains(tw, int(240 * s), rng, s, mood, (96, 128, 100), 0.52, int(96 * s), 0.05, rough=0.9))

    h = int(400 * s)                                                 # the forest behind, in the mist / la forêt derrière
    sh = Sheet(tw, h, s)
    base = h - 1
    forest(sh, tw, base - 20 * s, 330 * s, s, rng, MOSS)
    tx = tw * 0.16                                                   # a temple far away / un temple au loin
    for i in range(4):
        ww, hh = (190 - i * 44) * s, 34 * s
        blocks(sh, tx - ww / 2, base - 26 * s - (i + 1) * hh, tx + ww / 2, base - 26 * s - i * hh, s * 0.8, rng, moss=0.5)
        sh.rect(tx - ww / 2, base - 26 * s - (i + 1) * hh, tx + ww / 2, base - 26 * s - i * hh, None, "cast")
    img = sh.finish(rng, mood, depth=0.46, blur=1.0, tex=0.6)
    for _ in range(7):                                               # mist among the trunks / de la brume entre les troncs
        mx = rng.uniform(0, tw)
        puff(img, [(mx + i * 70 * s, base - rng.uniform(30, 110) * s, rng.uniform(40, 70) * s) for i in range(5)], (206, 222, 190), 16 * s, 0.30)
    layers.append({"img": img, "y": H - int(44 * s) - h, "f": 0.16, "stage": "far"})

    h = int(430 * s)                                                 # the place itself / le lieu lui-même
    sh = Sheet(tw, h, s)
    base = h - 1
    wy = base - 56 * s                                               # where the water lies / le niveau de l'eau
    gy = base - 44 * s
    r0, r1 = 20 * s, tw * 0.20                                       # the ruins / les ruines
    k0, k1 = tw * 0.24, tw * 0.50                                    # the wreck / l'épave
    v0, v1 = tw * 0.55, tw * 0.84                                    # the village on the water / le village sur l'eau
    f0, f1 = tw * 0.87, tw - 10 * s                                  # the falls / la cascade
    sh.poly([(0, h), (0, gy), (v0 - 30 * s, gy), (v0 + 10 * s, wy + 8 * s), (v1 - 10 * s, wy + 8 * s), (v1 + 30 * s, gy), (tw, gy), (tw, h)], (86, 96, 62))
    water(sh, v0, v1, wy, h, s, rng, (62, 88, 84), ((236, 220, 160), (150, 176, 150), (44, 66, 60), (44, 66, 60)), dense=1.6)
    for tx_, hh in ((r0 + 40 * s, 400), (r1 + 30 * s, 330), (k1 + 30 * s, 380), (v1 + 44 * s, 300)):
        tree(sh, tx_, gy + 4 * s, hh * s, s, rng, MOSS, spread=rng.uniform(0.9, 1.3), low=rng.uniform(0.36, 0.5), lianas=rng.randint(3, 6), roots=True)
    ruin(sh, r0 + 70 * s, gy + 4 * s, r1 - r0 - 90 * s, rng.uniform(200, 240) * s, s, rng)
    hx = r0 + 40 * s                                                 # a head of stone, fallen / une tête de pierre tombée
    sh.ellipse(hx, gy - 96 * s, hx + 86 * s, gy + 10 * s, STONE[0], "cast")
    sh.ellipse(hx + 46 * s, gy - 90 * s, hx + 86 * s, gy + 6 * s, None, "dark", 150)
    sh.rect(hx + 16 * s, gy - 66 * s, hx + 66 * s, gy - 60 * s, shade(STONE[0], 0.6))
    sh.rect(hx + 22 * s, gy - 34 * s, hx + 60 * s, gy - 29 * s, shade(STONE[0], 0.6))
    sh.poly([(hx + 4 * s, gy - 70 * s), (hx + 40 * s, gy - 98 * s), (hx + 70 * s, gy - 80 * s), (hx + 44 * s, gy - 76 * s)], rng.choice(MOSS))
    wreck(sh, k0, gy + 6 * s, k1 - k0, s, rng)
    x = v0 + 30 * s
    prev = None
    while x < v1 - 130 * s:
        w = stilt_hut(sh, x, wy, s, rng, mood, rng.uniform(0.8, 1.3))
        if prev is not None and rng.random() < 0.8:
            walkway(sh, prev, x - 12 * s, wy - rng.uniform(40, 60) * s, wy, s, rng)
        prev = x + w + 12 * s
        x += w + rng.uniform(60, 130) * s
    for _ in range(3):                                               # a boat / une barque
        bx = rng.uniform(v0 + 40 * s, v1 - 120 * s)
        sh.poly([(bx, wy + 14 * s), (bx + 14 * s, wy + 26 * s), (bx + 72 * s, wy + 26 * s), (bx + 90 * s, wy + 12 * s)], (96, 76, 52), "cast")
    fn = hd_bg.periodic(tw, rng, 5, 14 * s)                          # the cliff and its falls / la falaise et sa cascade
    top = crest(f0 - 20 * s, f1, 320 * s, base, fn, 80 * s, 80 * s, 0.4, rng=rng, step=38 * s)
    cliff(sh, f0 - 20 * s, f1, top, base, s, rng, (98, 102, 90), cap=MOSS, capk=2.4)
    fall = []
    for k in (0.36, 0.64):
        fx, fw = f0 + (f1 - f0) * k, rng.uniform(34, 50) * s
        fy = max(top(fx), top(fx + fw)) + 8 * s
        sh.rect(fx - 5 * s, fy, fx + fw + 5 * s, base, (52, 60, 56))                                 # the wet rock behind
        sh.rect(fx - 5 * s, fy, fx + fw + 5 * s, base, None, "hole")
        fall.append((fx, fw, fy + 2 * s, wy + 30 * s))
    bush(sh, f0 - 40 * s, gy + 10 * s, 120 * s, 90 * s, s, rng, MOSS)
    for _ in range(int(tw / (30 * s))):                              # ferns at the foot of everything / des fougères partout
        fx = rng.uniform(0, tw)
        if not (v0 < fx < v1):
            fern(sh, fx, gy + 6 * s, s, rng, rng.uniform(0.8, 1.4), MOSS)
    img = sh.finish(rng, mood, depth=0.02, tex=0.8)
    for fx, fw, fy0, fy1 in fall:
        falls(img, fx, fw, fy0, fy1, s, rng)
    for _ in range(5):                                               # mist on the swamp / la brume sur le marais
        mx = rng.uniform(v0, v1)
        puff(img, [(mx + i * 60 * s, wy - rng.uniform(0, 26) * s, rng.uniform(30, 50) * s) for i in range(4)], (210, 226, 196), 14 * s, 0.26)
    beams(img, s, rng, 4)
    layers.append({"img": img, "y": H - h - int(30 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS)})
    layers.append(front(tw, H, s, rng, mood, (52, 70, 46), (t_bush(MOSS), t_rocks(STONE, MOSS[0]), t_logs()), h=92, top=0.5, bands=(), gap=(200, 480), tex=0.6, bump=0.2,
                        grassy=MOSS, stones=False))
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "heli", "plane_color": (46, 58, 54), "fireflies": True,
           "mist": (150, 190, 160), "dust": mood["dust"], "window": (255, 170, 80), "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 2, a town at dusk / une ville au crépuscule
light("ms1_dusk", "rue", sky=[(0.0, (10, 18, 44)), (0.2, (24, 44, 88)), (0.42, (58, 84, 126)), (0.56, (136, 126, 138)), (0.66, (226, 158, 118)), (0.76, (150, 104, 104)), (1.0, (60, 54, 72))],
      sun=(0.30, 0.66), glare=(96, 56, 44), haze=(84, 96, 130), wall=(0.42, 0.46, 0.62), shadow=(84, 92, 140), rim=(150, 170, 220), lamps=0.62, sunc=(200, 210, 240),
      clouds=((226, 168, 150), (58, 68, 110), 0.9), grade=grading(112, 1.22, (0.98, 0), (0.98, 1), (1.06, 6)))


def belfry(sh, x, base, w, h, s, rng, wall, roof):
    """A tower with a pointed roof over the houses. / Une tour à toit pointu au-dessus des maisons."""
    sh.rect(x, base - h, x + w, base, wall)
    sh.rect(x + w * 0.66, base - h, x + w, base, None, "dark", 150)
    sh.rect(x - 3 * s, base - h - 4 * s, x + w + 3 * s, base - h, shade(wall, 1.1), "cast")
    sh.poly([(x - 4 * s, base - h - 4 * s), (x + w / 2, base - h - w * 1.5), (x + w + 4 * s, base - h - 4 * s)], roof, "cast")
    sh.poly([(x + w / 2, base - h - w * 1.5), (x + w + 4 * s, base - h - 4 * s), (x + w * 0.6, base - h - 4 * s)], None, "dark", 130)
    for k in (0.16, 0.5):
        sh.rect(x + w * 0.36, base - h * (1 - k) - 14 * s, x + w * 0.64, base - h * (1 - k), INSIDE)
    sh.line([(x + w / 2, base - h - w * 1.5), (x + w / 2, base - h - w * 1.5 - 14 * s)], IRON, 1.2 * s)


def roofs_far(tw, h, s, rng, mood, y, depth=0.42, rows=((90, 0.5), (40, 0.56), (0, 0.62)), lit=8, towers=2, walls=STUCCO, roofs=TILE):
    """A town behind, its roofs one above the other. / Une ville derrière, ses toits les uns au-dessus des autres."""
    sh = Sheet(tw, h, s)
    base = h - 1
    stacks = []
    spots = sorted(rng.uniform(0.05, 0.9) * tw for _ in range(towers))
    for up, k in rows:
        x = rng.uniform(-40, 0) * s
        while x < tw - 30 * s:
            w = rng.uniform(110, 190) * s * k / 0.6
            top, st = euro_house(sh, x, base - up * s, w, rng.randint(1, 3), s * k, rng, mood, shop=0.0, walls=walls, roofs=roofs)
            stacks += st
            x += w + rng.choice((0, 0, rng.uniform(6, 30))) * s
        if up == rows[0][0]:
            for tx in spots:
                belfry(sh, tx, base - up * s, 34 * s, rng.uniform(150, 200) * s, s, rng, rng.choice(walls), rng.choice(roofs))
    return {"img": sh.finish(rng, mood, depth=depth, blur=0.9, tex=0.6), "y": y, "f": 0.16, "stage": "far", "stacks": some(rng, stacks, 3), "lights": some(rng, sh.lamps, lit)}


def bridge_town(W, H, s, seed=212):
    """Mission 2. A town at dusk: the hall of a station with its lit glass, a bridge of stone and its lamps over a
    river, houses climbing the far bank. / Une ville au crépuscule : le hall d'une gare aux vitres éclairées, un pont de
    pierre et ses lampes sur une rivière, des maisons qui montent sur l'autre rive."""
    mood = MOODS["ms1_dusk"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.72)
    sky, sun, layers, twinkle = heaven(W, H, s, tw, rng, mood, cover=128, stretch=3.0, stars=70, disc=None, glare=1100)
    layers.append(mountains(tw, int(200 * s), rng, s, mood, (110, 112, 130), 0.5, int(120 * s), 0.05, rough=0.6))
    layers.append(roofs_far(tw, int(300 * s), s, rng, mood, H - int(70 * s) - int(300 * s)))

    h = int(440 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    wy = base - 86 * s
    b0, b1 = tw * 0.40, tw * 0.76
    x = 14 * s
    station_hall(sh, x, base, 600 * s, 330 * s, s, rng, mood)
    x += 612 * s
    while x < b0 - 130 * s:
        w = min(b0 - x - 10 * s, rng.uniform(150, 210) * s)
        euro_house(sh, x, base, w, rng.randint(2, 3), s, rng, mood, shop=0.7)
        x += w
    for row, up in ((0, 96), (1, 0)):                                # the far bank, two rows of houses / l'autre rive
        x = b1 + (30 if row else 4) * s
        while x < tw - 60 * s:
            w = min(tw - x - 4 * s, rng.uniform(140, 230) * s)
            euro_house(sh, x, base - up * s, w, rng.randint(2, 4) if row else 3, s * (1.0 if row else 0.9), rng, mood, shop=0.5 if row else 0.0)
            x += w
    stone_bridge(sh, b0 - 20 * s, b1 + 20 * s, base - 196 * s, base, s, rng, mood, span=190)
    water(sh, b0 - 20 * s, b1 + 20 * s, wy, h, s, rng, (34, 48, 80), ((255, 196, 130), (120, 140, 186), (20, 28, 50), (70, 90, 140)), dense=1.5)
    n = int(round((b1 - b0 + 40 * s) / (190 * s)))
    for i in range(n + 1):                                           # the piers and their lamps in the water
        px = b0 - 20 * s + i * (b1 - b0 + 40 * s) / n
        sh.rect(px - 18 * s, wy, px + 18 * s, h, None, "Dark", 150)
        for k in range(5):
            sh.rect(px - rng.uniform(3, 10) * s, wy + (4 + k * 8) * s, px + rng.uniform(3, 10) * s, wy + (5.6 + k * 8) * s, (255, 206, 140))
    for px in (b0 - 60 * s, b1 + 70 * s, 640 * s, tw - 80 * s):
        lamp_post(sh, px, base, 110, s, arm=14, pool=100)
    img = sh.finish(rng, mood, depth=0.03, tex=0.8)
    haze_band(img, int(wy - 40 * s), int(wy + 30 * s), (120, 136, 170), 0.3)
    layers.append({"img": img, "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS)})

    def bollard(sh, x, gy, s, rng):
        sh.rect(x, gy - 22 * s, x + 9 * s, gy + 6 * s, (60, 58, 62), "cast")
        sh.ellipse(x - 1 * s, gy - 27 * s, x + 10 * s, gy - 17 * s, (60, 58, 62))
        return 9 * s
    layers.append(front(tw, H, s, rng, mood, (108, 104, 110), (t_crates, t_drums, bollard, bollard), lip=(150, 146, 144), pools=7, gap=(140, 320), tex=0.9, bump=0.5))
    from . import hd_stages
    amb = {"stars": twinkle, "horizon": hz, "sun": sun, "explosions": True, "plane": "bomber", "plane_color": (40, 46, 64), "mist": (110, 130, 170),
           "window": (255, 180, 96), "hooks": {"far": [hd_stages.hook_stacks]}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 3, a fort under the snow / un fort sous la neige
light("ms1_fog", "neige", sky=[(0.0, (74, 84, 102)), (0.35, (120, 130, 146)), (0.62, (176, 182, 190)), (0.78, (200, 200, 200)), (1.0, (140, 150, 166))], sun=(0.6, 0.5),
      glare=(40, 40, 44), haze=(168, 176, 188), wall=(0.62, 0.68, 0.80), rim=None, lamps=0.5, shadow=(104, 116, 150),
      clouds=((214, 218, 226), (110, 120, 140), 0.9), grade=grading(118, 1.16, (0.96, 0), (0.99, 1), (1.05, 6), grey=0.12))
GREY = ((122, 124, 128), (110, 112, 118), (134, 134, 136), (100, 104, 110))


def snow_fort(W, H, s, seed=213):
    """Mission 3. A mountain in the cold fog: walls of rock, an old fort of stone breached, nets and tents of a camp
    under the snow. / Une montagne dans le brouillard froid : des parois, un vieux fort de pierre ouvert, les filets et
    les tentes d'un camp sous la neige."""
    mood = MOODS["ms1_fog"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.72)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=120, stretch=3.2, disc=None)
    layers.append(snowcap(mountains(tw, int(280 * s), rng, s, mood, (150, 158, 172), 0.56, int(20 * s), 0.05, rough=1.1), s, drop=70))
    layers.append(snowcap(mountains(tw, int(230 * s), rng, s, mood, (128, 136, 152), 0.36, int(110 * s), 0.10, rough=0.8), s))

    h = int(280 * s)                                                 # firs on a slope / des sapins sur une pente
    sh = Sheet(tw, h, s)
    base = h - 1
    fn = hd_bg.periodic(tw, rng, 3, 20 * s)
    sh.poly([(0, h)] + [(x, base - 44 * s + fn(x)) for x in range(0, tw + 1, 12)] + [(tw, h)], SNOW)
    pines(sh, 10 * s, tw - 20 * s, lambda x: base - 40 * s + fn(x), s, rng, 110, 220, (30, 80), (40, 66, 60), SNOW)
    img = sh.finish(rng, mood, depth=0.40, blur=0.9, tex=0.5)
    for _ in range(6):
        mx = rng.uniform(0, tw)
        puff(img, [(mx + i * 90 * s, base - rng.uniform(40, 150) * s, rng.uniform(50, 90) * s) for i in range(5)], (206, 212, 222), 20 * s, 0.34)
    layers.append({"img": img, "y": H - int(62 * s) - h, "f": 0.16, "stage": "far"})

    h = int(430 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    fn = hd_bg.periodic(tw, rng, 4, 9 * s)
    gy = lambda x: base - 40 * s + fn(x)
    sh.poly([(0, h)] + [(x, gy(x)) for x in range(0, tw + 1, 8)] + [(tw, h)], SNOW)
    c1 = tw * 0.22                                                   # the wall of rock / la paroi
    cf = hd_bg.periodic(tw, rng, 5, 16 * s)
    cf = hd_bg.periodic(tw, rng, 7, 30 * s)
    ctop = crest(16 * s, c1, 320 * s, base, cf, 150 * s, 190 * s, rng=rng, step=38 * s)
    cliff(sh, 16 * s, c1, ctop, base, s, rng, (112, 116, 124), cap=SNOW, capk=1.6)
    for px in (150 * s, 250 * s, 340 * s):
        pine(sh, px, ctop(px) + 6 * s, rng.uniform(70, 110) * s, s, rng, (40, 66, 60), SNOW)
    f0, f1 = tw * 0.27, tw * 0.70                                    # the fort / le fort
    fort(sh, f0, f1, gy(f0) + 8 * s, 200 * s, s, rng, GREY, breach=2, towers=2)
    x = f0
    while x < f1 - 40 * s:
        w = rng.uniform(40, 120) * s
        if rng.random() < 0.7:
            M2.snow_on(sh, x, x + w, gy(f0) + 8 * s - 200 * s - (16 * s if rng.random() < 0.3 else 0), s, rng, 5)
        x += w + rng.uniform(10, 60) * s
    camo_net(sh, f0 + 60 * s, f0 + 400 * s, gy(f0) - 150 * s, gy(f0) + 4 * s, s, rng, cap=SNOW)
    fires = []
    for tx, lit in ((f0 + 120 * s, True), (f0 + 290 * s, False), (f1 - 330 * s, True), (f1 - 150 * s, False)):
        tent(sh, tx, gy(tx) + 6 * s, rng.uniform(150, 190) * s, rng.uniform(78, 96) * s, s, rng, cap=SNOW, lit=lit)
    dx = f0 + 450 * s
    drum(sh, dx, gy(dx) + 2 * s, s, (70, 60, 56))
    sh.ellipse(dx - 80 * s, gy(dx) - 120 * s, dx + 100 * s, gy(dx) + 40 * s, None, "pool", 230)
    fires.append((dx + 10 * s, gy(dx) - 34 * s))
    x = f1 + 30 * s                                                  # past the fort: rocks, bare trees, a lookout
    for kind in ("rock", "bare", "tower", "rock", "tent", "bare", "rock", "bare"):
        if x > tw - 150 * s:
            break
        if kind == "rock":
            w = rng.uniform(130, 220) * s
            rock(sh, x, gy(x) + 10 * s, w, rng.uniform(70, 130) * s, s, rng, rng.choice(GREY), SNOW)
        elif kind == "bare":
            w = 50 * s
            bare(sh, x + 20 * s, gy(x) + 4 * s, rng.uniform(170, 240) * s, s, rng, snow=SNOW)
        elif kind == "tower":
            w = 110 * s
            M2.tower(sh, x + 50 * s, gy(x) + 6 * s, rng.uniform(170, 210) * s, s, rng, mood)
        else:
            w = 180 * s
            tent(sh, x, gy(x) + 6 * s, w, 90 * s, s, rng, cap=SNOW, lit=True)
        x += w + rng.uniform(20, 70) * s
    for _ in range(int(tw / (60 * s))):                              # drifts / des congères
        px = rng.uniform(0, tw)
        sh.ellipse(px - rng.uniform(30, 90) * s, gy(px) - 4 * s, px + rng.uniform(30, 90) * s, gy(px) + 16 * s, None, "light", 90)
    img = sh.finish(rng, mood, depth=0.03, tex=0.6, bump_k=0.16)
    haze_band(img, int(base - 150 * s), int(base - 20 * s), (200, 206, 216), 0.34)
    layers.append({"img": img, "y": H - h - int(30 * s), "f": 0.38, "stage": "mid", "fires": some(rng, fires, FIRES), "lights": some(rng, sh.lamps, LIGHTS)})
    layers.append(front(tw, H, s, rng, mood, SNOW, (t_bags(((140, 140, 130), (126, 126, 118), (152, 152, 142)), SNOW), t_logs(SNOW), t_posts(), t_rocks(GREY, SNOW)),
                        h=96, bands=(0.62, 0.82), gap=(160, 380), pools=4, tex=0.4, bump=0.2, stones=False))
    from . import hd_stages
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "snow": True, "mist": (190, 200, 214), "plane": "heli", "plane_color": (60, 66, 78),
           "window": (255, 170, 80), "hooks": {"mid": [hd_stages.hook_fires]}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 4, a town in ruins / une ville en ruine
light("ms1_smoke", "dore", sky=[(0.0, (64, 78, 104)), (0.25, (120, 124, 130)), (0.45, (206, 170, 124)), (0.58, (246, 204, 132)), (0.70, (226, 170, 110)), (1.0, (110, 88, 72))],
      sun=(0.36, 0.54), haze=(180, 152, 120), wall=(0.66, 0.58, 0.52), lamps=0.12, grade=grading(114, 1.2, (1.04, 2), (0.98, 0), (0.88, 8), grey=0.14))


def ruined_town(W, H, s, seed=214):
    """Mission 4. The edge of a town in ruins late in the day, in the smoke: broken walls, a house cut open, a bluff
    of ochre rock, then green hills with their pines and a trench. / Le bord d'une ville en ruine en fin de journée, dans
    la fumée : des murs cassés, une maison éventrée, un ressaut de roche ocre, puis des collines vertes, leurs pins et
    une tranchée."""
    mood = MOODS["ms1_smoke"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.70)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=126, stretch=2.6, glare=1400)
    layers.append(mountains(tw, int(250 * s), rng, s, mood, (176, 140, 104), 0.5, int(60 * s), 0.05, rough=0.9))
    layers.append(hills(tw, int(200 * s), s, rng, mood, (104, 120, 70), 0.42, H - int(120 * s) - int(200 * s), 0.10, stage="sky",
                        trees=lambda sh, top: pines(sh, 0, tw, lambda x: top(x) + 8 * s, s, rng, 40, 80, (20, 70), (50, 76, 52))))
    far = skyline(tw, int(230 * s), s, rng, mood, 0.44, H - int(70 * s) - int(230 * s), 0.16, lit=0.0, ruined=0.75, col=(150, 128, 106), wmin=60, wmax=150, hmin=0.3, hmax=0.9)
    for _ in range(3):
        smoke(far["img"], rng.uniform(0.1, 0.9) * tw, int(120 * s), s, rng, (70, 62, 60), n=7, k=0.45)
    layers.append(far)

    h = int(440 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    fires = []
    x = 10 * s
    for kind in ("wall", "gut", "wall", "wall"):
        if kind == "gut":
            w = rng.uniform(430, 500) * s
            gutted(sh, x, base, w, 3, s, rng, mood)
        else:
            w = rng.uniform(170, 280) * s
            ruin_wall(sh, x, base, w, rng.uniform(200, 320) * s, s, rng, floors=3)
            if rng.random() < 0.6:
                fires.append((x + w * rng.uniform(0.3, 0.7), base - 30 * s))
        x += w + rng.choice((0, 30, 70)) * s
    c0, c1 = x + 10 * s, x + 300 * s                                 # the bluff / le ressaut
    hf = hd_bg.periodic(tw, rng, 4, 20 * s)                          # the hillside behind it / le versant derrière
    hill = crest(c0 + 60 * s, tw + 40 * s, 130 * s, base, hf, 420 * s, 260 * s, 0.8, rng=rng, step=190 * s)
    xs = list(range(int(c0 + 60 * s), tw + 1, 8))
    sh.poly([(c0 + 60 * s, base + 1)] + [(px, hill(px)) for px in xs] + [(tw, base + 1)], (98, 114, 66))
    sh.poly([(px, hill(px)) for px in xs] + [(px, hill(px) + 16 * s) for px in xs[::-2]], None, "Light", 100)
    pines(sh, c1 + 40 * s, tw - 60 * s, lambda px: hill(px) + 8 * s, s, rng, 90, 240, (40, 130), (48, 78, 52))
    grass(sh, c0 + 60 * s, tw, hill, s, rng, DRY, 1.0, 6)
    cf = hd_bg.periodic(tw, rng, 7, 26 * s)
    ctop = crest(c0, c1, 240 * s, base, cf, 120 * s, 150 * s, rng=rng, step=38 * s)
    cliff(sh, c0, c1, ctop, base, s, rng, rng.choice(OCHRE), cap=DRY, capk=1.2)
    t0, t1 = c1 + 120 * s, tw - 240 * s                              # the trench along the slope / la tranchée
    sh.poly([(px, hill(px) + 40 * s) for px in range(int(t0), int(t1), 16)] + [(px, hill(px) + 54 * s) for px in range(int(t1), int(t0), -16)], (40, 34, 30))
    px = t0
    while px < t1:
        px += sandbags(sh, px, hill(px) + 38 * s, s, rng) + rng.uniform(10, 70) * s
    px = t0 + 20 * s
    while px < t1:
        px += t_posts()(sh, px, hill(px) + 66 * s, s, rng) + rng.uniform(60, 160) * s
    img = sh.finish(rng, mood, depth=0.03, foot=0.2)
    for fx, fy in fires:
        smoke(img, fx, fy - 40 * s, s, rng, (64, 58, 56), n=10, k=0.42)
    beams(img, s, rng, 3, (255, 222, 160), 46)
    layers.append({"img": img, "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "fires": some(rng, fires, FIRES), "lights": some(rng, sh.lamps, LIGHTS)})
    layers.append(front(tw, H, s, rng, mood, (168, 148, 118), (t_rubble(PLASTER), t_bags(), t_posts(), t_crates, t_rubble(PLASTER)), gap=(70, 200), tex=0.8, bump=0.5))
    from . import hd_stages
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "bomber", "plane_color": (60, 60, 66), "dust": mood["dust"],
           "window": (255, 170, 80), "hooks": {"mid": [hd_stages.hook_fires]}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 5, an old street at nightfall / une vieille rue à la nuit tombante
light("ms1_night", "rue", sky=[(0.0, (12, 14, 40)), (0.2, (30, 30, 74)), (0.42, (80, 60, 110)), (0.56, (170, 100, 120)), (0.66, (236, 150, 110)), (1.0, (80, 54, 60))],
      sun=(0.30, 0.66), glare=(120, 60, 50), haze=(104, 84, 116), wall=(0.44, 0.40, 0.54), lamps=0.7, clouds=((240, 160, 130), (70, 60, 110), 0.9))


def old_street(W, H, s, seed=215):
    """Mission 5. A street of an old town as the evening falls: roofs of tiles, shops and their lit windows, lamps, then
    a long wall of stone with trees over it. / Une rue de vieille ville quand le soir tombe : des toits de tuiles, des
    boutiques et leurs vitrines allumées, des réverbères, puis un long mur de pierre, des arbres par-dessus."""
    mood = MOODS["ms1_night"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.72)
    sky, sun, layers, twinkle = heaven(W, H, s, tw, rng, mood, cover=130, stretch=2.6, stars=60, glare=1100)
    layers.append(roofs_far(tw, int(300 * s), s, rng, mood, H - int(64 * s) - int(300 * s), rows=((110, 0.5), (50, 0.56), (0, 0.64)), towers=3))

    h = int(440 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    w0 = tw * 0.62                                                   # where the wall begins / là où le mur commence
    x = 8 * s
    while x < w0 - 120 * s:
        w = min(w0 - x - 6 * s, rng.uniform(170, 290) * s)
        euro_house(sh, x, base, w, rng.choice((2, 2, 3)), s, rng, mood, shop=0.75)
        x += w - 2 * s
    wt = base - 150 * s
    for px in (w0 + 120 * s, w0 + 400 * s, w0 + 640 * s, tw - 110 * s):   # the trees of a garden behind the wall
        tree(sh, px, base, rng.uniform(300, 390) * s, s, rng, DEEP, spread=rng.uniform(1.0, 1.4), low=0.46)
    masonry(sh, w0, wt, tw, base + 1, s, rng, ASHLAR, bw=48, bh=20)
    sh.rect(w0, wt, tw, base, None, "cast")
    sh.rect(w0 - 4 * s, wt - 8 * s, tw + 4 * s, wt, shade(ASHLAR[2], 1.1), "cast")
    sh.rect(w0, wt, tw, wt + 18 * s, None, "Dark", 90)
    px = w0
    while px < tw:                                                   # buttresses / des contreforts
        sh.poly([(px - 14 * s, base + 1), (px - 10 * s, wt + 20 * s), (px + 10 * s, wt + 20 * s), (px + 14 * s, base + 1)], ASHLAR[1], "cast")
        sh.poly([(px + 2 * s, wt + 20 * s), (px + 10 * s, wt + 20 * s), (px + 14 * s, base + 1), (px + 3 * s, base + 1)], None, "dark", 130)
        px += rng.uniform(190, 250) * s
    gx = w0 + (tw - w0) * 0.46                                       # a gate in the wall / une porte dans le mur
    sh.rect(gx - 44 * s, wt - 26 * s, gx + 44 * s, base + 1, ASHLAR[2], "cast")
    sh.poly([(gx - 50 * s, wt - 26 * s), (gx, wt - 50 * s), (gx + 50 * s, wt - 26 * s)], shade(ASHLAR[2], 1.08), "cast")
    door(sh, gx, base, 52 * s, 120 * s, s, rng, ASHLAR[0], dict(mood, lamps=0.0), arch=True)
    for sx in (-1, 1):
        lantern(sh, gx + sx * 38 * s, base - 128 * s, s, 80)
    for _ in range(7):                                               # ivy over the wall / du lierre
        ix = rng.uniform(w0 + 20 * s, tw - 60 * s)
        if abs(ix - gx) > 70 * s:
            for k in range(rng.randint(2, 5)):
                leaves(sh, ix + rng.uniform(-14, 14) * s, wt + k * 22 * s, 30 * s, 18 * s, s, rng, DEEP, tone=0.8)
    sh.rect(w0, base - 26 * s, tw, base + 1, None, "Dark", 130)
    px = 150 * s
    while px < tw - 40 * s:
        lamp_post(sh, px, base, 118, s, arm=14, pool=110)
        px += rng.uniform(300, 380) * s
    layers.append({"img": sh.finish(rng, mood, depth=0.03, tex=0.8), "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS)})

    def cart(sh, x, gy, s, rng):
        sh.rect(x, gy - 30 * s, x + 76 * s, gy - 12 * s, shade(WOOD, 1.2), "cast")
        sh.line([(x + 76 * s, gy - 16 * s), (x + 116 * s, gy + 4 * s)], WOOD, 2.4 * s, "cast")
        wheel(sh, x + 30 * s, gy + 8 * s, 18 * s, s)
        for i in range(3):
            sh.ellipse(x + 8 * s + i * 22 * s, gy - 44 * s, x + 28 * s + i * 22 * s, gy - 28 * s, shade((150, 132, 96), rng.uniform(0.8, 1.1)), "cast")
        return 120 * s
    layers.append(front(tw, H, s, rng, mood, (112, 104, 106), (t_crates, t_drums, cart), lip=(150, 144, 140), pools=7, gap=(180, 400), tex=0.9, bump=0.6))
    from . import hd_stages
    amb = {"stars": twinkle, "horizon": hz, "sun": sun, "explosions": True, "plane": "bomber", "plane_color": (44, 44, 60), "window": (255, 180, 96),
           "hooks": {"far": [hd_stages.hook_stacks]}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- the last mission, a jetty in the fog / la dernière mission, une jetée dans la brume
light("ms1_seafog", "neige", sky=[(0.0, (54, 70, 88)), (0.35, (104, 124, 136)), (0.58, (180, 190, 184)), (0.68, (222, 216, 190)), (0.80, (170, 180, 178)), (1.0, (96, 116, 124))],
      sun=(0.38, 0.56), glare=(90, 84, 60), haze=(170, 184, 184), wall=(0.56, 0.62, 0.66), rim=None, lamps=0.6, shadow=(90, 108, 124), sunc=(236, 236, 214),
      clouds=((230, 228, 210), (100, 118, 128), 0.8), grade=grading(116, 1.18, (0.96, 0), (1.0, 2), (1.02, 4), grey=0.1))
SEA = ((214, 214, 196), (140, 160, 164), (50, 70, 80), (90, 114, 122))


def jetty_sea(W, H, s, seed=216):
    """The last mission. An island of rock with its jungle and a bridge of rope, then a long jetty of steel on its piles
    over a sea in the fog. / Une île de roche, sa jungle et un pont de corde, puis une longue jetée d'acier sur ses
    pieux au-dessus d'une mer dans la brume."""
    mood = MOODS["ms1_seafog"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.60)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=122, stretch=3.2, disc=(250, 246, 220), glare=1200)
    layers.append(sea(tw, H - hz, s, rng, mood, (78, 100, 108), SEA, hz, sunx=sun[0], depth=0.3))

    h = int(230 * s)                                                 # islands in the fog / des îles dans la brume
    sh = Sheet(tw, h, s)
    base = h - 1
    x = rng.uniform(40, 200) * s
    while x < tw - 300 * s:
        w, hh = rng.uniform(260, 520) * s, rng.uniform(40, 96) * s
        top = rock(sh, x, base, w, hh, s, rng, (96, 104, 100), n=11)
        for (ax, ay) in top[2:-2]:
            leaves(sh, ax, ay - 8 * s, 34 * s, 20 * s, s, rng, MOSS, tone=0.8)
        x += w + rng.uniform(200, 520) * s
    img = sh.finish(rng, mood, depth=0.52, blur=1.0, tex=0.5)
    haze_band(img, int(base - 50 * s), int(base + 10 * s), (200, 208, 200), 0.6)
    layers.append({"img": img, "y": hz - h + int(26 * s), "f": 0.10, "stage": "far"})

    h = int(440 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    wy = base - 50 * s
    i1 = tw * 0.34                                                   # where the island ends / la fin de l'île
    water(sh, 0, tw, wy, h, s, rng, (62, 84, 92), SEA, dense=1.4)
    deck = base - 170 * s
    blinks = []
    jetty(sh, i1 - 60 * s, tw + 10 * s, deck, wy, s, rng, mood)
    hx = i1 + 300 * s                                                # a hut on the jetty, tanks, a mast
    sheeting(sh, hx, deck - 70 * s, hx + 130 * s, deck, s, rng)
    sh.rect(hx, deck - 70 * s, hx + 130 * s, deck, None, "cast")
    sh.poly([(hx - 8 * s, deck - 70 * s), (hx + 20 * s, deck - 88 * s), (hx + 138 * s, deck - 80 * s), (hx + 138 * s, deck - 70 * s)], (70, 62, 58), "cast")
    sh.rect(hx + 22 * s, deck - 50 * s, hx + 48 * s, deck - 30 * s, WARM)
    sh.rect(hx + 22 * s, deck - 50 * s, hx + 48 * s, deck - 30 * s, None, "lamp", 190)
    sh.ellipse(hx - 30 * s, deck - 100 * s, hx + 110 * s, deck + 30 * s, None, "pool", 220)
    sh.lamps.append((hx + 35 * s, deck - 40 * s))
    for k, (tx, tw_, th) in enumerate(((hx + 520 * s, 70, 96), (hx + 600 * s, 54, 74), (hx + 1040 * s, 80, 110))):
        tank(sh, tx, deck, tw_ * s, th * s, s, rng, ((150, 150, 144), (132, 104, 80), (120, 132, 130))[k])
    M2.mast(sh, hx + 760 * s, deck, 150 * s, s, blinks)
    for cx in (hx + 180 * s, hx + 880 * s, hx + 1200 * s):
        crate(sh, cx, deck, 40 * s, 30 * s, s, (128, 104, 76))
        sh.rect(cx, deck - 30 * s, cx + 40 * s, deck, None, "cast")
    bx = i1 + 560 * s                                                # a boat made fast under it / un bateau amarré dessous
    sh.poly([(bx, wy - 14 * s), (bx + 16 * s, wy + 8 * s), (bx + 150 * s, wy + 8 * s), (bx + 176 * s, wy - 20 * s)], (60, 66, 72), "cast")
    sh.rect(bx + 40 * s, wy - 44 * s, bx + 104 * s, wy - 16 * s, (176, 172, 160), "cast")
    sh.rect(bx + 50 * s, wy - 38 * s, bx + 70 * s, wy - 26 * s, WARM)
    sh.rect(bx + 50 * s, wy - 38 * s, bx + 70 * s, wy - 26 * s, None, "lamp", 190)
    sh.lamps.append((bx + 60 * s, wy - 32 * s))
    sh.line([(bx + 110 * s, wy - 16 * s), (bx + 110 * s, wy - 80 * s)], (80, 76, 70), 2 * s)
    cf = hd_bg.periodic(tw, rng, 7, 26 * s)                          # the island / l'île
    gap0, gap1 = i1 * 0.38, i1 * 0.60                                # a cleft, the bridge of rope over it
    ta = crest(10 * s, gap0, 260 * s, base, cf, 130 * s, 70 * s, rng=rng, step=38 * s)
    tb = crest(gap1, i1, 230 * s, base, cf, 70 * s, 200 * s, rng=rng, step=38 * s)
    ctop = lambda px: ta(px) if px < (gap0 + gap1) / 2 else tb(px)
    cliff(sh, 10 * s, gap0, ta, base, s, rng, (104, 106, 98), cap=MOSS, capk=2.0)
    cliff(sh, gap1, i1, tb, base, s, rng, (98, 102, 96), cap=MOSS, capk=2.0)
    for px, hh in ((150 * s, 250), (gap0 - 100 * s, 200), (gap1 + 110 * s, 230), (i1 - 250 * s, 190)):
        tree(sh, px, ctop(px) + 10 * s, hh * s, s, rng, MOSS, spread=rng.uniform(1.0, 1.4), low=0.36, lianas=3)
    for px in (90 * s, gap0 - 170 * s, gap1 + 40 * s, i1 - 330 * s):
        bush(sh, px, ctop(px + 50 * s) + 14 * s, 110 * s, 60 * s, s, rng, MOSS)
    M2.footbridge(sh, gap0 - 60 * s, gap1 + 60 * s, min(ta(gap0 - 60 * s), tb(gap1 + 60 * s)) + 4 * s, s, rng)
    img = sh.finish(rng, mood, depth=0.03, tex=0.7)
    haze_band(img, int(wy - 60 * s), int(wy + 20 * s), (206, 212, 204), 0.5)
    for _ in range(5):
        mx = rng.uniform(0, tw)
        puff(img, [(mx + i * 80 * s, wy - rng.uniform(0, 60) * s, rng.uniform(40, 70) * s) for i in range(5)], (214, 220, 212), 18 * s, 0.3)
    layers.append({"img": img, "y": H - h - int(30 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS), "blinks": blinks})

    def pile(sh, x, gy, s, rng):
        for i in range(rng.randint(1, 3)):
            sh.line([(x + i * 22 * s, gy + 30 * s), (x + i * 22 * s + rng.uniform(-3, 3) * s, gy - rng.uniform(16, 40) * s)], (70, 64, 58), 7 * s, "cast")
        return 60 * s
    layers.append(front(tw, H, s, rng, mood, (56, 76, 86), (pile, t_rocks(((96, 100, 96),), MOSS[2]), pile), h=96, wavy=1, top=0.34, gap=(200, 520), sea=SEA, tex=0.3, bump=0.1))
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "mist": (190, 204, 200), "plane": "heli", "plane_color": (60, 70, 76),
           "window": (255, 190, 110), "blink": (255, 60, 40), "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


PLACES = {"ms1_jungle": jungle, "ms1_bridge": bridge_town, "ms1_fort": snow_fort, "ms1_ruins": ruined_town, "ms1_street": old_street, "ms1_jetty": jetty_sea}
