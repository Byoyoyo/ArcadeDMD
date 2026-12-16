"""The places of Metal Slug 5, one per mission, in the real look of dmd/hd_real.py and the light of the
cinema. Our own drawings, nothing comes from a game."""
import math

from .hd_real import (BRICK, cloud_layer, door, FIRES, IRON, lantern, LIGHTS, MOODS, mountains, PLASTER, shade, Sheet,
                      some, WOOD)
from .hd_places import (beams, begin, bush, cliff, close, crest, falls, fern, forest, front, grading, grass, haze_band,
                        heaven, light, pine, puff, sea, smoke, t_bags, t_bush, t_crates, t_drums, t_rocks, t_rubble,
                        tree, water)
from .hd_places_b import car, CONCRETE, guard_rail, lamp_post, masonry, office_tower, ruin_wall, skyline, tiles
from .hd_places_c import control_tower, crane, lattice, RUST, stack, tank, viaduct
from . import hd_stages_ms as M1
from . import hd_stages_ms2 as M2

# ---------------------------------------------------------------------------- mission 1, ruins on a river of the jungle / des ruines sur une rivière de jungle
light("ms5_river", "cine", sky=[(0.0, (50, 70, 84)), (0.3, (120, 130, 110)), (0.5, (220, 196, 130)), (0.62, (255, 226, 150)), (0.74, (214, 170, 104)), (1.0, (96, 90, 60))],
      sun=(0.30, 0.52), glare=(140, 120, 50), haze=(196, 180, 124), dust=(240, 230, 170), wall=(0.60, 0.56, 0.44), shadow=(86, 100, 100), rim=None, lamps=0.6,
      sunc=(255, 240, 180), clouds=((255, 240, 190), (120, 136, 120), 0.8), grade=grading(112, 1.22, (1.04, 2), (0.99, 1), (0.88, 6)))
BRICKO = ((176, 104, 62), (160, 92, 56), (190, 118, 70), (148, 88, 58))
GOLD = ((196, 156, 80), (180, 140, 70), (210, 172, 96), (166, 128, 66))
JUNGLE = ((66, 98, 54), (82, 112, 58), (54, 84, 50), (96, 122, 62))


def brick_ruin(sh, x, base, w, h, s, rng, fires):
    """A hall of orange brick fallen in, its doorway, columns that were gilded, torches. / Une salle de brique orange
    effondrée, sa porte, des colonnes qui furent dorées, des torches."""
    n = max(4, int(w / (40 * s)))
    yy, ys = base - h * rng.uniform(0.7, 1.0), []
    for i in range(n):
        yy = min(base - h * 0.34, max(base - h, yy + rng.choice((0, 0, 1, -1, 1.5)) * rng.uniform(10, 36) * s))
        ys.append(yy)
    top_at = lambda px: ys[max(0, min(n - 1, int((px - x) / (w / n))))]
    for i, yv in enumerate(ys):
        masonry(sh, x + i * w / n, yv, x + (i + 1) * w / n + 1, base + 1, s, rng, BRICKO, bw=22, bh=9, vary=0.6)
        sh.rect(x + i * w / n, yv, x + (i + 1) * w / n, yv + 10 * s, None, "dark", 90)
    sh.rect(x + w - 10 * s, min(ys), x + w, base + 1, None, "dark", 130)
    for k in (0.34, 0.66):                                                                           # bands of stone / des bandeaux de pierre
        y = base - h * k
        for i, yv in enumerate(ys):
            if yv < y - 10 * s:
                sh.rect(x + i * w / n, y, x + (i + 1) * w / n + 1, y + 8 * s, GOLD[3], "cast")
    cx = x + w * rng.uniform(0.35, 0.65)                                                             # the doorway / la porte
    dw, dh = 70 * s, min(150 * s, base - top_at(cx) - 30 * s)
    sh.rect(cx - dw / 2 - 16 * s, base - dh - 16 * s, cx + dw / 2 + 16 * s, base, None, "hole")
    sh.rect(cx - dw / 2 - 12 * s, base - dh - 14 * s, cx + dw / 2 + 12 * s, base + 1, GOLD[1], "cast")
    sh.rect(cx - dw / 2, base - dh, cx + dw / 2, base + 1, (16, 10, 8))
    sh.rect(cx - dw / 2 + 12 * s, base - dh + 14 * s, cx + dw / 2 - 12 * s, base + 1, (60, 30, 14))
    sh.rect(cx - dw / 2 + 12 * s, base - dh + 14 * s, cx + dw / 2 - 12 * s, base + 1, None, "lamp", 70)
    for sx in (-1, 1):
        tx = cx + sx * (dw / 2 + 34 * s)
        if top_at(tx) < base - 130 * s:
            M1.torch(sh, tx, base - 96 * s, s, 100)
            fires.append((tx, base - 104 * s))
    px = x + 30 * s
    while px < x + w - 20 * s:                                                                       # the columns / les colonnes
        if abs(px - cx) > dw and rng.random() < 0.7:
            ch = min(base - top_at(px) + rng.uniform(-30, 40) * s, h * 1.06)
            sh.rect(px - 13 * s, base - ch, px + 13 * s, base + 1, GOLD[0], "cast")
            sh.rect(px + 3 * s, base - ch, px + 13 * s, base + 1, None, "dark", 150)
            sh.rect(px - 10 * s, base - ch, px - 5 * s, base + 1, None, "light", 90)
            for yy_ in range(int(base - ch + 20 * s), int(base), int(34 * s)):
                sh.line([(px - 13 * s, yy_), (px + 13 * s, yy_)], shade(GOLD[0], 0.6), 1.0 * s)
            sh.rect(px - 18 * s, base - ch - 10 * s, px + 18 * s, base - ch, GOLD[2], "cast")
            sh.rect(px - 18 * s, base - 10 * s, px + 18 * s, base + 1, GOLD[2], "cast")
        px += rng.uniform(70, 120) * s
    for _ in range(int(w / (60 * s))):                                                               # the forest has come back over it
        mx = rng.uniform(x, x + w - 40 * s)
        sh.poly([(mx, top_at(mx)), (mx + rng.uniform(20, 50) * s, top_at(mx)), (mx + rng.uniform(6, 30) * s, top_at(mx) + rng.uniform(20, 60) * s)], rng.choice(JUNGLE))
    for _ in range(3):
        rx = x + rng.uniform(0.05, 0.95) * w
        pts = [(rx + math.sin(i * 0.8) * 6 * s, top_at(rx) + i * (base - top_at(rx)) / 9) for i in range(10)]
        sh.line(pts, (84, 70, 52), 3.4 * s, "cast")
    sh.rect(x, base - 20 * s, x + w, base + 1, None, "Dark", 140)


def river_ruins(W, H, s, seed=251):
    """Mission 1. A river of the jungle in a low gold light: a waterfall, old stones on the bank, then halls of orange
    brick fallen in, their gilded columns and their torches. / Une rivière de jungle dans une lumière dorée et basse :
    une cascade, de vieilles pierres sur la berge, puis des salles de brique orange effondrées, leurs colonnes dorées et
    leurs torches."""
    mood = MOODS["ms5_river"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.70)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=136, stretch=2.8, glare=1400, disc=(255, 246, 200))
    layers.append(mountains(tw, int(230 * s), rng, s, mood, (110, 136, 100), 0.5, int(100 * s), 0.05, rough=0.9))

    h = int(400 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    forest(sh, tw, base - 20 * s, 320 * s, s, rng, JUNGLE)
    img = sh.finish(rng, mood, depth=0.44, blur=1.0, tex=0.6)
    for _ in range(6):
        mx = rng.uniform(0, tw)
        puff(img, [(mx + i * 70 * s, base - rng.uniform(30, 110) * s, rng.uniform(40, 70) * s) for i in range(5)], (226, 226, 180), 16 * s, 0.28)
    layers.append({"img": img, "y": H - int(44 * s) - h, "f": 0.16, "stage": "far"})

    h = int(440 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    wy = base - 70 * s
    gy = base - 40 * s
    r1 = tw * 0.44                                                   # where the river leaves the frame / la fin de la rivière
    fires = []
    water(sh, 0, r1 + 40 * s, wy, h, s, rng, (70, 96, 84), ((250, 230, 160), (160, 180, 140), (40, 60, 52), (50, 72, 60)), dense=1.5)
    sh.poly([(r1 - 20 * s, h), (r1, wy + 6 * s), (r1 + 60 * s, gy), (tw, gy), (tw, h)], (104, 100, 62))
    c1 = 470 * s                                                     # the rock of the falls / le rocher de la cascade
    ctop = crest(10 * s, c1, 320 * s, base, None, 70 * s, 130 * s, 0.4, rng=rng, step=44 * s)
    cliff(sh, 10 * s, c1, ctop, base, s, rng, (104, 104, 88), cap=JUNGLE, capk=2.4)
    fall = []
    fx, fw = 200 * s, 70 * s
    fy = max(ctop(fx), ctop(fx + fw)) + 10 * s
    sh.rect(fx - 5 * s, fy, fx + fw + 5 * s, base, (50, 58, 52))
    sh.rect(fx - 5 * s, fy, fx + fw + 5 * s, base, None, "hole")
    fall.append((fx, fw, fy + 2 * s, wy + 16 * s))
    tree(sh, 110 * s, ctop(110 * s) + 8 * s, 200 * s, s, rng, JUNGLE, spread=1.2, low=0.4, lianas=3)
    tree(sh, c1 - 140 * s, ctop(c1 - 140 * s) + 8 * s, 170 * s, s, rng, JUNGLE, spread=1.1, low=0.4, lianas=3)
    sx = c1 + 60 * s                                                 # stones standing in the water / des pierres dans l'eau
    for i in range(5):
        hh = rng.uniform(60, 190) * s
        masonry(sh, sx, wy + 16 * s - hh, sx + 54 * s, wy + 20 * s, s, rng, ((126, 122, 104), (112, 110, 96), (138, 132, 110)), bw=30, bh=18)
        sh.rect(sx, wy + 16 * s - hh, sx + 54 * s, wy + 20 * s, None, "cast")
        sh.rect(sx + 36 * s, wy + 16 * s - hh, sx + 54 * s, wy + 20 * s, None, "dark", 130)
        sh.poly([(sx - 4 * s, wy + 16 * s - hh), (sx + 30 * s, wy + 10 * s - hh), (sx + 58 * s, wy + 16 * s - hh), (sx + 30 * s, wy + 30 * s - hh)], rng.choice(JUNGLE))
        sh.rect(sx - 6 * s, wy - 4 * s, sx + 60 * s, wy + 14 * s, None, "Dark", 190)
        sx += rng.uniform(90, 150) * s
    x = r1 + 90 * s
    while x < tw - 200 * s:
        if rng.random() < 0.3:
            tree(sh, x + 20 * s, gy + 4 * s, rng.uniform(300, 390) * s, s, rng, JUNGLE, spread=1.2, low=0.44, lianas=4, roots=True)
            x += 90 * s
        w = min(tw - x - 60 * s, rng.uniform(300, 460) * s)
        brick_ruin(sh, x, gy + 6 * s, w, rng.uniform(230, 310) * s, s, rng, fires)
        x += w + rng.uniform(10, 70) * s
    tree(sh, tw - 80 * s, gy + 4 * s, 360 * s, s, rng, JUNGLE, spread=1.2, low=0.44, lianas=4, roots=True)
    for _ in range(int(tw / (36 * s))):
        px = rng.uniform(r1 + 40 * s, tw)
        fern(sh, px, gy + 6 * s, s, rng, rng.uniform(0.8, 1.4), JUNGLE)
    img = sh.finish(rng, mood, depth=0.02, tex=0.9)
    for fx, fw, fy0, fy1 in fall:
        falls(img, fx, fw, fy0, fy1, s, rng)
    for _ in range(4):
        mx = rng.uniform(0, r1)
        puff(img, [(mx + i * 60 * s, wy - rng.uniform(0, 26) * s, rng.uniform(30, 50) * s) for i in range(4)], (236, 236, 190), 14 * s, 0.24)
    beams(img, s, rng, 5, (255, 240, 170), 60)
    layers.append({"img": img, "y": H - h - int(30 * s), "f": 0.38, "stage": "mid", "fires": some(rng, fires, FIRES), "lights": some(rng, sh.lamps, LIGHTS)})
    layers.append(front(tw, H, s, rng, mood, (60, 76, 46), (t_bush(JUNGLE), t_rocks(((126, 122, 104),), JUNGLE[0]), t_rubble(BRICKO)), h=92, top=0.5, bands=(), gap=(200, 460),
                        tex=0.6, bump=0.2, grassy=JUNGLE, stones=False))
    from . import hd_stages
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "heli", "plane_color": (56, 64, 54), "fireflies": True, "mist": (180, 200, 150),
           "dust": mood["dust"], "window": (255, 170, 80), "hooks": {"mid": [hd_stages.hook_fires]}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 2, a works on the high ground / un ouvrage sur les plateaux
light("ms5_clear", "dore", sky=[(0.0, (30, 66, 130)), (0.35, (84, 130, 186)), (0.6, (170, 190, 200)), (0.72, (244, 214, 160)), (0.8, (220, 180, 140)), (1.0, (150, 130, 120))],
      sun=(0.26, 0.60), glare=(170, 120, 60), haze=(190, 184, 176), wall=(0.74, 0.70, 0.66), lamps=0.35, cast=(50, 14), clouds=((255, 236, 200), (130, 140, 170), 0.8))
MESA = ((150, 132, 110), (136, 120, 102), (164, 144, 118), (124, 110, 96))
GRASS = ((104, 124, 66), (92, 112, 60), (120, 134, 72), (84, 104, 58))


def scaffold_works(sh, x, base, w, hgt, s, rng, mood):
    """Uprights of iron, floors of timber, stairs between them, round a great tank. / Des montants de fer, des planchers
    de bois, des escaliers entre eux, autour d'un grand réservoir."""
    n = max(2, int(w / (90 * s)))
    levels = [base - k * 74 * s for k in range(1, int(hgt / (74 * s)) + 1)]
    for i in range(n + 1):
        px = x + i * w / n
        sh.line([(px, base), (px, levels[-1] - 30 * s)], shade(RUST[3], 0.9), 4 * s, "cast")
    for j, y in enumerate(levels):
        sh.rect(x - 10 * s, y - 5 * s, x + w + 10 * s, y, shade(WOOD, 1.3), "cast")
        sh.rect(x - 10 * s, y - 5 * s, x + w + 10 * s, y - 3.6 * s, shade(WOOD, 1.8))
        sh.line([(x - 10 * s, y - 26 * s), (x + w + 10 * s, y - 26 * s)], shade(RUST[3], 0.8), 1.4 * s)
        px = x - 10 * s
        while px <= x + w + 10 * s:
            sh.line([(px, y - 26 * s), (px, y - 5 * s)], shade(RUST[3], 0.8), 1.0 * s)
            px += 18 * s
        i0 = j % n                                                                                    # a stair down to the floor below
        a, b = (x + i0 * w / n + 8 * s, y), (x + (i0 + 1) * w / n - 8 * s, y + 74 * s if j else base)
        if j % 2:
            a, b = (b[0], a[1]), (a[0], b[1])
        for dy in (0, -5):
            sh.line([(a[0], a[1] + dy * s), (b[0], b[1] + dy * s)], shade(RUST[1], 0.8), 1.6 * s)
        for k in range(1, 9):
            kx, ky = a[0] + (b[0] - a[0]) * k / 9, a[1] + (b[1] - a[1]) * k / 9
            sh.line([(kx, ky - 5 * s), (kx, ky)], shade(RUST[1], 0.8), 1.0 * s)
        if rng.random() < mood["lamps"] + 0.3:
            lantern(sh, x + rng.uniform(0.2, 0.8) * w, y - 44 * s, s, 70)
    for i in range(n):
        sh.line([(x + i * w / n, base), (x + (i + 1) * w / n, levels[0])], shade(RUST[3], 0.8), 1.6 * s)


def plateau_works(W, H, s, seed=252):
    """Mission 2. High ground of rock and grass over a lake late in the day, then a works of iron and timber built round
    great tanks: floors, stairs, pipes. / De hauts plateaux de roche et d'herbe au-dessus d'un lac en fin de journée,
    puis un ouvrage de fer et de bois bâti autour de grands réservoirs : des planchers, des escaliers, des tuyaux."""
    mood = MOODS["ms5_clear"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.70)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=140, stretch=3.0, glare=1400)
    layers.append(mountains(tw, int(260 * s), rng, s, mood, (140, 140, 160), 0.56, int(70 * s), 0.05, rough=1.2))
    layers.append(sea(tw, H - hz, s, rng, mood, (110, 130, 150), ((255, 230, 170), (200, 200, 190), (60, 80, 110), (90, 110, 140)), hz, sunx=sun[0], depth=0.2))

    h = int(260 * s)                                                 # tables of rock far away / des tables de roche au loin
    sh = Sheet(tw, h, s)
    base = h - 1
    x = rng.uniform(0, 100) * s
    while x < tw - 200 * s:
        w = rng.uniform(260, 520) * s
        top = crest(x, x + w, rng.uniform(90, 200) * s, base, None, 60 * s, 60 * s, 0.4, rng=rng, step=50 * s)
        cliff(sh, x, x + w, top, base, s, rng, rng.choice(MESA), cap=GRASS, capk=0.8)
        x += w + rng.uniform(60, 300) * s
    layers.append({"img": sh.finish(rng, mood, depth=0.42, blur=0.9, tex=0.6), "y": hz - h + int(40 * s), "f": 0.16, "stage": "far"})

    h = int(450 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    w0 = tw * 0.34                                                   # where the works begin / le début de l'ouvrage
    stacks = []
    sh.rect(0, base - 30 * s, tw, base + 1, (116, 110, 96))
    ctop = crest(10 * s, w0 - 30 * s, 250 * s, base, None, 80 * s, 150 * s, 0.45, rng=rng, step=46 * s)
    cliff(sh, 10 * s, w0 - 30 * s, ctop, base, s, rng, MESA[0], cap=GRASS, capk=1.0)
    for px in (150 * s, 330 * s, 520 * s):
        if rng.random() < 0.7:
            pine(sh, px, ctop(px) + 6 * s, rng.uniform(90, 150) * s, s, rng, (56, 84, 56))
        bush(sh, px + 40 * s, ctop(px + 90 * s) + 12 * s, 100 * s, 50 * s, s, rng, GRASS)
    grass(sh, 30 * s, w0 - 60 * s, lambda px: ctop(px) + 3 * s, s, rng, GRASS, 1.2, 5)
    gy = base - 30 * s
    x = w0 + 30 * s
    k = 0
    while x < tw - 250 * s:
        tw_, th = rng.uniform(180, 230) * s, rng.uniform(290, 350) * s
        tank(sh, x, gy, tw_, th, s, rng, ((150, 120, 96), (128, 132, 130), (140, 104, 84))[k % 3], dome=True, bands=7)
        scaffold_works(sh, x + tw_ - 30 * s, gy, rng.uniform(170, 230) * s, th * 0.9, s, rng, mood)
        stacks.append((x + tw_ * 0.5, gy - th - tw_ * 0.16))
        x += tw_ + rng.uniform(250, 330) * s
        k += 1
    for yy, r, col in ((gy - 130 * s, 9, (132, 96, 66)), (gy - 60 * s, 6, (110, 120, 120))):       # the pipes from tank to tank
        M2.pipe(sh, w0 + 30 * s, x - 100 * s, yy, r * s, s, col, 220)
    for px in (w0 + 10 * s, tw - 120 * s):
        lamp_post(sh, px, gy, 150, s, arm=18, pool=110, lit=False)
    img = sh.finish(rng, mood, depth=0.03, tex=0.9, foot=0.12)
    for sx, sy in stacks[:2]:
        smoke(img, sx, sy, s, rng, (226, 222, 214), n=7, k=0.4, lean=12)
    layers.append({"img": img, "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS), "stacks": stacks[:2]})
    layers.append(front(tw, H, s, rng, mood, (128, 120, 96), (t_rocks(MESA, GRASS[0]), t_bush(GRASS), t_drums, t_crates), gap=(180, 420), tex=0.8, bump=0.4, grassy=GRASS))
    from . import hd_stages
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "heli", "plane_color": (70, 70, 80), "dust": mood["dust"], "window": (255, 180, 96),
           "hooks": {"mid": [hd_stages.hook_stacks]}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 3, a city at night / une ville la nuit
light("ms5_city", "rue", sky=[(0.0, (6, 8, 20)), (0.5, (16, 20, 44)), (0.8, (44, 38, 62)), (1.0, (70, 50, 62))], sun=(0.5, 0.9), glare=(60, 36, 30), haze=(40, 40, 64),
      wall=(0.34, 0.36, 0.46), rim=None, lamps=0.4, shadow=(70, 76, 110), lampc=(255, 214, 150), pool_r=34, pool_k=1.8, clouds=((90, 80, 100), (20, 22, 40), 0.7),
      grade=grading(108, 1.24, (1.0, 0), (0.98, 1), (1.04, 6)))


def shutter_shop(sh, x, base, w, h, s, rng, mood):
    """A low shop between two towers, its shutter of iron down. / Une boutique basse entre deux tours, son rideau de fer baissé."""
    wall = rng.choice(CONCRETE)
    sh.rect(x, base - h, x + w, base + 1, wall)
    sh.rect(x - 3 * s, base - h - 5 * s, x + w + 3 * s, base - h, shade(wall, 1.1), "cast")
    sh.rect(x + w - 8 * s, base - h, x + w, base + 1, None, "dark", 140)
    a, b = x + 16 * s, x + w - 16 * s
    sh.rect(a - 4 * s, base - h * 0.7 - 4 * s, b + 4 * s, base, None, "hole")
    sh.rect(a, base - h * 0.7, b, base + 1, (96, 102, 106))
    yy = base - h * 0.7
    while yy < base:
        sh.rect(a, yy, b, yy + 1.4 * s, (60, 64, 68))
        yy += 7 * s
    M2.board(sh, a, base - h + 8 * s, b, base - h * 0.7 - 10 * s, s, rng, lit=rng.random() < 0.6)
    for _ in range(2):                                                                               # marks of paint on the shutter
        px = rng.uniform(a, b - 40 * s)
        sh.line([(px, base - rng.uniform(20, 60) * s), (px + rng.uniform(20, 50) * s, base - rng.uniform(20, 70) * s)], rng.choice(((150, 60, 50), (60, 110, 120), (200, 190, 170))), 2 * s)


def night_towers(W, H, s, seed=253):
    """Mission 3. A street of a city at night: towers of offices with their glass broken, a few floors still lit, shops
    behind their shutters of iron, a scaffold, lamps. / Une rue de ville la nuit : des tours de bureaux aux vitres
    cassées, quelques étages encore allumés, des boutiques derrière leurs rideaux de fer, un échafaudage, des réverbères."""
    mood = MOODS["ms5_city"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.74)
    sky, sun, layers, twinkle = heaven(W, H, s, tw, rng, mood, cover=130, stretch=3.0, stars=60, disc=None, glare=1700)
    layers.append(skyline(tw, int(400 * s), s, rng, mood, 0.46, H - int(50 * s) - int(400 * s), 0.10, lit=0.22, col=(60, 66, 90), wmin=60, wmax=150, hmin=0.4, hmax=1.0, stage="sky",
                          blur=1.2))
    layers.append(skyline(tw, int(330 * s), s, rng, mood, 0.26, H - int(60 * s) - int(330 * s), 0.16, lit=0.3, col=(70, 74, 96), wmin=80, wmax=180, hmin=0.3, hmax=0.95))

    h = int(470 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    x = 8 * s
    k = 0
    sc = None
    while x < tw - 160 * s:
        if k % 2 == 0:
            w = min(tw - x - 8 * s, rng.uniform(300, 420) * s)
            office_tower(sh, x, base, w, rng.uniform(470, 520) * s, s, rng, mood, broken=rng.uniform(0.14, 0.34), lit=rng.uniform(0.06, 0.16),
                         frame=rng.choice(((104, 110, 118), (120, 112, 104), (92, 100, 112))), glass=rng.choice(((48, 66, 84), (44, 72, 76), (60, 64, 80))))
            if sc is None and k >= 2:
                sc = (x, w)
        else:
            w = min(tw - x - 8 * s, rng.uniform(190, 260) * s)
            shutter_shop(sh, x, base, w, rng.uniform(130, 170) * s, s, rng, mood)
        x += w - 2 * s
        k += 1
    if sc is not None:                                               # a scaffold up one front / un échafaudage
        ax, aw = sc
        px = ax + 10 * s
        while px <= ax + aw * 0.6:
            sh.line([(px, base), (px, 0)], (120, 124, 128), 2 * s, "cast")
            px += aw * 0.2
        yy = base - 70 * s
        while yy > 0:
            sh.rect(ax + 4 * s, yy - 4 * s, ax + aw * 0.6 + 6 * s, yy, shade(WOOD, 1.4), "cast")
            sh.line([(ax + 10 * s, yy), (ax + 10 * s + aw * 0.2, yy + 70 * s)], (104, 108, 112), 1.2 * s)
            yy -= 70 * s
    px = 150 * s
    while px < tw - 40 * s:
        lamp_post(sh, px, base, 150, s, arm=18, pool=120, col=(40, 40, 46), lit=rng.random() < 0.8)
        px += rng.uniform(330, 420) * s
    sh.rect(0, base - 26 * s, tw, base + 1, (70, 70, 76))            # the road in front of them / la chaussée
    sh.rect(0, base - 26 * s, tw, base - 23 * s, (120, 120, 124))
    x = 60 * s
    while x < tw - 130 * s:
        if rng.random() < 0.6:
            x += car(sh, x, base - 20 * s, s, rng)
        x += rng.uniform(80, 300) * s
    img = sh.finish(rng, mood, depth=0.03, tex=0.8)
    haze_band(img, int(base - 150 * s), int(base - 20 * s), (90, 80, 100), 0.2)
    layers.append({"img": img, "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS)})

    def glass_heap(sh, x, gy, s, rng):
        for _ in range(rng.randint(6, 12)):
            rr, rx = rng.uniform(5, 15) * s, x + rng.uniform(0, 110) * s
            sh.poly([(rx - rr, gy + 8 * s), (rx - rr * 0.4, gy - rr * 0.7), (rx + rr * 0.6, gy - rr * 0.3), (rx + rr, gy + 8 * s)], shade(rng.choice(CONCRETE), rng.uniform(0.6, 0.9)), "cast")
        return 110 * s
    from .hd_stages_ms4 import dustbin, hydrant
    layers.append(front(tw, H, s, rng, mood, (84, 84, 92), (glass_heap, dustbin, hydrant, glass_heap), lip=(130, 130, 136), pools=7, gap=(180, 420), tex=0.9, bump=0.5))
    amb = {"stars": twinkle, "horizon": hz, "sun": sun, "explosions": True, "plane": "heli", "plane_color": (30, 32, 46), "window": (255, 200, 130),
           "searchlights": [(0.3, 0.9), (0.72, 1.1)], "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 4, a naval base / une base navale
light("ms5_naval", "dore", sky=[(0.0, (50, 90, 150)), (0.4, (120, 160, 200)), (0.64, (214, 214, 200)), (0.72, (250, 226, 170)), (1.0, (150, 160, 170))], sun=(0.30, 0.62),
      glare=(150, 130, 90), haze=(196, 200, 200), wall=(0.80, 0.78, 0.76), lamps=0.15, cast=(46, 14), shadow=(104, 110, 140), rim=(255, 240, 210),
      clouds=((255, 250, 236), (150, 164, 190), 0.8), grade=grading(120, 1.2, (1.0, 0), (1.0, 0), (0.98, 4)))
NAVY = ((150, 156, 160), (136, 142, 148), (164, 168, 170), (124, 130, 138))


def warship(sh, x, wy, w, s, rng, blinks=None):
    """A grey ship of war lying off. / Un navire de guerre gris au mouillage."""
    col = NAVY[1]
    hh = w * 0.07
    sh.poly([(x, wy - hh), (x + w * 0.03, wy + 4 * s), (x + w * 0.95, wy + 4 * s), (x + w, wy - hh * 1.5), (x + w * 0.7, wy - hh), (x + w * 0.2, wy - hh)], col, "cast")
    sh.poly([(x + w * 0.03, wy + 4 * s), (x + w * 0.95, wy + 4 * s), (x + w * 0.96, wy - 4 * s), (x + w * 0.02, wy - 4 * s)], shade(col, 0.6))
    for a, b, hgt in ((0.30, 0.62, 1.0), (0.36, 0.54, 1.9), (0.40, 0.48, 2.9)):
        sh.rect(x + w * a, wy - hh * (1 + hgt), x + w * b, wy - hh, shade(col, 1.06), "cast")
        sh.rect(x + w * b - w * 0.02, wy - hh * (1 + hgt), x + w * b, wy - hh, None, "dark", 110)
    sh.poly([(x + w * 0.56, wy - hh * 2), (x + w * 0.57, wy - hh * 3.2), (x + w * 0.62, wy - hh * 3.2), (x + w * 0.63, wy - hh * 2)], shade(col, 0.8), "cast")
    sh.line([(x + w * 0.44, wy - hh * 3.9), (x + w * 0.44, wy - hh * 6.0)], shade(col, 0.7), 1.6 * s)
    sh.line([(x + w * 0.41, wy - hh * 5.2), (x + w * 0.47, wy - hh * 5.2)], shade(col, 0.7), 1.2 * s)
    for a in (0.16, 0.76):                                                                           # her guns / ses pièces
        sh.rect(x + w * a, wy - hh * 1.5, x + w * (a + 0.06), wy - hh, shade(col, 0.9), "cast")
        sh.line([(x + w * (a + 0.03), wy - hh * 1.3), (x + w * (a + (0.12 if a > 0.5 else -0.06)), wy - hh * 1.5)], shade(col, 0.7), 1.6 * s)
    if blinks is not None:
        blinks.append((x + w * 0.44, wy - hh * 6.0))


def naval_base(W, H, s, seed=254):
    """Mission 4. A naval base in a clear morning: sheds of iron, a control tower, a quay of brick with its round
    windows, cranes and their hooks, grey ships lying off. / Une base navale par un matin clair : des hangars de tôle,
    une tour de contrôle, un quai de brique à hublots, des grues et leurs crochets, des navires gris au mouillage."""
    mood = MOODS["ms5_naval"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.66)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=140, stretch=3.0, glare=1400, disc=(255, 250, 230))
    layers.append(sea(tw, H - hz, s, rng, mood, (110, 140, 164), ((255, 244, 210), (190, 210, 220), (70, 100, 130), (130, 160, 180)), hz, sunx=sun[0], depth=0.24))

    h = int(170 * s)                                                 # the ships lying off / les navires au mouillage
    sh = Sheet(tw, h, s)
    base = h - 1
    far_blinks = []
    x = rng.uniform(60, 300) * s
    while x < tw - 420 * s:
        w = rng.uniform(300, 420) * s
        warship(sh, x, base - 4 * s, w, s, rng, far_blinks)
        x += w + rng.uniform(300, 700) * s
    layers.append({"img": sh.finish(rng, mood, depth=0.46, blur=0.8, tex=0.4), "y": hz - h + int(30 * s), "f": 0.10, "stage": "far", "blinks": far_blinks[:2]})

    h = int(450 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    blinks = []
    x = 20 * s
    for kind in ("hangar", "tower", "hangar", "brick", "crane", "tanks", "crane", "tower"):
        if x > tw - 220 * s:
            break
        if kind == "hangar":
            w = rng.uniform(330, 400) * s
            M2.hangar(sh, x, base, w, rng.uniform(150, 180) * s, s, rng, mood, open_=rng.random() < 0.6)
        elif kind == "tower":
            w = 110 * s
            control_tower(sh, x + 55 * s, base, rng.uniform(250, 300) * s, s, rng, mood, blinks=blinks)
        elif kind == "brick":                                        # the long house of brick on the quay / la longue bâtisse de brique
            w = rng.uniform(480, 560) * s
            bh = 150 * s
            masonry(sh, x, base - bh, x + w, base + 1, s, rng, BRICK, bw=22, bh=9, vary=0.6)
            sh.rect(x + w - 10 * s, base - bh, x + w, base + 1, None, "dark", 150)
            sh.rect(x - 4 * s, base - bh - 8 * s, x + w + 4 * s, base - bh, (190, 184, 170), "cast")
            sh.rect(x, base - bh, x + w, base - bh + 18 * s, None, "Dark", 80)
            px = x + 34 * s
            while px < x + w - 20 * s:                               # the round windows / les hublots
                sh.ellipse(px - 15 * s, base - bh * 0.72 - 15 * s, px + 15 * s, base - bh * 0.72 + 15 * s, (190, 184, 170))
                sh.ellipse(px - 11 * s, base - bh * 0.72 - 11 * s, px + 11 * s, base - bh * 0.72 + 11 * s, (30, 40, 52))
                sh.ellipse(px - 17 * s, base - bh * 0.72 - 17 * s, px + 17 * s, base - bh * 0.72 + 17 * s, None, "hole", 120)
                sh.ellipse(px - 9 * s, base - bh * 0.72 - 9 * s, px, base - bh * 0.72, None, "light", 60)
                px += 62 * s
            for dx in (0.2, 0.7):
                door(sh, x + w * dx, base, 44 * s, 70 * s, s, rng, BRICK[0], mood, arch=True)
            tiles(sh, x, x + w, base - bh - 44 * s, base - bh - 8 * s, s, rng, (96, 100, 108))
        elif kind == "crane":
            w = 330 * s
            crane(sh, x + 120 * s, base, rng.uniform(360, 400) * s, s, rng, col=rng.choice(((166, 132, 60), (150, 156, 160))), to=1, blinks=blinks, load=False)
            stack(sh, x + 200 * s, base, s, rng, cols=1, rows=2, w=100, h=40)
        else:
            w = 0
            for tw_, th in ((80, 120), (80, 120), (60, 90)):
                tank(sh, x + w, base, tw_ * s, th * s, s, rng, NAVY[2])
                w += (tw_ + 12) * s
        x += w + rng.uniform(20, 70) * s
    M2.mast(sh, tw - 90 * s, base, 230 * s, s, blinks)
    px = 120 * s
    while px < tw:
        lamp_post(sh, px, base, 140, s, arm=18, pool=100, lit=False)
        px += rng.uniform(420, 520) * s
    layers.append({"img": sh.finish(rng, mood, depth=0.03, tex=0.9, foot=0.1), "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS),
                   "blinks": blinks})

    def bollard(sh, x, gy, s, rng):
        sh.rect(x, gy - 20 * s, x + 16 * s, gy + 6 * s, (60, 60, 66), "cast")
        sh.rect(x - 4 * s, gy - 24 * s, x + 20 * s, gy - 18 * s, (60, 60, 66))
        sh.line([(x + 8 * s, gy - 10 * s), (x + 90 * s, gy + 14 * s)], (120, 110, 90), 2 * s)
        return 90 * s
    layers.append(front(tw, H, s, rng, mood, (150, 148, 144), (bollard, t_drums, t_crates, bollard), lip=(176, 174, 168), gap=(180, 420), tex=0.9, bump=0.5))
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "heli", "plane_color": (90, 96, 104), "dust": (240, 236, 220), "window": (255, 200, 130),
           "blink": (255, 60, 40), "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- the last mission, a city on fire / la dernière mission, une ville en feu
light("ms5_fire", "cine", sky=[(0.0, (12, 6, 10)), (0.3, (50, 14, 14)), (0.55, (150, 40, 20)), (0.70, (240, 110, 40)), (0.80, (255, 170, 70)), (1.0, (90, 30, 20))],
      sun=(0.46, 0.80), glare=(190, 80, 20), haze=(120, 44, 30), dust=(255, 150, 70), wall=(0.42, 0.32, 0.32), shadow=(110, 70, 80), rim=(255, 130, 60), lamps=0.25,
      sunc=(255, 170, 100), lampc=(255, 214, 160), clouds=((230, 100, 50), (20, 10, 14), 1.0), grade=grading(108, 1.26, (1.06, 2), (0.96, 0), (0.90, 2)))


def burnt_car(sh, x, base, s, rng):
    return car(sh, x, base, s, rng, col=rng.choice(((44, 40, 40), (60, 48, 44), (52, 50, 54))))


def fire_city(W, H, s, seed=255):
    """The last mission. A city burning in the night: its ruins black against a sky of fire, and before them a motorway
    on its piers, broken, its rails torn, cars left where they stopped. / Une ville qui brûle dans la nuit : ses ruines
    noires sur un ciel d'incendie, et devant elles une autoroute sur ses piles, rompue, ses glissières arrachées, des
    voitures laissées là."""
    mood = MOODS["ms5_fire"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.76)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=108, stretch=2.0, glare=1900, disc=None)
    layers.append(cloud_layer(tw, int(H * 0.5), rng, s, cover=120, white=(120, 40, 26), grey=(14, 8, 10), k=1.0, stretch=3.4, f=0.02))
    far = skyline(tw, int(380 * s), s, rng, mood, 0.30, H - int(50 * s) - int(380 * s), 0.10, lit=0.03, ruined=0.7, col=(60, 40, 40), wmin=60, wmax=160, hmin=0.3, hmax=1.0,
                  stage="far", blur=1.0, glow=(255, 170, 80))
    for _ in range(5):
        smoke(far["img"], rng.uniform(0, tw), int(rng.uniform(120, 260) * s), s, rng, (26, 14, 14), n=9, rise=30, k=0.6, lean=16)
    layers.append(far)
    near_city = skyline(tw, int(300 * s), s, rng, mood, 0.12, H - int(60 * s) - int(300 * s), 0.16, lit=0.05, ruined=0.8, col=(52, 38, 40), wmin=80, wmax=190, hmin=0.3,
                        hmax=0.95, glow=(255, 170, 80))
    layers.append(near_city)

    h = int(450 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    fires = []
    deck = base - 200 * s
    g0 = tw * rng.uniform(0.50, 0.56)                                # where the road is down / là où la voie est tombée
    g1 = g0 + 260 * s
    for x0, w in ((60 * s, 250 * s), (g0 - 30 * s, 300 * s), (tw - 420 * s, 260 * s)):   # what is left under and beyond the road
        ruin_wall(sh, x0, base, w, rng.uniform(150, 260) * s, s, rng, wall=shade(rng.choice(PLASTER), 0.8), floors=2)
        fires.append((x0 + w * rng.uniform(0.3, 0.7), base - 40 * s))
    viaduct(sh, -20 * s, tw + 20 * s, deck, base, s, rng, mood, span=260, gap=(g0, g1))
    guard_rail(sh, 0, g0 - 6 * s, deck - 12 * s, s, rng, broken=0.3)
    guard_rail(sh, g1 + 6 * s, tw, deck - 12 * s, s, rng, broken=0.3)
    sh.poly([(g0 + 30 * s, base + 1), (g0 + 70 * s, base - 70 * s), (g0 + 190 * s, base - 110 * s), (g0 + 250 * s, base - 30 * s), (g0 + 270 * s, base + 1)], CONCRETE[1], "cast")   # the fallen span
    sh.poly([(g0 + 190 * s, base - 110 * s), (g0 + 250 * s, base - 30 * s), (g0 + 270 * s, base + 1), (g0 + 180 * s, base + 1)], None, "dark", 140)
    for _ in range(6):
        px = g0 + rng.uniform(40, 240) * s
        sh.line([(px, base - rng.uniform(40, 100) * s), (px + rng.uniform(-20, 20) * s, base - rng.uniform(100, 150) * s)], IRON, 1.2 * s)
    x = 100 * s
    while x < tw - 130 * s:                                          # cars left on the road / des voitures laissées là
        if not (g0 - 120 * s < x < g1 + 20 * s) and rng.random() < 0.6:
            x += burnt_car(sh, x, deck - 10 * s, s, rng)
        x += rng.uniform(90, 300) * s
    gx = tw * 0.2                                                    # a frame of signs over the road / un portique
    for px in (gx, gx + 230 * s):
        sh.line([(px, deck - 12 * s), (px, deck - 150 * s)], (70, 72, 76), 3.4 * s, "cast")
    lattice(sh, (gx - 6 * s, deck - 150 * s), (gx + 236 * s, deck - 150 * s), s, (70, 72, 76), width=12, w=1.6)
    for bx, bw in ((gx + 14 * s, 90 * s), (gx + 120 * s, 96 * s)):
        sh.poly([(bx, deck - 146 * s), (bx + bw, deck - 146 * s), (bx + bw + rng.uniform(-6, 6) * s, deck - 100 * s), (bx + rng.uniform(-6, 6) * s, deck - 100 * s)], (40, 78, 66), "cast")
        sh.rect(bx + 8 * s, deck - 132 * s, bx + bw - 10 * s, deck - 126 * s, (190, 196, 186))
        sh.rect(bx + 8 * s, deck - 118 * s, bx + bw * 0.6, deck - 112 * s, (190, 196, 186))
    img = sh.finish(rng, mood, depth=0.03, tex=0.9)
    for fx, fy in fires:
        smoke(img, fx, fy - 30 * s, s, rng, (30, 18, 18), n=10, rise=30, k=0.5, lean=14)
    layers.append({"img": img, "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "fires": some(rng, fires, FIRES), "lights": some(rng, sh.lamps, LIGHTS)})
    layers.append(front(tw, H, s, rng, mood, (96, 84, 84), (t_rubble(CONCRETE), t_drums, t_rubble(CONCRETE), t_bags()), gap=(120, 320), pools=4, tex=0.9, bump=0.5))
    from . import hd_stages
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "bomber", "plane_color": (30, 20, 22), "dust": mood["dust"], "window": (255, 160, 70),
           "searchlights": [(0.24, 1.0), (0.7, 0.8)], "hooks": {"mid": [hd_stages.hook_fires]}}
    return close(sky, layers, W, tw, mood, amb)


PLACES = {"ms5_river": river_ruins, "ms5_works": plateau_works, "ms5_towers": night_towers, "ms5_naval": naval_base, "ms5_fire": fire_city}
