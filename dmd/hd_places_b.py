"""Pieces shared by the places of the Metal Slug games: what is built. Houses, blocks, towers, ruins, a
bridge, a station, a fort, and what stands in a street. Our own drawings, nothing comes from a game.
/ Des pièces communes aux lieux : ce qui est bâti."""
import math

from .hd_real import (BRICK, INSIDE, IRON, PAINT, PLASTER, WOOD, SS, Sheet, awning, balcony, bricks, door, lantern, mix, opening, shade)
from .hd_places import DEEP, leaves

TILE = ((150, 84, 62), (136, 74, 58), (160, 96, 70), (124, 72, 60))
SLATE = ((78, 84, 96), (70, 76, 88), (88, 92, 102))
STUCCO = ((206, 196, 172), (188, 176, 150), (214, 200, 160), (176, 168, 156), (198, 178, 150), (170, 160, 140), (206, 186, 160), (182, 150, 128))
ASHLAR = ((150, 144, 130), (136, 132, 122), (160, 152, 134), (126, 124, 116))
CONCRETE = ((132, 134, 126), (120, 124, 118), (142, 142, 132), (112, 116, 112))
WARM = (255, 210, 140)
CARS = ((60, 72, 88), (110, 54, 48), (74, 86, 70), (150, 146, 134), (40, 42, 48), (96, 100, 108), (132, 104, 60))


def masonry(sh, x0, y0, x1, y1, s, rng, cols=ASHLAR, bw=44, bh=18, vary=0.5):
    """Courses of dressed stone. / Des assises de pierre de taille."""
    base = cols[0]
    sh.rect(x0, y0, x1, y1, base)
    y, j = y0, 0
    while y < y1:
        yb = min(y1, y + bh * s)
        x = x0 - (j % 2) * bw * 0.5 * s
        while x < x1:
            w = bw * s * rng.uniform(0.8, 1.25)
            xa, xb = max(x0, x), min(x1, x + w)
            if xb > xa:
                if rng.random() < vary:
                    sh.rect(xa, y, xb, yb, shade(rng.choice(cols), rng.uniform(0.9, 1.08)))
                sh.rect(xb - 1.1 * s, y, xb, yb, shade(base, 0.74))
            x += w
        sh.rect(x0, yb - 1.1 * s, x1, yb, shade(base, 0.72))
        y, j = yb, j + 1


def tiles(sh, x0, x1, y0, y1, s, rng, col, inset=4):
    """A pitched roof seen from the street, its rows of tiles. / Un toit en pente vu de la rue, ses rangs de tuiles."""
    xa = lambda y: x0 - 6 * s + (inset + 6) * s * (y1 - y) / max(1, y1 - y0)
    xb = lambda y: x1 + 6 * s - (inset + 6) * s * (y1 - y) / max(1, y1 - y0)
    sh.poly([(xa(y1), y1), (xb(y1), y1), (xb(y0), y0), (xa(y0), y0)], col, "cast")
    y = y0 + 5 * s
    while y < y1:
        sh.line([(xa(y), y), (xb(y), y)], shade(col, 0.76), 0.8 * s)
        y += 5 * s
    for _ in range(int((x1 - x0) / (9 * s))):                                                        # tiles of another firing
        px, py = rng.uniform(x0, x1 - 8 * s), y0 + rng.randint(0, max(0, int((y1 - y0) / (5 * s)) - 1)) * 5 * s
        if xa(py) < px < xb(py) - 8 * s:
            sh.rect(px, py + 1 * s, px + rng.uniform(5, 12) * s, py + 4.4 * s, shade(col, rng.choice((0.8, 0.86, 1.12, 1.2))))
    sh.poly([(xa(y0), y0), (xb(y0), y0), (xb(y0 + (y1 - y0) * 0.5), y0 + (y1 - y0) * 0.5), (xa(y0 + (y1 - y0) * 0.5), y0 + (y1 - y0) * 0.5)], None, "light", 50)
    sh.line([(xa(y0), y0), (xb(y0), y0)], shade(col, 1.2), 1.6 * s)
    sh.rect(x0 - 8 * s, y1, x1 + 8 * s, y1 + 4 * s, shade(col, 0.6), "cast")


def chimney(sh, x, y, s, rng, h=24, col=None):
    col = col or rng.choice(BRICK)
    sh.rect(x, y - h * s, x + 14 * s, y + 6 * s, col, "cast")
    sh.rect(x + 9 * s, y - h * s, x + 14 * s, y + 6 * s, None, "dark", 150)
    sh.rect(x - 2 * s, y - h * s - 3 * s, x + 16 * s, y - h * s, shade(col, 1.14), "cast")
    for px in (x + 3 * s, x + 9 * s):
        sh.rect(px, y - h * s - 9 * s, px + 3.4 * s, y - h * s - 3 * s, (120, 80, 62))
    return (x + 7 * s, y - h * s - 10 * s)


def vitrine(sh, x0, x1, base, s, rng, mood, lit=None, top=58, wall=(120, 110, 100)):
    """The window of a shop, lit or not. / La vitrine d'une boutique, allumée ou non."""
    lit = rng.random() < mood["lamps"] + 0.25 if lit is None else lit
    y0, y1 = base - top * s, base - 14 * s
    sh.rect(x0 - 3 * s, y0 - 3 * s, x1 + 3 * s, y1 + 2 * s, None, "hole")
    sh.rect(x0 - 3 * s, y0 - 3 * s, x1 + 3 * s, y1 + 3 * s, shade(wall, 0.5))
    sh.rect(x0, y0, x1, y1, WARM if lit else (34, 40, 46))
    for _ in range(max(2, int((x1 - x0) / (16 * s)))):                                               # what is for sale, against the light
        gx, gw, gh = rng.uniform(x0 + 3 * s, x1 - 12 * s), rng.uniform(5, 10) * s, rng.uniform(8, 22) * s
        sh.rect(gx, y1 - gh, gx + gw, y1, (112, 76, 48) if lit else (22, 26, 30))
    n = max(1, int((x1 - x0) / (30 * s)))
    for i in range(1, n):
        sh.rect(x0 + i * (x1 - x0) / n - 1 * s, y0, x0 + i * (x1 - x0) / n + 1 * s, y1, shade(wall, 0.42))
    sh.rect(x0, y0 + 10 * s, x1, y0 + 11.6 * s, shade(wall, 0.42))
    if lit:
        sh.rect(x0, y0, x1, y1, None, "lamp", 150)
        sh.ellipse(x0 - 30 * s, y0 - 30 * s, x1 + 30 * s, base + 40 * s, None, "pool", 230)
        sh.lamps.append(((x0 + x1) / 2, (y0 + y1) / 2))
    else:
        sh.poly([(x0, y0), (x0 + (x1 - x0) * 0.4, y0), (x0 + (x1 - x0) * 0.2, y1), (x0, y1)], None, "light", 40)
    sh.rect(x0 - 5 * s, y1 + 2 * s, x1 + 5 * s, base + 1, shade(wall, 0.8), "cast")


def euro_house(sh, x, base, w, floors, s, rng, mood, shop=0.5, roofs=TILE, walls=STUCCO, gable=0.2, fh=62):
    """A house of a town of old Europe: plaster, shutters, a roof of tiles, a shop under it sometimes.
    / Une maison de vieille ville : enduit, volets, toit de tuiles, une boutique dessous parfois."""
    wall = rng.choice(walls)
    gh, fh = 80 * s, fh * s
    top = base - gh - floors * fh
    sh.rect(x, top, x + w, base + 1, wall)
    sh.rect(x + w - 7 * s, top, x + w, base + 1, None, "dark", 150)
    sh.poly([(x, top), (x + w * 0.5, top), (x + w * 0.2, base - gh), (x, base - gh * 0.6)], None, "Light", 80)
    sh.rect(x, base - 12 * s, x + w, base + 1, shade(wall, 0.78))
    sh.rect(x, base - 26 * s, x + w, base + 1, None, "Dark", 110)
    trim = rng.choice(((228, 222, 208), mix(wall, (240, 236, 226), 0.5), None))
    n = max(1, int((w - 16 * s) / (50 * s)))
    sw = (w - 16 * s) / n
    for f in range(floors):
        sill = base - gh - f * fh - 12 * s
        if rng.random() < 0.5:
            sh.rect(x, sill + 10 * s, x + w, sill + 13 * s, shade(wall, 1.1), "cast")
        for i in range(n):
            cx = x + 8 * s + (i + 0.5) * sw
            q = rng.random()
            if q < 0.06:
                continue
            if q < 0.2 and f == 0:
                balcony(sh, cx, sill + 4 * s, s, rng, wall, mood)
            else:
                opening(sh, cx, sill, 20 * s, 36 * s, s, rng, wall, mood, arch=False, kind=rng.choice(("shutter", "shutter", "void", "cloth", "void")), soot=0.03, trim=trim)
    dx = x + w - 30 * s
    if rng.random() < shop and w > 110 * s:
        fascia = shade(rng.choice(PAINT), 0.8)
        sh.rect(x + 6 * s, base - 72 * s, dx - 22 * s, base - 60 * s, fascia, "cast")
        sh.rect(x + 6 * s, base - 72 * s, dx - 22 * s, base - 70 * s, shade(fascia, 1.4))
        vitrine(sh, x + 12 * s, dx - 28 * s, base, s, rng, mood, wall=wall)
        if rng.random() < 0.5:
            awning(sh, x + 8 * s, dx - 24 * s, base - 76 * s, s, rng, base)
        door(sh, dx, base, 26 * s, 60 * s, s, rng, wall, mood, arch=False)
    else:
        door(sh, x + w * rng.uniform(0.3, 0.7), base, 28 * s, 62 * s, s, rng, wall, mood, arch=rng.random() < 0.4)
        for cx in (x + w * 0.15, x + w * 0.86):
            if w > 120 * s:
                opening(sh, cx, base - 28 * s, 20 * s, 34 * s, s, rng, wall, mood, arch=False, kind=rng.choice(("shutter", "bars", "void")), soot=0.03, trim=trim)
    roof = rng.choice(roofs)
    stacks = []
    if rng.random() < gable:                                                                         # the gable on the street / le pignon sur rue
        gh2 = w * 0.30
        sh.poly([(x, top + 1), (x + w / 2, top - gh2), (x + w, top + 1)], wall)
        sh.poly([(x + w / 2, top - gh2), (x + w, top + 1), (x + w * 0.62, top + 1)], None, "dark", 80)
        for sx in (-1, 1):
            sh.poly([(x + w / 2, top - gh2 - 5 * s), (x + w / 2 + sx * (w / 2 + 8 * s), top + 3 * s), (x + w / 2 + sx * (w / 2 + 8 * s), top + 9 * s), (x + w / 2, top - gh2 + 3 * s)],
                    shade(roof, 0.9 if sx > 0 else 1.1), "cast")
        opening(sh, x + w / 2, top - gh2 * 0.25, 16 * s, 24 * s, s, rng, wall, mood, arch=True, kind="void", soot=0.0, trim=trim)
        rtop = top - gh2
    else:
        rh = rng.uniform(30, 46) * s
        tiles(sh, x, x + w, top - rh, top, s, rng, roof)
        for _ in range(rng.randint(1, 2)):
            stacks.append(chimney(sh, x + rng.uniform(0.1, 0.8) * w, top - rh, s, rng))
        if rng.random() < 0.4 and w > 100 * s:                                                       # a dormer / une lucarne
            lx = x + rng.uniform(0.25, 0.7) * w
            sh.rect(lx - 12 * s, top - rh * 0.8, lx + 12 * s, top - 4 * s, wall, "cast")
            sh.poly([(lx - 15 * s, top - rh * 0.8), (lx, top - rh * 0.8 - 12 * s), (lx + 15 * s, top - rh * 0.8)], shade(roof, 0.86), "cast")
            lit = rng.random() < mood["lamps"]
            sh.rect(lx - 7 * s, top - rh * 0.8 + 4 * s, lx + 7 * s, top - 8 * s, WARM if lit else INSIDE)
            if lit:
                sh.rect(lx - 7 * s, top - rh * 0.8 + 4 * s, lx + 7 * s, top - 8 * s, None, "lamp")
        rtop = top - rh
    return rtop, stacks


def fire_escape(sh, x0, x1, ys, s, drop=40):
    """Iron landings and their stairs down the front of a block. / Des paliers de fer et leurs escaliers."""
    for i, y in enumerate(ys):
        sh.rect(x0, y, x1, y + 3 * s, IRON, "cast")
        sh.rect(x0, y - 20 * s, x1, y - 18.4 * s, IRON)
        px = x0
        while px <= x1:
            sh.line([(px, y - 20 * s), (px, y)], IRON, 0.9 * s)
            px += 6 * s
        if i > 0:
            a, b = (x0 + 8 * s, ys[i - 1]), (x1 - 8 * s, y + 3 * s)
            for dy in (0, -5):
                sh.line([(a[0], a[1] + dy * s), (b[0], b[1] + dy * s)], IRON, 1.3 * s)
            for k in range(1, 8):
                kx, ky = a[0] + (b[0] - a[0]) * k / 8, a[1] + (b[1] - a[1]) * k / 8
                sh.line([(kx, ky - 5 * s), (kx, ky)], IRON, 0.9 * s)
        sh.poly([(x0, y + 4 * s), (x1, y + 4 * s), (x1 + 16 * s, y + 30 * s), (x0 + 16 * s, y + 30 * s)], None, "dark", 120)
    lx = x0 + 10 * s
    for dx in (0, 8):
        sh.line([(lx + dx * s, ys[0]), (lx + dx * s, ys[0] + drop * s)], IRON, 1.0 * s)
    for k in range(1, int(drop / 7)):
        sh.line([(lx, ys[0] + k * 7 * s), (lx + 8 * s, ys[0] + k * 7 * s)], IRON, 0.9 * s)


def water_tank(sh, x, y, s, rng):
    """A tank of staves on its legs, on a roof. / Une citerne de douves sur ses pieds, sur un toit."""
    for dx in (2, 26):
        sh.line([(x + dx * s, y), (x + dx * s, y - 22 * s)], IRON, 1.8 * s, "cast")
    sh.line([(x + 2 * s, y - 2 * s), (x + 26 * s, y - 20 * s)], IRON, 1.0 * s)
    col = shade(WOOD, rng.uniform(1.0, 1.3))
    sh.rect(x - 4 * s, y - 60 * s, x + 32 * s, y - 22 * s, col, "cast")
    sh.rect(x + 20 * s, y - 60 * s, x + 32 * s, y - 22 * s, None, "dark", 150)
    sh.rect(x + 2 * s, y - 60 * s, x + 8 * s, y - 22 * s, None, "light", 70)
    for yy in (-52, -40, -28):
        sh.line([(x - 4 * s, y + yy * s), (x + 32 * s, y + yy * s)], IRON, 1.0 * s)
    sh.poly([(x - 7 * s, y - 60 * s), (x + 14 * s, y - 76 * s), (x + 35 * s, y - 60 * s)], shade(col, 0.7), "cast")


def brick_block(sh, x, base, w, floors, s, rng, mood, shop=True, escape=None, walls=None, sign=None):
    """A block of flats of a big city: brick, a cornice, stairs of iron down its front, a shop.
    / Un immeuble de grande ville : la brique, une corniche, des escaliers de fer en façade, une boutique."""
    wall = shade(rng.choice(walls or BRICK), rng.uniform(1.0, 1.22))
    stone = (190, 182, 166)
    gh, fh = 84 * s, 60 * s
    top = base - gh - floors * fh - 16 * s
    sh.rect(x, top, x + w, base + 1, wall)
    yy = top
    while yy < base:
        sh.line([(x, yy), (x + w, yy)], shade(wall, 0.86), 0.7 * s)
        yy += 6 * s
    sh.rect(x + w - 6 * s, top, x + w, base + 1, None, "dark", 160)
    sh.poly([(x, top), (x + w * 0.5, top), (x + w * 0.2, base - gh), (x, base - gh)], None, "Light", 60)
    sh.rect(x - 4 * s, top - 9 * s, x + w + 4 * s, top + 3 * s, stone, "cast")                        # the cornice / la corniche
    sh.rect(x - 4 * s, top - 9 * s, x + w + 4 * s, top - 7 * s, shade(stone, 1.14))
    bx = x + 4 * s
    while bx < x + w - 4 * s:
        sh.rect(bx, top + 3 * s, bx + 4 * s, top + 9 * s, shade(stone, 0.8))
        bx += 14 * s
    sh.rect(x, top + 3 * s, x + w, top + 22 * s, None, "Dark", 80)
    n = max(2, int((w - 20 * s) / (46 * s)))
    sw = (w - 20 * s) / n
    for f in range(floors):
        sill = base - gh - f * fh - 12 * s
        for i in range(n):
            opening(sh, x + 10 * s + (i + 0.5) * sw, sill, 20 * s, 38 * s, s, rng, wall, mood, arch=False, kind=rng.choice(("void", "void", "cloth", "shutter", "void")),
                    soot=0.02, trim=stone)
    if (rng.random() < 0.6 if escape is None else escape) and n >= 2 and floors >= 2:
        i0 = rng.randrange(n - 1)
        fire_escape(sh, x + 10 * s + i0 * sw + 4 * s, x + 10 * s + (i0 + 2) * sw - 4 * s, [base - gh - f * fh - 6 * s for f in range(floors)], s)
    sh.rect(x - 2 * s, base - gh - 4 * s, x + w + 2 * s, base - gh + 2 * s, stone, "cast")            # over the shop
    if shop:
        dx = x + w - 30 * s
        if sign is not None and rng.random() < 0.7:
            sign(sh, x + 10 * s, base - gh + 6 * s, dx - 24 * s, base - gh + 22 * s, s, rng)
        vitrine(sh, x + 12 * s, dx - 26 * s, base, s, rng, mood, top=56, wall=wall)
        if rng.random() < 0.55:
            awning(sh, x + 8 * s, dx - 22 * s, base - 62 * s, s, rng, base)
        door(sh, dx, base, 26 * s, 60 * s, s, rng, wall, mood, arch=False)
    else:
        door(sh, x + w * 0.5, base, 30 * s, 64 * s, s, rng, wall, mood, arch=False)
        sh.rect(x + w * 0.5 - 30 * s, base - 8 * s, x + w * 0.5 + 30 * s, base + 1, stone, "cast")
    q = rng.random()
    if q < 0.4:
        water_tank(sh, x + rng.uniform(0.15, 0.6) * w, top - 9 * s, s, rng)
    elif q < 0.7:                                                                                    # the head of the stairs
        rx = x + rng.uniform(0.1, 0.6) * w
        sh.rect(rx, top - 40 * s, rx + 44 * s, top - 9 * s, shade(wall, 0.9), "cast")
        sh.rect(rx + 34 * s, top - 40 * s, rx + 44 * s, top - 9 * s, None, "dark", 150)
        sh.rect(rx + 8 * s, top - 30 * s, rx + 22 * s, top - 9 * s, INSIDE)
    return top - 9 * s


def office_tower(sh, x, base, w, h, s, rng, mood, broken=0.2, lit=0.12, frame=(104, 110, 118), glass=(48, 66, 84), cw=24, rh=28, door_=True):
    """A tower of offices, its glass lit, dark or gone. / Une tour de bureaux, ses vitres allumées, sombres ou tombées."""
    top = base - h
    sh.rect(x, top, x + w, base + 1, frame)
    sh.rect(x + w * 0.9, top, x + w, base + 1, None, "dark", 140)
    cols = max(2, int((w - 8 * s) / (cw * s)))
    pw = (w - 8 * s) / cols
    y = top + 10 * s
    while y + rh * s < base - (64 * s if door_ else 6 * s):
        for i in range(cols):
            x0, x1, y1 = x + 4 * s + i * pw + 2 * s, x + 4 * s + (i + 1) * pw - 2 * s, y + rh * s - 6 * s
            q = rng.random()
            if q < broken:
                sh.rect(x0 - 2 * s, y - 2 * s, x1 + 2 * s, y1 + 2 * s, None, "hole", 150)
                sh.rect(x0, y, x1, y1, INSIDE)
                if rng.random() < 0.6:                                                               # what is left of the glass
                    sh.poly([(x0, y1), (x0, y1 - rng.uniform(6, 16) * s), (x0 + rng.uniform(4, 12) * s, y1 - rng.uniform(2, 8) * s), (x1 - rng.uniform(2, 8) * s, y1)],
                            shade(glass, 1.3))
            elif q < broken + lit:
                sh.rect(x0, y, x1, y1, shade(WARM, rng.uniform(0.8, 1.0)))
                sh.rect(x0, y, x1, y1, None, "lamp", 120)
                if rng.random() < 0.5:
                    sh.rect(x0, y, x1, y + (y1 - y) * rng.uniform(0.2, 0.6), (214, 200, 170))
            else:
                sh.rect(x0, y, x1, y1, shade(glass, rng.uniform(0.8, 1.25)))
                if rng.random() < 0.3:
                    sh.poly([(x0, y), (x0 + (x1 - x0) * 0.6, y), (x0 + (x1 - x0) * 0.2, y1), (x0, y1)], None, "light", 44)
        y += rh * s
    if door_:
        sh.rect(x + w * 0.2, base - 54 * s, x + w * 0.8, base, INSIDE)
        sh.rect(x + w * 0.2 - 3 * s, base - 57 * s, x + w * 0.8 + 3 * s, base, None, "hole")
        sh.rect(x + w * 0.12, base - 62 * s, x + w * 0.88, base - 54 * s, shade(frame, 1.2), "cast")
    sh.rect(x - 2 * s, top - 6 * s, x + w + 2 * s, top, shade(frame, 0.8), "cast")
    return top - 6 * s


def ruin_wall(sh, x, base, w, h, s, rng, wall=None, floors=2, cut=True):
    """What is left of a house: a wall broken in steps, the sky through its windows. / Ce qui reste d'une maison :
    un mur cassé en gradins, le ciel par ses fenêtres."""
    wall = wall or rng.choice(PLASTER)
    n = max(3, int(w / (26 * s)))
    yy = base - h * rng.uniform(0.6, 1.0)
    ys = []
    for i in range(n):
        yy = min(base - 34 * s, max(base - h, yy + rng.choice((0, 0, -1, 1, 1.6)) * rng.uniform(10, 34) * s))
        ys.append(yy)
    prof = []
    for i, yv in enumerate(ys):
        prof += [(x + i * w / n, yv), (x + (i + 1) * w / n, yv)]
    sh.poly([(x, base + 1)] + prof + [(x + w, base + 1)], wall)
    top_at = lambda px: ys[max(0, min(n - 1, int((px - x) / (w / n))))]
    for i, yv in enumerate(ys):                                                                      # the broken edge, its bricks
        sh.rect(x + i * w / n, yv, x + (i + 1) * w / n, yv + 4 * s, (132, 86, 66))
        sh.rect(x + i * w / n, yv + 4 * s, x + (i + 1) * w / n, yv + 12 * s, None, "dark", 90)
    sh.rect(x + w - 8 * s, min(ys), x + w, base + 1, None, "dark", 120)
    cols = max(1, int((w - 16 * s) / (60 * s)))
    for f in range(floors):
        sill = base - 44 * s - f * 82 * s
        for i in range(cols):
            cx = x + 8 * s + (i + 0.5) * (w - 16 * s) / cols
            if top_at(cx - 12 * s) < sill - 52 * s and top_at(cx + 12 * s) < sill - 52 * s and rng.random() < 0.85:
                sh.rect(cx - 14 * s, sill - 43 * s, cx + 14 * s, sill + 3 * s, None, "hole")
                sh.rect(cx - 11 * s, sill - 40 * s, cx + 11 * s, sill, shade(wall, 0.46))
                if cut:
                    sh.rect(cx - 7 * s, sill - 36 * s, cx + 11 * s, sill, (0, 0, 0, 0))
                else:
                    sh.rect(cx - 7 * s, sill - 36 * s, cx + 11 * s, sill, INSIDE)
                if rng.random() < 0.5:
                    sh.ellipse(cx - 16 * s, sill - rng.uniform(70, 100) * s, cx + 18 * s, sill - 30 * s, None, "Dark", 170)
    for _ in range(rng.randint(1, 3)):
        bricks(sh, x + rng.uniform(0.05, 0.6) * w, base - rng.uniform(0.2, 0.6) * (base - max(ys)) - 20 * s, rng.uniform(40, 80) * s, rng.uniform(24, 40) * s, s, rng)
    for _ in range(rng.randint(2, 4)):                                                               # a beam sticking out, iron bent
        px = x + rng.uniform(0.1, 0.9) * w
        sh.line([(px, top_at(px)), (px + rng.uniform(-14, 14) * s, top_at(px) - rng.uniform(10, 26) * s)], rng.choice((IRON, WOOD)), 1.6 * s)
    sh.rect(x, base - 26 * s, x + w, base + 1, None, "Dark", 150)
    for _ in range(int(w / (26 * s))):                                                               # the heap at its foot
        rr, rx = rng.uniform(6, 18) * s, x + rng.uniform(0, w)
        sh.poly([(rx - rr, base + 1), (rx - rr * 0.5, base - rr * 0.8), (rx + rr * 0.4, base - rr), (rx + rr, base + 1)], shade(wall, rng.uniform(0.6, 0.9)), "cast")
    return wall


def gutted(sh, x, base, w, floors, s, rng, mood):
    """A house cut open: its rooms one above the other, their paper, their floors hanging. / Une maison éventrée : ses
    pièces les unes sur les autres, leurs papiers, leurs planchers qui pendent."""
    wall = rng.choice(PLASTER)
    fh = 84 * s
    rooms = max(2, int(w / (120 * s)))
    rw = w / rooms
    top = base - floors * fh
    gone = set()
    for r in range(rooms - 1, rooms - 1 - rng.randint(1, 2), -1):                                    # the corner that fell / l'angle tombé
        gone.add((floors - 1, r))
    for f in range(floors):
        for r in range(rooms):
            if (f, r) in gone:
                continue
            x0, y0 = x + r * rw, base - (f + 1) * fh
            paper = shade(mix(rng.choice(PAINT), (156, 146, 128), 0.5), 0.74)
            sh.rect(x0, y0, x0 + rw, y0 + fh, paper)
            sh.rect(x0, y0 + fh * 0.62, x0 + rw, y0 + fh, shade(paper, 0.8))                         # the dado / le soubassement
            sh.rect(x0, y0, x0 + rw, y0 + 16 * s, None, "dark", 150)
            sh.rect(x0, y0, x0 + 14 * s, y0 + fh, None, "dark", 110)
            q = rng.random()
            if q < 0.4:                                                                              # a door at the back
                dx = x0 + rw * rng.uniform(0.3, 0.6)
                sh.rect(dx, y0 + fh * 0.22, dx + 26 * s, y0 + fh - 5 * s, INSIDE)
                sh.rect(dx - 3 * s, y0 + fh * 0.22 - 3 * s, dx + 29 * s, y0 + fh - 5 * s, None, "hole")
            elif q < 0.75:                                                                           # a window, the sky through it
                dx = x0 + rw * rng.uniform(0.3, 0.6)
                sh.rect(dx - 3 * s, y0 + fh * 0.2, dx + 27 * s, y0 + fh * 0.66, shade(paper, 0.5))
                sh.rect(dx, y0 + fh * 0.2 + 3 * s, dx + 24 * s, y0 + fh * 0.66 - 3 * s, (0, 0, 0, 0))
            if rng.random() < 0.5:                                                                   # a frame left on the wall
                px, py = x0 + rw * rng.uniform(0.1, 0.8), y0 + fh * rng.uniform(0.25, 0.4)
                sh.rect(px, py, px + 14 * s, py + 11 * s, (70, 56, 44), "cast")
                sh.rect(px + 2 * s, py + 2 * s, px + 12 * s, py + 9 * s, (150, 140, 120))
            q = rng.random()
            fy = y0 + fh - 5 * s
            if q < 0.3:                                                                              # a bed / un lit
                bx = x0 + rw * 0.2
                sh.rect(bx, fy - 12 * s, bx + 50 * s, fy - 6 * s, (170, 164, 150), "cast")
                sh.rect(bx, fy - 26 * s, bx + 4 * s, fy, (70, 56, 44), "cast")
                sh.rect(bx + 48 * s, fy - 16 * s, bx + 52 * s, fy, (70, 56, 44))
            elif q < 0.55:                                                                           # a table
                bx = x0 + rw * 0.3
                sh.rect(bx, fy - 20 * s, bx + 36 * s, fy - 17 * s, (96, 74, 54), "cast")
                for px in (bx + 3 * s, bx + 31 * s):
                    sh.rect(px, fy - 17 * s, px + 2 * s, fy, (80, 62, 46))
            elif q < 0.7:                                                                            # a stair to the next floor
                for k in range(8):
                    sh.rect(x0 + rw * 0.2 + k * 9 * s, fy - (k + 1) * (fh - 5 * s) / 8, x0 + rw * 0.2 + (k + 1) * 9 * s + 2 * s, fy - k * (fh - 5 * s) / 8, shade(WOOD, 1.0 + k * 0.04), "cast")
            if rng.random() < mood["lamps"] * 0.5:
                lantern(sh, x0 + rw * rng.uniform(0.3, 0.7), y0 + 16 * s, s, 60)
    kept_n = rooms - len(gone)                                                                       # rooms left on the top floor
    for f in range(floors + 1):                                                                      # the floors, their broken ends
        y = base - f * fh
        x1 = x + w
        if f == floors:
            x1 = x + kept_n * rw + rng.uniform(4, 16) * s
        elif f == floors - 1 and f > 0:
            x1 = x + min(rooms, kept_n + 0.6) * rw
        sh.rect(x - 4 * s, y - 5 * s, x1, y + 3 * s, shade(WOOD, 0.9), "cast")
        sh.rect(x - 4 * s, y - 5 * s, x1, y - 3.6 * s, shade(WOOD, 1.4))
        if x1 < x + w:
            for _ in range(3):
                sh.line([(x1, y - rng.uniform(0, 4) * s), (x1 + rng.uniform(10, 26) * s, y + rng.uniform(2, 18) * s)], WOOD, 1.8 * s)
    for r in range(rooms + 1):                                                                       # the walls between the rooms
        px = x + r * rw
        ytop = top if r <= kept_n else top + fh + rng.uniform(0, 24) * s
        sh.rect(px - 5 * s, ytop, px + 5 * s, base + 1, wall, "cast")
        sh.rect(px + 2 * s, ytop, px + 5 * s, base + 1, None, "dark", 130)
    rafter = top - rw * 0.5                                                                          # what is left of the roof
    kept = [r for r in range(rooms) if (floors - 1, r) not in gone]
    if kept:
        xa, xb = x - 8 * s, x + (max(kept) + 1) * rw + 6 * s
        mid = (xa + x + w + 8 * s) / 2
        ridge_at = lambda px: top - (top - rafter) * (1 - abs(px - mid) / (mid - xa))
        tiles_x1 = min(xb, mid + (xb - mid) * 0.6)
        sh.poly([(xa, top + 2 * s), (mid if xb > mid else xb, ridge_at(min(mid, xb))), (tiles_x1, ridge_at(tiles_x1)), (tiles_x1 - 10 * s, top + 2 * s)], rng.choice(TILE), "cast")
        px = xa + 20 * s
        while px < x + w:                                                                            # bare rafters where the tiles went
            sh.line([(px, top), (px + (mid - px) * 0.08, ridge_at(px))], shade(WOOD, 0.8), 1.6 * s)
            px += 22 * s
        sh.line([(xa, top), (mid, rafter), (x + w + 8 * s, top)], shade(WOOD, 0.9), 2.4 * s)
    sh.rect(x, base - 22 * s, x + w, base + 1, None, "Dark", 150)
    for _ in range(int(w / (22 * s))):
        rr, rx = rng.uniform(6, 20) * s, x + rng.uniform(0.3, 1.1) * w
        sh.poly([(rx - rr, base + 1), (rx - rr * 0.5, base - rr * 0.8), (rx + rr * 0.4, base - rr), (rx + rr, base + 1)], shade(wall, rng.uniform(0.6, 0.9)), "cast")


def stone_bridge(sh, x0, x1, deck, base, s, rng, mood, cols=ASHLAR, span=170, lit=True, parapet=16):
    """A bridge of stone on its arches, lamps along it. / Un pont de pierre sur ses arches, des lampes tout du long."""
    n = max(1, int(round((x1 - x0) / (span * s))))
    sp = (x1 - x0) / n
    masonry(sh, x0, deck, x1, base + 1, s, rng, cols)
    pier = 34 * s
    for i in range(n):
        ax0, ax1 = x0 + i * sp + pier / 2, x0 + (i + 1) * sp - pier / 2
        aw = ax1 - ax0
        atop = deck + 22 * s
        ah = min(aw * 0.5, base - atop - 8 * s)
        ring = shade(cols[2], 1.1)
        sh.ellipse(ax0 - 7 * s, atop - 7 * s, ax1 + 7 * s, atop + 2 * ah + 7 * s, ring)             # the stones of the arch / les claveaux
        sh.rect(ax0 - 7 * s, atop + ah, ax1 + 7 * s, base + 1, ring)
        k = 0
        while k < 15:
            a = math.pi * (1 + k / 14)
            sh.line([(ax0 + aw / 2 + math.cos(a) * (aw / 2), atop + ah + math.sin(a) * ah), (ax0 + aw / 2 + math.cos(a) * (aw / 2 + 7 * s), atop + ah + math.sin(a) * (ah + 7 * s))],
                    shade(ring, 0.6), 0.9 * s)
            k += 1
        deep = shade(cols[0], 0.40)
        sh.ellipse(ax0, atop, ax1, atop + 2 * ah, deep)                                               # the vault in the shade / la voûte à l'ombre
        sh.rect(ax0, atop + ah, ax1, base + 1, deep)
        sh.ellipse(ax0 + 9 * s, atop + 6 * s, ax1, atop + 2 * ah, (0, 0, 0, 0))                       # and the day through it
        sh.rect(ax0 + 9 * s, atop + ah, ax1, base + 1, (0, 0, 0, 0))
        if lit:
            lantern(sh, ax0 + 5 * s, atop + ah + 6 * s, s, 60)
    for i in range(n + 1):                                                                           # the piers and their cutwaters
        px = x0 + i * sp
        sh.poly([(px - pier * 0.5, base - 60 * s), (px, base - 76 * s), (px + pier * 0.5, base - 60 * s), (px + pier * 0.5, base + 1), (px - pier * 0.5, base + 1)], cols[1], "cast")
        sh.poly([(px, base - 76 * s), (px + pier * 0.5, base - 60 * s), (px + pier * 0.5, base + 1), (px, base + 1)], None, "dark", 120)
        sh.rect(px - pier * 0.5, base - 14 * s, px + pier * 0.5, base + 1, None, "Dark", 170)
    sh.rect(x0 - 6 * s, deck, x1 + 6 * s, deck + 6 * s, shade(cols[2], 1.08), "cast")                 # the string course
    sh.rect(x0 - 4 * s, deck - parapet * s, x1 + 4 * s, deck, cols[2])
    sh.rect(x0 - 6 * s, deck - parapet * s - 3 * s, x1 + 6 * s, deck - parapet * s, shade(cols[2], 1.14), "cast")
    sh.rect(x0, deck + 6 * s, x1, deck + 22 * s, None, "Dark", 90)
    for i in range(n + 1):
        px = x0 + i * sp
        lamp_post(sh, px, deck - parapet * s - 3 * s, 40, s, arm=0, pool=70)
    return sp


def lamp_post(sh, x, base, h, s, arm=16, pool=90, col=(52, 50, 54), lit=True):
    """A street lamp and its pool of light. / Un réverbère et sa flaque de lumière."""
    sh.line([(x, base), (x, base - h * s)], col, 2.4 * s, "cast")
    sh.rect(x - 3 * s, base - 8 * s, x + 3 * s, base, col)
    hx, hy = x + arm * s, base - h * s - (5 * s if arm else 0)
    if arm:
        sh.line([(x, base - h * s + 4 * s), (x + arm * 0.4 * s, base - h * s - 5 * s), (hx, hy)], col, 1.6 * s)
    sh.rect(hx - 4 * s, hy - 2 * s, hx + 4 * s, hy + 1 * s, col)
    if lit:
        sh.ellipse(hx - 3 * s, hy, hx + 3 * s, hy + 6 * s, (255, 236, 180))
        sh.ellipse(hx - 6 * s, hy - 3 * s, hx + 6 * s, hy + 9 * s, None, "lamp")
        sh.ellipse(hx - pool * s, hy - pool * 0.5 * s, hx + pool * s, hy + pool * 1.5 * s, None, "pool", 230)
        sh.lamps.append((hx, hy + 3 * s))


def car(sh, x, base, s, rng, col=None, L=100, taxi=False):
    """A car parked along the kerb. / Une voiture garée le long du trottoir."""
    col = (190, 150, 56) if taxi else (col or rng.choice(CARS))
    L *= s
    y = base - 5 * s
    sh.poly([(x, y - 6 * s), (x + 2 * s, y - 20 * s), (x + L * 0.24, y - 23 * s), (x + L * 0.34, y - 37 * s), (x + L * 0.66, y - 37 * s), (x + L * 0.80, y - 23 * s), (x + L - 2 * s, y - 19 * s),
             (x + L, y - 6 * s)], col, "cast")
    sh.poly([(x + L * 0.28, y - 23 * s), (x + L * 0.36, y - 34 * s), (x + L * 0.64, y - 34 * s), (x + L * 0.75, y - 23 * s)], (34, 44, 52))
    sh.rect(x + L * 0.495, y - 35 * s, x + L * 0.515, y - 23 * s, col)
    sh.poly([(x + L * 0.30, y - 24 * s), (x + L * 0.37, y - 33 * s), (x + L * 0.44, y - 33 * s), (x + L * 0.38, y - 24 * s)], None, "light", 70)
    sh.rect(x + 2 * s, y - 21 * s, x + L - 2 * s, y - 18 * s, None, "light", 80)
    sh.rect(x, y - 12 * s, x + L, y - 6 * s, None, "dark", 120)
    sh.rect(x - 2 * s, y - 9 * s, x + 6 * s, y - 6 * s, (150, 150, 146))
    sh.rect(x + L - 6 * s, y - 9 * s, x + L + 2 * s, y - 6 * s, (150, 150, 146))
    if taxi:
        sh.rect(x + L * 0.46, y - 41 * s, x + L * 0.54, y - 37 * s, (236, 226, 180))
    for k in (0.2, 0.78):
        cx = x + L * k
        sh.ellipse(cx - 10 * s, y - 14 * s, cx + 10 * s, y + 6 * s, (22, 22, 24), "cast")
        sh.ellipse(cx - 5 * s, y - 9 * s, cx + 5 * s, y + 1 * s, (110, 110, 108))
    sh.rect(x + 4 * s, y + 2 * s, x + L - 4 * s, y + 6 * s, None, "Dark", 200)
    return L


def billboard(sh, x, base, w, h, s, rng, lit=True, sign=None):
    """A hoarding on its legs of iron, a picture of nothing on it. / Un panneau sur ses pieds de fer."""
    ph = w * 0.42
    for dx in (0.2, 0.8):
        sh.line([(x + w * dx, base), (x + w * dx, base - h)], IRON, 3 * s, "cast")
    sh.line([(x + w * 0.2, base - h * 0.2), (x + w * 0.8, base - h + ph)], IRON, 1.4 * s)
    sh.line([(x + w * 0.8, base - h * 0.2), (x + w * 0.2, base - h + ph)], IRON, 1.4 * s)
    y0, y1 = base - h, base - h + ph
    sh.rect(x - 3 * s, y0 - 3 * s, x + w + 3 * s, y1 + 3 * s, (44, 40, 40), "cast")
    a, b, c = rng.sample(((176, 150, 96), (70, 104, 110), (150, 70, 56), (200, 190, 166), (60, 70, 96), (110, 124, 84)), 3)
    sh.rect(x, y0, x + w, y1, a)
    sh.poly([(x, y1), (x + w * rng.uniform(0.3, 0.6), y0), (x + w, y0), (x + w, y1)], b)
    sh.ellipse(x + w * 0.12, y0 + ph * 0.2, x + w * 0.12 + ph * 0.6, y0 + ph * 0.8, c)
    for i in range(3):
        sh.rect(x + w * 0.56, y0 + ph * (0.24 + i * 0.2), x + w * rng.uniform(0.74, 0.92), y0 + ph * (0.24 + i * 0.2) + 4 * s, shade(a, 1.2))
    for _ in range(3):                                                                               # the paper peels / le papier se décolle
        px = x + rng.uniform(0, 0.8) * w
        sh.poly([(px, y0 + rng.uniform(0, 0.6) * ph), (px + rng.uniform(10, 30) * s, y0 + rng.uniform(0, 0.6) * ph), (px + rng.uniform(4, 20) * s, y1)], None, "Dark", 70)
    if lit:
        for k in (0.2, 0.5, 0.8):
            sh.line([(x + w * k, y0 - 3 * s), (x + w * k, y0 - 12 * s), (x + w * k + 6 * s, y0 - 12 * s)], IRON, 1.0 * s)
        sh.rect(x, y0, x + w, y1, None, "pool", 200)
        sh.lamps.append((x + w * 0.5, y0 - 10 * s))


def guard_rail(sh, x0, x1, y, s, rng, broken=0.15, col=(150, 152, 150)):
    x = x0
    while x < x1:
        xb = min(x1, x + 34 * s)
        sh.rect(x, y - 14 * s, x + 3 * s, y, shade(col, 0.6), "cast")
        if rng.random() < broken:
            sh.line([(x, y - 11 * s), (x + 20 * s, y + rng.uniform(-2, 8) * s)], col, 3 * s)
        else:
            sh.rect(x, y - 14 * s, xb, y - 8 * s, col, "cast")
            sh.rect(x, y - 11.6 * s, xb, y - 10.4 * s, shade(col, 0.6))
        x += 34 * s


def iron_fence(sh, x0, x1, base, h, s, rng, posts=110, col=(40, 40, 44), stone=ASHLAR):
    """Railings between posts of stone. / Une grille entre des piliers de pierre."""
    sh.rect(x0, base - 12 * s, x1, base + 1, stone[1], "cast")
    sh.rect(x0, base - 12 * s, x1, base - 10 * s, shade(stone[1], 1.16))
    x = x0
    while x < x1:
        if rng.random() > 0.06:
            sh.line([(x, base - 12 * s), (x + rng.uniform(-1, 1) * s, base - h * s)], col, 1.3 * s)
            sh.poly([(x - 2 * s, base - h * s), (x, base - h * s - 6 * s), (x + 2 * s, base - h * s)], col)
        x += 7 * s
    for yy in (base - h * s + 6 * s, base - 20 * s):
        sh.line([(x0, yy), (x1, yy)], col, 1.4 * s)
    x = x0
    while x <= x1:
        sh.rect(x - 8 * s, base - h * s - 8 * s, x + 8 * s, base + 1, stone[0], "cast")
        sh.rect(x + 3 * s, base - h * s - 8 * s, x + 8 * s, base + 1, None, "dark", 130)
        sh.rect(x - 10 * s, base - h * s - 12 * s, x + 10 * s, base - h * s - 8 * s, stone[2], "cast")
        sh.ellipse(x - 5 * s, base - h * s - 22 * s, x + 5 * s, base - h * s - 12 * s, stone[2])
        x += posts * s


def station_hall(sh, x, base, w, h, s, rng, mood, cols=ASHLAR):
    """The hall of a station: tall bays of glass lit from inside, a clock without figures, a roof of iron behind.
    / Le hall d'une gare : de hautes baies vitrées éclairées du dedans, une horloge sans chiffres, un toit de fer."""
    wh = h * 0.70
    sh.d.chord([(x + w * 0.04) * SS, (base - h) * SS, (x + w * 0.96) * SS, (base - wh + (h - wh)) * SS], 180, 360, fill=(66, 72, 80))   # the shed behind
    for k in range(1, 12):
        a = math.pi * (1 + k / 12)
        sh.line([(x + w * 0.5, base - wh), (x + w * 0.5 + math.cos(a) * w * 0.46, base - wh + math.sin(a) * (h - wh))], (44, 48, 54), 1.2 * s)
    sh.md["light"].chord([x + w * 0.06, base - h, x + w * 0.5, base - wh + (h - wh)], 180, 360, fill=60)
    masonry(sh, x, base - wh, x + w, base + 1, s, rng, cols, bw=52, bh=20)
    sh.rect(x + w - 8 * s, base - wh, x + w, base + 1, None, "dark", 140)
    sh.rect(x - 6 * s, base - wh - 10 * s, x + w + 6 * s, base - wh, shade(cols[2], 1.1), "cast")
    sh.rect(x - 6 * s, base - wh - 10 * s, x + w + 6 * s, base - wh - 8 * s, shade(cols[2], 1.24))
    sh.rect(x, base - wh, x + w, base - wh + 20 * s, None, "Dark", 90)
    bays = max(3, int(w / (120 * s)))
    bw = w / bays
    for i in range(bays):
        cx = x + (i + 0.5) * bw
        gw, gh = bw * 0.56, wh * 0.74
        y0 = base - 20 * s - gh
        sh.rect(cx - gw / 2 - 4 * s, y0, cx + gw / 2 + 4 * s, base - 16 * s, None, "hole")
        sh.ellipse(cx - gw / 2 - 5 * s, y0 - 5 * s, cx + gw / 2 + 5 * s, y0 + gw + 5 * s, shade(cols[2], 1.12))
        sh.rect(cx - gw / 2 - 5 * s, y0 + gw / 2, cx + gw / 2 + 5 * s, base - 16 * s, shade(cols[2], 1.12))
        glass = shade(WARM, rng.uniform(0.86, 1.0))
        sh.ellipse(cx - gw / 2, y0, cx + gw / 2, y0 + gw, glass)
        sh.rect(cx - gw / 2, y0 + gw / 2, cx + gw / 2, base - 20 * s, glass)
        sh.ellipse(cx - gw / 2, y0, cx + gw / 2, y0 + gw, None, "lamp", 110)
        sh.rect(cx - gw / 2, y0 + gw / 2, cx + gw / 2, base - 20 * s, None, "lamp", 110)
        sh.ellipse(cx - gw, y0 - 30 * s, cx + gw, base + 50 * s, None, "pool", 220)
        for k in range(1, 4):                                                                        # the iron of the glass / les fers du vitrage
            sh.rect(cx - gw / 2 + k * gw / 4 - 0.8 * s, y0 + gw / 2, cx - gw / 2 + k * gw / 4 + 0.8 * s, base - 20 * s, (60, 52, 46))
        yy = y0 + gw / 2
        while yy < base - 24 * s:
            sh.rect(cx - gw / 2, yy, cx + gw / 2, yy + 1.6 * s, (60, 52, 46))
            yy += 22 * s
        for k in range(1, 6):
            a = math.pi * (1 + k / 6)
            sh.line([(cx, y0 + gw / 2), (cx + math.cos(a) * gw / 2, y0 + gw / 2 + math.sin(a) * gw / 2)], (60, 52, 46), 1.2 * s)
        if i in (0, bays - 1) or rng.random() < 0.4:
            sh.rect(cx - gw / 2, base - 60 * s, cx + gw / 2, base - 20 * s, (40, 34, 32))             # doors under the glass
            sh.rect(cx - gw / 2 - 8 * s, base - 66 * s, cx + gw / 2 + 8 * s, base - 60 * s, (70, 62, 58), "cast")
        sh.lamps.append((cx, y0 + gw * 0.7))
        if i < bays - 1:                                                                             # a pilaster between two bays
            px = x + (i + 1) * bw
            sh.rect(px - 8 * s, base - wh, px + 8 * s, base + 1, shade(cols[2], 1.04), "cast")
            sh.rect(px + 3 * s, base - wh, px + 8 * s, base + 1, None, "dark", 110)
    cx = x + w / 2                                                                                   # the clock / l'horloge
    sh.rect(cx - 34 * s, base - wh - 50 * s, cx + 34 * s, base - wh - 10 * s, cols[2], "cast")
    sh.poly([(cx - 40 * s, base - wh - 50 * s), (cx, base - wh - 70 * s), (cx + 40 * s, base - wh - 50 * s)], shade(cols[2], 1.08), "cast")
    sh.ellipse(cx - 15 * s, base - wh - 46 * s, cx + 15 * s, base - wh - 16 * s, (50, 44, 40))
    sh.ellipse(cx - 12.5 * s, base - wh - 43.5 * s, cx + 12.5 * s, base - wh - 18.5 * s, (240, 228, 190))
    sh.ellipse(cx - 12.5 * s, base - wh - 43.5 * s, cx + 12.5 * s, base - wh - 18.5 * s, None, "lamp", 150)
    sh.line([(cx, base - wh - 31 * s), (cx + 5 * s, base - wh - 38 * s)], (40, 34, 32), 1.4 * s)
    sh.line([(cx, base - wh - 31 * s), (cx - 7 * s, base - wh - 27 * s)], (40, 34, 32), 1.2 * s)
    sh.rect(x, base - 16 * s, x + w, base + 1, cols[1], "cast")
    sh.rect(x, base - 16 * s, x + w, base - 14 * s, shade(cols[1], 1.2))


def fort(sh, x0, x1, base, h, s, rng, cols=ASHLAR, breach=1, towers=1, moss=None):
    """An old fort of stone, its walls worn down and breached. / Un vieux fort de pierre, ses murs usés et ouverts."""
    top = base - h
    masonry(sh, x0, top, x1, base + 1, s, rng, cols, bw=50, bh=22, vary=0.7)
    x = x0
    while x < x1 - 14 * s:                                                                           # the merlons that are left
        if rng.random() < 0.45:
            sh.rect(x, top - 16 * s, x + 18 * s, top + 1, shade(cols[rng.randrange(len(cols))], 1.0), "cast")
            sh.rect(x + 12 * s, top - 16 * s, x + 18 * s, top + 1, None, "dark", 120)
        x += 34 * s
    sh.rect(x0, top, x1, top + 4 * s, shade(cols[2], 1.12))
    sh.rect(x0, top + 4 * s, x1, top + 20 * s, None, "Dark", 80)
    x = x0 + rng.uniform(0, 80) * s
    while x < x1 - 120 * s:                                                                          # where the top has come down, in steps
        w = rng.uniform(70, 170) * s
        n = max(3, int(w / (22 * s)))
        d, pts = 0.0, [(x, top - 20 * s)]
        for i in range(n):
            d = max(0.0, min(h * 0.5, d + rng.choice((1, 1, 0.5, -0.6)) * rng.uniform(8, 26) * s)) if i < n - 1 else 0.0
            pts += [(x + i * w / n, top + d), (x + (i + 1) * w / n, top + d)]
        pts.append((x + w, top - 20 * s))
        sh.poly(pts, (0, 0, 0, 0))
        for a_, b_ in zip(pts[1:-1], pts[2:-1]):
            sh.line([a_, b_], shade(cols[0], 0.56), 2.4 * s)
        x += w + rng.uniform(80, 260) * s
    for _ in range(breach):                                                                          # a breach / une brèche
        bx, bw = rng.uniform(x0 + 60 * s, x1 - 160 * s), rng.uniform(70, 130) * s
        pts = [(bx, top - 18 * s)]
        n = 7
        for i in range(n + 1):
            k = i / n
            pts.append((bx + bw * k + rng.uniform(-6, 6) * s, top + h * (0.2 + 0.6 * math.sin(math.pi * k)) + rng.uniform(-8, 8) * s))
        pts.append((bx + bw, top - 18 * s))
        sh.poly(pts, (0, 0, 0, 0))
        for i in range(1, len(pts) - 2):
            sh.line([pts[i], pts[i + 1]], shade(cols[0], 0.5), 3 * s)
        for _ in range(8):
            rr, rx = rng.uniform(8, 20) * s, bx + rng.uniform(-0.2, 1.2) * bw
            sh.poly([(rx - rr, base + 1), (rx - rr * 0.6, base - rr * 0.8), (rx + rr * 0.5, base - rr), (rx + rr, base + 1)], shade(rng.choice(cols), rng.uniform(0.7, 1.0)), "cast")
    x = x0 + 40 * s
    while x < x1 - 30 * s:                                                                           # slits / des meurtrières
        if rng.random() < 0.6:
            sh.rect(x - 3 * s, top + h * 0.40, x + 3 * s, top + h * 0.40 + 26 * s, (20, 20, 22))
            sh.rect(x - 5 * s, top + h * 0.40 - 2 * s, x + 5 * s, top + h * 0.40 + 28 * s, None, "hole", 160)
        x += rng.uniform(50, 90) * s
    for i in range(towers):                                                                          # a round tower / une tour ronde
        tx, tw_, th = x0 + (x1 - x0) * (i + rng.uniform(0.3, 0.7)) / towers, rng.uniform(110, 140) * s, h * rng.uniform(1.3, 1.6)
        masonry(sh, tx, base - th, tx + tw_, base + 1, s, rng, cols, bw=34, bh=22, vary=0.7)
        sh.rect(tx, base - th, tx + tw_, base + 1, None, "cast")
        sh.rect(tx + tw_ * 0.60, base - th, tx + tw_, base + 1, None, "dark", 150)
        sh.rect(tx + tw_ * 0.84, base - th, tx + tw_, base + 1, None, "dark", 120)
        sh.rect(tx + tw_ * 0.10, base - th, tx + tw_ * 0.28, base + 1, None, "light", 80)
        n = 6
        d, pts = 0.0, [(tx - 2 * s, base - th - 24 * s)]
        for k in range(n):                                                                           # its crown broken
            d = max(0.0, d + rng.choice((1, 0, -1, 1)) * rng.uniform(6, 22) * s)
            pts += [(tx + k * tw_ / n, base - th + d), (tx + (k + 1) * tw_ / n + 1, base - th + d)]
        pts.append((tx + tw_ + 2 * s, base - th - 24 * s))
        sh.poly(pts, (0, 0, 0, 0))
        for yy in (0.34, 0.62):
            sh.rect(tx + tw_ * 0.42, base - th * yy, tx + tw_ * 0.42 + 7 * s, base - th * yy + 26 * s, (20, 20, 22))
    if moss is not None:
        for _ in range(int((x1 - x0) / (60 * s))):
            mx = rng.uniform(x0, x1 - 40 * s)
            sh.poly([(mx, top), (mx + rng.uniform(20, 50) * s, top), (mx + rng.uniform(6, 30) * s, top + rng.uniform(16, 50) * s)], rng.choice(moss))
    for _ in range(int((x1 - x0) / (90 * s))):                                                       # what the rain left on the stone
        mx = rng.uniform(x0, x1)
        sh.poly([(mx, top + 4 * s), (mx + rng.uniform(8, 20) * s, top + 4 * s), (mx + rng.uniform(0, 12) * s, top + rng.uniform(40, 120) * s)], None, "Dark", 100)
    sh.rect(x0, base - 26 * s, x1, base + 1, None, "Dark", 140)


def mansion(sh, x, base, w, h, s, rng, mood, wall=(172, 166, 156), ivy=True):
    """The front of a great house: columns, tall windows, a roof of slate. / La façade d'une grande demeure."""
    wh = h * 0.70
    top = base - wh
    stone = (206, 200, 186)
    slate = rng.choice(SLATE)
    rh = h - wh
    sh.poly([(x - 4 * s, top), (x + 12 * s, top - rh * 0.8), (x + w - 12 * s, top - rh * 0.8), (x + w + 4 * s, top)], slate, "cast")   # the mansard
    yy = top - rh * 0.8 + 5 * s
    while yy < top:
        sh.line([(x, yy), (x + w, yy)], shade(slate, 0.8), 0.7 * s)
        yy += 5 * s
    sh.poly([(x + 12 * s, top - rh * 0.8), (x + w - 12 * s, top - rh * 0.8), (x + w - 12 * s, top - rh * 0.5), (x + 12 * s, top - rh * 0.5)], None, "light", 44)
    sh.rect(x, top, x + w, base + 1, wall)
    sh.rect(x + w - 8 * s, top, x + w, base + 1, None, "dark", 150)
    n = max(4, int(w / (70 * s)))
    sw = w / n
    for i in range(n):                                                                               # dormers, chimneys
        cx = x + (i + 0.5) * sw
        if abs(cx - (x + w / 2)) > w * 0.2:
            sh.rect(cx - 11 * s, top - rh * 0.62, cx + 11 * s, top - 3 * s, stone, "cast")
            sh.ellipse(cx - 13 * s, top - rh * 0.62 - 10 * s, cx + 13 * s, top - rh * 0.62 + 10 * s, shade(slate, 0.86))
            lit = rng.random() < mood["lamps"] * 0.6
            sh.rect(cx - 6 * s, top - rh * 0.56, cx + 6 * s, top - 7 * s, WARM if lit else INSIDE)
            if lit:
                sh.rect(cx - 6 * s, top - rh * 0.56, cx + 6 * s, top - 7 * s, None, "lamp")
                sh.lamps.append((cx, top - rh * 0.3))
    for k in (0.12, 0.88):
        chimney(sh, x + w * k, top - rh * 0.8, s, rng, h=30, col=wall)
    sh.rect(x - 5 * s, top - 6 * s, x + w + 5 * s, top + 4 * s, stone, "cast")
    sh.rect(x, top + 4 * s, x + w, top + 20 * s, None, "Dark", 90)
    f1 = base - wh * 0.50
    sh.rect(x - 2 * s, f1 - 5 * s, x + w + 2 * s, f1, stone, "cast")
    for i in range(n):
        cx = x + (i + 0.5) * sw
        if abs(cx - (x + w / 2)) < 20 * s:
            continue
        opening(sh, cx, f1 - 18 * s, 22 * s, 44 * s, s, rng, wall, mood, arch=False, kind=rng.choice(("void", "void", "cloth", "shutter")), soot=0.0, trim=stone)
        opening(sh, cx, base - 30 * s, 24 * s, 56 * s, s, rng, wall, mood, arch=True, kind=rng.choice(("void", "void", "cloth")), soot=0.0, trim=stone)
    cx, pw = x + w / 2, w * 0.24                                                                     # the porch / le porche
    sh.rect(cx - pw / 2, top - 4 * s, cx + pw / 2, base + 1, shade(wall, 1.06))
    sh.poly([(cx - pw / 2 - 8 * s, top - 4 * s), (cx, top - 4 * s - pw * 0.24), (cx + pw / 2 + 8 * s, top - 4 * s)], stone, "cast")
    sh.poly([(cx - pw / 2 + 6 * s, top - 8 * s), (cx, top - pw * 0.19), (cx + pw / 2 - 6 * s, top - 8 * s)], shade(wall, 0.86))
    sh.rect(cx - pw / 2 - 6 * s, top - 4 * s, cx + pw / 2 + 6 * s, top + 6 * s, stone, "cast")
    door(sh, cx, base - 14 * s, 34 * s, 76 * s, s, rng, wall, dict(mood, lamps=0.0), arch=True)
    opening(sh, cx, f1 - 14 * s, 26 * s, 50 * s, s, rng, wall, dict(mood, lamps=1.0), arch=True, kind="void", soot=0.0, trim=stone)
    for k in (-0.42, -0.2, 0.2, 0.42):                                                               # the columns
        px = cx + pw * k
        sh.rect(px - 6 * s, top + 6 * s, px + 6 * s, base - 14 * s, stone, "cast")
        sh.rect(px + 1.5 * s, top + 6 * s, px + 6 * s, base - 14 * s, None, "dark", 120)
        sh.rect(px - 8 * s, top + 6 * s, px + 8 * s, top + 11 * s, stone)
        sh.rect(px - 8 * s, base - 20 * s, px + 8 * s, base - 14 * s, stone)
    for k in range(3):                                                                               # the steps
        sh.rect(cx - pw / 2 - (10 + k * 10) * s, base - 14 * s + k * 5 * s, cx + pw / 2 + (10 + k * 10) * s, base - 9 * s + k * 5 * s, shade(stone, 0.96 - k * 0.05), "cast")
    for sx in (-1, 1):
        lantern(sh, cx + sx * (pw / 2 + 2 * s), base - 62 * s, s, 70)
    sh.rect(x, base - 12 * s, x + w, base + 1, shade(wall, 0.8))
    sh.rect(x, base - 24 * s, x + w, base + 1, None, "Dark", 120)
    if ivy:                                                                                          # ivy up a corner / du lierre
        ix = x + rng.choice((0.04, 0.9)) * w
        for k in range(7):
            leaves(sh, ix + rng.uniform(-10, 24) * s, base - wh * k / 7 - 10 * s, 26 * s, 22 * s, s, rng, DEEP, tone=0.8)
    return top - rh * 0.8


def skyline(tw, h, s, rng, mood, depth, y, f, lit=0.25, ruined=0.0, col=(70, 78, 96), wmin=40, wmax=120, hmin=0.3, hmax=0.95, stage="far", blur=0.9, gap=(0, 30),
            glow=WARM, tex=0.5):
    """A city far away: towers one against the other, some of their windows lit. / Une ville au loin."""
    sh = Sheet(tw, h, s)
    x = 0.0
    while x < tw - 30 * s:
        w, bh = rng.uniform(wmin, wmax) * s, h * rng.uniform(hmin, hmax)
        c = shade(col, rng.uniform(0.8, 1.15))
        top = h - bh
        ruin = rng.random() < ruined
        if ruin:
            n = max(3, int(w / (14 * s)))
            yy, prof = top, []
            for i in range(n):
                yy = max(top, min(h - 30 * s, yy + rng.choice((0, 0, 1, -1)) * rng.uniform(8, 30) * s))
                prof += [(x + i * w / n, yy), (x + (i + 1) * w / n, yy)]
            sh.poly([(x, h)] + prof + [(x + w, h)], c)
        else:
            sh.rect(x, top, x + w, h, c)
            if rng.random() < 0.4 and w > 60 * s:                                                    # a set-back, a mast
                sh.rect(x + w * 0.2, top - bh * 0.12, x + w * 0.8, top, shade(c, 0.94))
                if rng.random() < 0.5:
                    sh.line([(x + w * 0.5, top - bh * 0.12), (x + w * 0.5, top - bh * 0.12 - 30 * s)], shade(c, 0.7), 1.2 * s)
        sh.rect(x + w * 0.8, top, x + w, h, None, "dark", 120)
        wy = top + 10 * s + (30 * s if ruin else 0)
        while wy < h - 12 * s:
            wx = x + 5 * s
            while wx < x + w - 7 * s:
                q = rng.random()
                if q < lit * (0.3 if ruin else 1.0):
                    sh.rect(wx, wy, wx + 3.6 * s, wy + 5.4 * s, glow)
                    sh.rect(wx - 1, wy - 1, wx + 3.6 * s + 1, wy + 5.4 * s + 1, None, "lamp", 150)
                elif q < 0.6:
                    sh.rect(wx, wy, wx + 3.6 * s, wy + 5.4 * s, shade(c, 0.74))
                wx += 9 * s
            wy += 12 * s
        x += w + rng.uniform(*gap) * s
    return {"img": sh.finish(rng, mood, depth=depth, blur=blur, tex=tex), "y": y, "f": f, "stage": stage}
