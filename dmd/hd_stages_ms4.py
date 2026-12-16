"""The places of Metal Slug 4, one per mission, in the real look of dmd/hd_real.py and the light of the
cinema. Our own drawings, nothing comes from a game."""
import math

from .hd_real import crate, drum, LIGHTS, MOODS, mountains, rivets, shade, Sheet, some
from .hd_places import (bare, begin, cliff, close, crest, DEEP, front, grading, haze_band, heaven, light, puff, rock,
                        sea, SNOW, snowcap, t_bags, t_bush, t_crates, t_drums, t_logs, t_rocks, tree)
from .hd_places_b import (ASHLAR, billboard, brick_block, car, euro_house, guard_rail, iron_fence, lamp_post, mansion,
                          masonry, ruin_wall, skyline, stone_bridge)
from .hd_places_c import container, crane, lattice, RUST, sheeting, ship, stack, viaduct

from . import hd_bg
from .hd_bg import vgrad
from . import hd_stages_ms2 as M2

# ---------------------------------------------------------------------------- mission 1, a street of a big city / une rue de grande ville
light("ms4_city", "dore", sky=[(0.0, (40, 70, 130)), (0.3, (100, 130, 176)), (0.52, (190, 180, 170)), (0.66, (246, 206, 140)), (0.78, (230, 170, 120)), (1.0, (130, 100, 90))],
      sun=(0.22, 0.60), glare=(180, 120, 50), haze=(196, 170, 150), wall=(0.70, 0.62, 0.58), lamps=0.3, cast=(50, 14), clouds=((255, 226, 180), (130, 126, 150), 0.8))


def hydrant(sh, x, gy, s, rng):
    col = (150, 50, 40)
    sh.rect(x, gy - 22 * s, x + 12 * s, gy + 6 * s, col, "cast")
    sh.ellipse(x - 1 * s, gy - 28 * s, x + 13 * s, gy - 16 * s, col)
    sh.rect(x - 4 * s, gy - 14 * s, x + 16 * s, gy - 8 * s, shade(col, 0.8))
    sh.rect(x + 7 * s, gy - 22 * s, x + 12 * s, gy + 6 * s, None, "dark", 120)
    return 14 * s


def dustbin(sh, x, gy, s, rng):
    for i in range(rng.randint(1, 2)):
        bx = x + i * 26 * s
        sh.rect(bx, gy - 30 * s, bx + 22 * s, gy + 6 * s, (120, 126, 126), "cast")
        sh.rect(bx + 14 * s, gy - 30 * s, bx + 22 * s, gy + 6 * s, None, "dark", 130)
        sh.rect(bx - 2 * s, gy - 34 * s, bx + 24 * s, gy - 29 * s, (140, 146, 146))
        for k in range(1, 5):
            sh.line([(bx + k * 4.4 * s, gy - 28 * s), (bx + k * 4.4 * s, gy + 4 * s)], (96, 102, 102), 0.8 * s)
    return 50 * s


def city_street(W, H, s, seed=241):
    """Mission 1. A street of a big city late in the day: blocks of brick, their stairs of iron and their awnings, cars
    along the kerb, then a road carried over the town with its hoardings. / Une rue de grande ville en fin de journée :
    des immeubles de brique, leurs escaliers de fer et leurs auvents, des voitures le long du trottoir, puis une voie
    portée au-dessus de la ville avec ses panneaux."""
    mood = MOODS["ms4_city"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.72)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=134, stretch=2.8, glare=1500)
    layers.append(skyline(tw, int(360 * s), s, rng, mood, 0.56, H - int(60 * s) - int(360 * s), 0.10, lit=0.06, col=(112, 118, 136), wmin=60, wmax=150, hmin=0.35, hmax=1.0,
                          stage="sky", blur=1.2))
    layers.append(skyline(tw, int(280 * s), s, rng, mood, 0.36, H - int(64 * s) - int(280 * s), 0.16, lit=0.10, col=(120, 104, 100), wmin=70, wmax=170, hmin=0.3, hmax=0.9))

    h = int(450 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    e0 = tw * 0.60                                                   # where the road overhead begins / le début de la voie
    x = 8 * s
    roofs = []
    while x < e0 - 150 * s:
        w = min(e0 - x - 10 * s, rng.uniform(210, 310) * s)
        top = brick_block(sh, x, base, w, rng.choice((3, 4, 4)), s, rng, mood, sign=M2.board)
        roofs.append((x, w, top))
        x += w - 2 * s
    bx, bw, btop = max(roofs, key=lambda r_: r_[2])                  # on the lowest roof / sur le toit le plus bas
    billboard(sh, bx + bw * 0.2, btop, 170 * s, 118 * s, s, rng)
    deck = base - 214 * s
    lowwall = base - 46 * s                                          # under the road: a wall, a fence of wire
    sh.rect(e0 + 20 * s, lowwall, tw, base + 1, (128, 126, 120), "cast")
    sh.rect(e0 + 20 * s, lowwall, tw, lowwall + 3 * s, (158, 156, 148))
    px = e0 + 20 * s
    while px < tw:
        sh.line([(px, lowwall), (px, lowwall - 54 * s)], (60, 62, 64), 1.6 * s)
        px += 40 * s
    for k in range(0, 54, 6):
        sh.line([(e0 + 20 * s, lowwall - k * s), (tw, lowwall - k * s)], (84, 88, 90), 0.5 * s)
    px = e0 + 20 * s
    while px < tw:
        sh.line([(px, lowwall), (px + 0.1, lowwall - 54 * s)], (84, 88, 90), 0.5 * s)
        px += 6 * s
    viaduct(sh, e0, tw + 20 * s, deck, base, s, rng, mood, span=250)
    guard_rail(sh, e0, tw, deck - 12 * s, s, rng, broken=0.05)
    billboard(sh, e0 + 150 * s, deck - 12 * s, 190 * s, 150 * s, s, rng)
    billboard(sh, e0 + 620 * s, deck - 12 * s, 160 * s, 130 * s, s, rng)
    M2.truck(sh, e0 + 380 * s, deck - 12 * s, s, rng)
    sh.rect(0, base - 26 * s, tw, base + 1, (84, 84, 90))            # the road in front of them / la chaussée
    sh.rect(0, base - 26 * s, tw, base - 22 * s, (150, 148, 142))
    x = 40 * s
    while x < tw - 130 * s:                                          # along the kerb / le long du trottoir
        if rng.random() < 0.7:
            x += car(sh, x, base - 18 * s, s, rng, taxi=rng.random() < 0.25)
        x += rng.uniform(40, 220) * s
    px = 130 * s
    while px < tw - 40 * s:
        lamp_post(sh, px, base, 150, s, arm=18, pool=110, lit=rng.random() < mood["lamps"] + 0.3)
        px += rng.uniform(330, 420) * s
    layers.append({"img": sh.finish(rng, mood, depth=0.03, tex=0.8, foot=0.0), "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS)})
    layers.append(front(tw, H, s, rng, mood, (104, 102, 104), (hydrant, dustbin, t_crates, dustbin), lip=(160, 156, 148), gap=(200, 460), bands=(0.62,), tex=0.9, bump=0.5))
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "heli", "plane_color": (60, 60, 70), "dust": mood["dust"], "window": (255, 180, 96),
           "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 2, a walled town and its harbour / une ville fortifiée et son port
light("ms4_gold", "dore", sun=(0.30, 0.44), lamps=0.3)
GOLDSEA = ((255, 226, 150), (240, 180, 110), (120, 96, 90), (170, 130, 100))


def walled_port(W, H, s, seed=242):
    """Mission 2. A town of tiled roofs at the end of the day, a long wall of defence on its arches, then a harbour:
    cranes, boxes of iron, gantries eaten by rust. / Une ville aux toits de tuiles en fin de journée, une longue muraille
    sur ses arcades, puis un port : des grues, des caisses de fer, des portiques mangés de rouille."""
    mood = MOODS["ms4_gold"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.68)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=132, stretch=2.6, glare=1400)
    layers.append(sea(tw, H - hz, s, rng, mood, (150, 130, 110), GOLDSEA, hz, sunx=sun[0], depth=0.2))
    from .hd_stages_ms1 import roofs_far
    far = roofs_far(tw, int(300 * s), s, rng, mood, H - int(64 * s) - int(300 * s), depth=0.36, towers=2)
    layers.append(far)

    h = int(450 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    blinks = []
    a0, a1 = tw * 0.27, tw * 0.60                                    # the wall on its arches / la muraille
    x = 8 * s
    while x < a0 - 120 * s:
        w = min(a0 - x - 4 * s, rng.uniform(170, 260) * s)
        euro_house(sh, x, base, w, rng.choice((2, 3)), s, rng, mood, shop=0.5)
        x += w - 2 * s
    deck = base - 230 * s
    stone_bridge(sh, a0, a1, deck, base, s, rng, mood, cols=((176, 150, 116), (160, 136, 104), (190, 164, 128), (150, 126, 98)), span=160, lit=False, parapet=20)
    px = a0
    while px < a1 - 10 * s:                                          # its merlons / ses merlons
        if rng.random() > 0.15:
            sh.rect(px, deck - 40 * s, px + 20 * s, deck - 22 * s, (176, 150, 116), "cast")
            sh.rect(px + 14 * s, deck - 40 * s, px + 20 * s, deck - 22 * s, None, "dark", 120)
        px += 36 * s
    for tx in (a0 - 10 * s, a1 - 70 * s):                            # a tower at each end
        masonry(sh, tx, deck - 90 * s, tx + 80 * s, base + 1, s, rng, ((176, 150, 116), (160, 136, 104), (190, 164, 128), (150, 126, 98)), bw=36, bh=20)
        sh.rect(tx, deck - 90 * s, tx + 80 * s, base, None, "cast")
        sh.rect(tx + 56 * s, deck - 90 * s, tx + 80 * s, base + 1, None, "dark", 140)
        sh.poly([(tx - 8 * s, deck - 90 * s), (tx + 40 * s, deck - 150 * s), (tx + 88 * s, deck - 90 * s)], (150, 84, 62), "cast")
        sh.poly([(tx + 40 * s, deck - 150 * s), (tx + 88 * s, deck - 90 * s), (tx + 50 * s, deck - 90 * s)], None, "dark", 130)
        sh.rect(tx + 34 * s, deck - 60 * s, tx + 46 * s, deck - 30 * s, (24, 20, 22))
    q0 = a1 + 30 * s                                                 # the harbour / le port
    x = q0
    tips = []
    for to in (1, -1):
        cx = x + (150 if to > 0 else 330) * s
        tips.append(crane(sh, cx, base, rng.uniform(360, 400) * s, s, rng, to=to, blinks=blinks))
        x += 440 * s
    stack(sh, q0 + 230 * s, base, s, rng, cols=2, rows=3, w=104, h=42)
    stack(sh, q0 + 700 * s, base, s, rng, cols=1, rows=2, w=104, h=42)
    gx = tw - 250 * s                                                # a gantry eaten by rust / un portique rouillé
    for px in (gx, gx + 180 * s):
        lattice(sh, (px, base), (px, base - 250 * s), s, RUST[0], width=14, w=2.2)
    lattice(sh, (gx - 40 * s, base - 250 * s), (gx + 230 * s, base - 250 * s), s, RUST[2], width=16, w=2.4)
    sh.line([(gx + 90 * s, base - 242 * s), (gx + 90 * s, base - 150 * s)], (40, 38, 40), 1.0 * s)
    sh.rect(gx + 82 * s, base - 150 * s, gx + 98 * s, base - 138 * s, (50, 48, 48), "cast")
    for px in (q0 + 40 * s, q0 + 560 * s):
        lamp_post(sh, px, base, 140, s, arm=18, pool=110, lit=False)
    layers.append({"img": sh.finish(rng, mood, depth=0.03, tex=0.9, foot=0.15), "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS),
                   "blinks": blinks})
    layers.append(front(tw, H, s, rng, mood, (150, 136, 116), (t_crates, t_drums, t_bags(), t_crates), lip=(176, 160, 136), gap=(160, 400), tex=0.9, bump=0.5))
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "bomber", "plane_color": (70, 64, 66), "dust": mood["dust"], "window": (255, 170, 80),
           "blink": (255, 60, 40), "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 3, the high snow / la haute neige
light("ms4_peaks", "neige", sky=[(0.0, (24, 56, 120)), (0.4, (70, 120, 186)), (0.7, (150, 186, 220)), (0.86, (220, 220, 214)), (1.0, (170, 190, 214))], sun=(0.2, 0.46),
      glare=(110, 110, 100), haze=(176, 196, 224), wall=(0.80, 0.84, 0.96), shadow=(92, 118, 180), rim=(255, 250, 236), lamps=0.0, cast=(50, 16), sunc=(255, 250, 236),
      clouds=((250, 250, 250), (150, 170, 200), 0.7), grade=grading(120, 1.2, (0.97, 0), (1.0, 1), (1.05, 4)))
ICE = ((120, 150, 190), (100, 130, 176), (140, 170, 204), (88, 116, 164))


def ice_cave(sh, x, base, w, h, s, rng):
    """The mouth of a cave in the ice. / La bouche d'une grotte dans la glace."""
    pts = [(x, base)]
    n = 9
    for i in range(n + 1):
        k = i / n
        pts.append((x + w * k, base - h * (0.2 + 0.8 * math.sin(math.pi * k) ** 0.7) + rng.uniform(-8, 8) * s))
    pts.append((x + w, base))
    sh.poly(pts, None, "hole")
    sh.poly(pts, ICE[3])
    inner = [(x + w * 0.5 + (px - x - w * 0.5) * 0.8, base - (base - py) * 0.84) for px, py in pts]
    sh.poly(inner, (20, 34, 66))
    inner2 = [(x + w * 0.52 + (px - x - w * 0.5) * 0.5, base - (base - py) * 0.6) for px, py in pts]
    sh.poly(inner2, (8, 14, 34))
    for px, py in pts[2:-2]:                                                                         # icicles / des glaçons
        for _ in range(2):
            ix = px + rng.uniform(-14, 14) * s
            sh.poly([(ix - 3 * s, py + 2 * s), (ix + 3 * s, py + 2 * s), (ix + rng.uniform(-2, 2) * s, py + rng.uniform(16, 44) * s)], (214, 232, 250))
    for i in range(2):
        crate(sh, x + w * 0.34 + i * 40 * s, base, 34 * s, 26 * s, s, (104, 90, 76))


def snow_peaks(W, H, s, seed=243, rise=230):
    """Mission 3. The high mountain in a clear cold day, and the ground is not flat: it climbs to the right (rise > 0) or
    runs down to the right (rise < 0). Sharp peaks, shoulders of snow that all lean the same way, a long slope with its
    stakes and its rope, bare trees, and a great wall of ice with the mouth of a cave. The wall stands where the plane
    loops, so the slope never has to come back down in sight.
    / La haute montagne par un jour clair et froid, et le sol n'est pas plat : il monte vers la droite (rise > 0) ou
    descend vers la droite (rise < 0). Des pics, des épaules de neige qui penchent toutes du même côté, une longue pente
    avec ses piquets et sa corde, des arbres nus, et une grande paroi de glace avec l'entrée d'une grotte. La paroi se
    tient là où le plan boucle, ainsi la pente n'a jamais à redescendre sous les yeux."""
    import random as _random
    mood = MOODS["ms4_peaks"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.72)
    way = 1 if rise >= 0 else -1
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=150, stretch=3.4, glare=1100, disc=(255, 252, 240))
    layers.append(snowcap(mountains(tw, int(360 * s), rng, s, mood, (130, 146, 180), 0.50, int(-10 * s), 0.05, rough=1.7), s, (240, 244, 252), 0.95, 130))
    layers.append(snowcap(mountains(tw, int(280 * s), rng, s, mood, (110, 124, 160), 0.28, int(90 * s), 0.10, rough=1.3), s, (236, 242, 252), 0.95, 90))

    h = int(270 * s)                                                 # shoulders of snow behind, all leaning the same way
    sh = Sheet(tw, h, s)
    base = h - 1
    fn = hd_bg.periodic(tw, rng, 5, 10 * s)
    per = tw / 2.0

    def saw(x):                                                      # a long gentle side, a short steep one / un long versant doux, un court versant raide
        t = ((x * way) % per) / per
        return t / 0.84 if t < 0.84 else (1 - t) / 0.16
    top = lambda x: base - 50 * s - 150 * s * saw(x) + fn(x)
    xs = list(range(0, tw + 1, 6))
    sh.poly([(0, h)] + [(x, top(x)) for x in xs] + [(tw, h)], SNOW)
    step = int(24 * s)
    for x in range(0, tw, step):
        d = top(x + step) - top(x)
        if abs(d) > 20 * s:                                          # the steep side, in the shade / le versant raide, à l'ombre
            sh.poly([(x, top(x)), (x + step, top(x + step)), (x + step + way * 60 * s, h), (x + way * 60 * s, h)], None, "Dark", 110)
            sh.poly([(x, top(x)), (x + step, top(x + step)), (x + step, top(x + step) + 40 * s), (x, top(x) + 40 * s)], ICE[2])
    for k in range(3):                                               # the creases of the snow run with the slope / les plis de la neige suivent la pente
        for x in range(0, tw, int(120 * s)):
            x0 = x + rng.uniform(0, 60) * s
            L = rng.uniform(60, 150) * s
            y0 = top(x0) + (24 + k * 30) * s
            sh.line([(x0, y0), (x0 + L, y0 - way * L * 0.11)], shade(SNOW, 0.86), 1.2 * s)
    for _ in range(12):
        px = rng.uniform(0, tw)
        rock(sh, px, top(px) + rng.uniform(30, 90) * s, rng.uniform(40, 120) * s, rng.uniform(20, 50) * s, s, rng, rng.choice(ICE), SNOW, n=5)
    layers.append({"img": sh.finish(rng, mood, depth=0.24, blur=0.7, tex=0.3, bump_k=0.1), "y": H - int(70 * s) - h, "f": 0.16, "stage": "far"})

    h = int(440 * s)                                                 # the slope itself / la pente elle-même
    sh = Sheet(tw, h, s)
    base = h - 1
    R = abs(rise) * s
    m = 300 * s                                                      # half the wall of ice that stands on the loop / la demi-paroi posée sur la boucle
    lo = base - 46 * s
    fn = hd_bg.periodic(tw, rng, 5, 8 * s)

    def gy(x):
        k = min(1.0, max(0.0, (x - m * 0.4) / (tw - m * 0.8)))
        if way < 0:
            k = 1 - k
        return lo - R * k + fn(x)
    a0, a1 = m * 0.4, tw - m * 0.4                                   # the slope runs behind the wall at both ends / la pente passe derrière la paroi
    xs = list(range(0, tw + 1, 8))
    sh.poly([(0, h)] + [(x, gy(x)) for x in xs] + [(tw, h)], SNOW)
    sh.poly([(x, gy(x)) for x in xs] + [(x, gy(x) + 12 * s) for x in xs[::-1]], None, "Light", 90)
    for k in range(4):                                               # creases that run with the slope / des plis qui suivent la pente
        x = a0 + rng.uniform(0, 80) * s
        while x < a1 - 160 * s:
            L = rng.uniform(70, 170) * s
            y0 = gy(x) + (26 + k * 34) * s + rng.uniform(-6, 6) * s
            if y0 < base:
                sh.line([(x, y0), (x + L, y0 + (gy(x + L) - gy(x)))], shade(SNOW, 0.84), 1.3 * s)
                sh.poly([(x, y0), (x + L, y0 + (gy(x + L) - gy(x))), (x + L * 0.6, y0 + (gy(x + L) - gy(x)) * 0.6 + 14 * s)], None, "dark", 46)
            x += L + rng.uniform(40, 160) * s
    x = a0 + 120 * s
    kinds = ["bare", "rock", "logs", "bare", "bare", "rock", "bare", "crates", "rock", "bare", "bare", "rock", "bare", "bare"]
    i = 0
    while x < a1 - 130 * s:                                          # what stands on the slope / ce qui se tient sur la pente
        kind = kinds[i % len(kinds)]
        if kind == "bare":
            bare(sh, x, gy(x) + 5 * s, rng.uniform(150, 250) * s, s, rng, (64, 56, 60), SNOW)
            w = rng.uniform(50, 110) * s
        elif kind == "rock":
            w = rng.uniform(110, 200) * s
            rock(sh, x, max(gy(x), gy(x + w)) + 12 * s, w, rng.uniform(60, 120) * s, s, rng, rng.choice(ICE), SNOW)
        elif kind == "logs":
            w = t_logs(SNOW)(sh, x, max(gy(x), gy(x + 80 * s)) + 4 * s, s, rng)
        else:
            w = 80 * s
            yy = max(gy(x), gy(x + w)) + 8 * s
            crate(sh, x, yy, 40 * s, 32 * s, s, (120, 100, 78))
            crate(sh, x + 44 * s, yy, 30 * s, 24 * s, s, (132, 110, 84))
            sh.rect(x, yy - 34 * s, x + 76 * s, yy, None, "cast", 220)
            sh.rect(x - 2 * s, yy - 36 * s, x + 42 * s, yy - 31 * s, SNOW)
        x += w + rng.uniform(70, 170) * s
        i += 1
    px = a0 + 30 * s
    while px < a1 - 80 * s:                                          # stakes and a rope all the way up / des piquets et une corde tout du long
        sh.line([(px, gy(px) + 6 * s), (px, gy(px) - 28 * s)], (90, 70, 56), 2.8 * s, "cast")
        sh.rect(px - 3 * s, gy(px) - 31 * s, px + 3 * s, gy(px) - 27 * s, SNOW)
        nx = px + 74 * s
        if nx < a1 - 80 * s:
            sh.line([(px, gy(px) - 23 * s), ((px + nx) / 2, (gy(px) + gy(nx)) / 2 - 15 * s), (nx, gy(nx) - 23 * s)], (70, 60, 50), 1.0 * s)
        px = nx
    for _ in range(int(tw / (60 * s))):
        qx = rng.uniform(a0, a1)
        sh.ellipse(qx - rng.uniform(30, 90) * s, gy(qx) - 4 * s, qx + rng.uniform(30, 90) * s, gy(qx) + 16 * s, None, "light", 80)
    for cx in (0, tw):                                               # the same wall drawn at both ends, so that it joins / la même paroi aux deux bouts
        sub = _random.Random(seed * 7 + 1)
        ctop = crest(cx - m, cx + m, h * 1.3, base, None, m * 0.8, m * 0.8, 0.5, rng=sub, step=46 * s)
        cliff(sh, cx - m, cx + m, ctop, base, s, sub, ICE[1], cap=SNOW, capk=1.8)
        ice_cave(sh, cx + way * 60 * s - 80 * s, lo + 12 * s, 160 * s, 140 * s, s, _random.Random(seed * 7 + 2))
        for sx in (-1, 1):                                           # a drift against its foot / une congère contre son pied
            sh.ellipse(cx + sx * m * 0.78 - 110 * s, base - 44 * s, cx + sx * m * 0.78 + 110 * s, base + 30 * s, SNOW)
    layers.append({"img": sh.finish(rng, mood, depth=0.02, tex=0.4, bump_k=0.14), "y": H - h - int(30 * s), "f": 0.38, "stage": "mid"})
    layers.append(front(tw, H, s, rng, mood, SNOW, (t_rocks(ICE, SNOW), t_logs(SNOW), t_rocks(ICE, SNOW)), h=96, bands=(0.62, 0.82), gap=(220, 520), tex=0.3, bump=0.16, stones=False))
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "snow": True, "plane": "heli", "plane_color": (70, 80, 100), "window": (255, 200, 130), "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


def snow_peaks_down(W, H, s, seed=243):
    """The same mountain, the ground running down to the right. / La même montagne, le sol qui descend vers la droite."""
    return snow_peaks(W, H, s, seed, rise=-230)


# ---------------------------------------------------------------------------- mission 4, a great house under the moon / une grande demeure sous la lune
light("ms4_moon", "neige", sky=[(0.0, (6, 10, 28)), (0.4, (16, 26, 58)), (0.75, (40, 54, 92)), (1.0, (54, 62, 96))], sun=(0.26, 0.2), glare=(0, 0, 0), haze=(44, 56, 90),
      wall=(0.36, 0.40, 0.56), rim=(130, 156, 214), lamps=0.45, shadow=(70, 80, 126), sunc=(190, 206, 250), lampc=(255, 226, 180), pool_r=34, pool_k=1.8,
      clouds=((130, 146, 180), (30, 38, 64), 0.8), grade=grading(108, 1.22, (0.95, 0), (0.99, 1), (1.08, 6)))


def gravestone(sh, x, base, s, rng):
    col = shade(rng.choice(ASHLAR), rng.uniform(0.8, 1.0))
    q = rng.random()
    w = rng.uniform(22, 32) * s
    lean = rng.uniform(-4, 4) * s
    if q < 0.5:                                                                                      # a slab with a round head
        hgt = rng.uniform(36, 56) * s
        sh.poly([(x, base), (x + lean, base - hgt + w / 2), (x + w + lean, base - hgt + w / 2), (x + w, base)], col, "cast")
        sh.ellipse(x + lean, base - hgt, x + w + lean, base - hgt + w, col, "cast")
    elif q < 0.8:                                                                                    # a needle of stone
        hgt = rng.uniform(70, 110) * s
        sh.poly([(x, base), (x + w * 0.2, base - hgt), (x + w * 0.5, base - hgt - 12 * s), (x + w * 0.8, base - hgt), (x + w, base)], col, "cast")
        sh.rect(x - 4 * s, base - 14 * s, x + w + 4 * s, base, shade(col, 0.9), "cast")
    else:                                                                                            # an urn on a block
        hgt = 40 * s
        sh.rect(x, base - hgt, x + w, base, col, "cast")
        sh.rect(x - 3 * s, base - hgt - 4 * s, x + w + 3 * s, base - hgt, shade(col, 1.1), "cast")
        sh.ellipse(x + w * 0.2, base - hgt - 24 * s, x + w * 0.8, base - hgt - 4 * s, col, "cast")
    sh.rect(x + w * 0.6, base - hgt, x + w, base, None, "dark", 110)
    return w


def manor_night(W, H, s, seed=244):
    """Mission 4. A night of full moon: a park of old stones behind its railings, lamps, a flight of steps, then the
    front of a great house with some windows lit, a town in ruins beyond. / Une nuit de pleine lune : un parc de
    vieilles pierres derrière sa grille, des réverbères, un escalier, puis la façade d'une grande demeure aux fenêtres
    éclairées, une ville en ruine au-delà."""
    mood = MOODS["ms4_moon"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.72)
    sky, sun, layers, twinkle = heaven(W, H, s, tw, rng, mood, cover=136, stretch=3.0, stars=170, moon=(0.26, 0.21, 40, 0))
    layers.append(skyline(tw, int(260 * s), s, rng, mood, 0.34, H - int(70 * s) - int(260 * s), 0.16, lit=0.04, ruined=0.6, col=(74, 80, 104), wmin=60, wmax=160, hmin=0.3, hmax=0.9))

    h = int(450 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    m0 = tw * 0.44                                                   # where the house stands / la demeure
    fn = hd_bg.periodic(tw, rng, 3, 8 * s)
    back = base - 60 * s
    sh.poly([(0, base + 1)] + [(x, back + fn(x)) for x in range(0, int(m0), 10)] + [(m0, base + 1)], (70, 84, 66))
    for px in (60 * s, 300 * s, 520 * s, 760 * s, 940 * s):          # the trees of the park / les arbres du parc
        if rng.random() < 0.5:
            bare(sh, px, back + fn(px) + 6 * s, rng.uniform(230, 320) * s, s, rng, (40, 38, 46))
        else:
            tree(sh, px, back + fn(px) + 6 * s, rng.uniform(260, 340) * s, s, rng, DEEP, spread=1.2, low=0.42)
    x = 40 * s
    while x < m0 - 60 * s:
        x += gravestone(sh, x, back + fn(x) + 8 * s + rng.uniform(0, 30) * s, s, rng) + rng.uniform(30, 110) * s
    iron_fence(sh, 0, m0 - 150 * s, base, 96, s, rng, posts=190)
    sx = m0 - 150 * s                                                # the flight of steps / l'escalier
    for k in range(6):
        sh.rect(sx + k * 16 * s, base - (k + 1) * 9 * s, m0 + 10 * s, base - k * 9 * s, shade(ASHLAR[2], 0.96 - k * 0.03), "cast")
    sh.rect(sx + 96 * s, base - 54 * s, tw - 250 * s, base + 1, ASHLAR[1])
    sh.rect(sx + 96 * s, base - 54 * s, tw - 250 * s, base - 50 * s, shade(ASHLAR[2], 1.16))
    mansion(sh, m0 + 30 * s, base - 54 * s, 900 * s, 370 * s, s, rng, mood)
    px = m0 + 10 * s
    while px < tw - 270 * s:                                         # the balusters of the terrace
        sh.rect(px, base - 80 * s, px + 5 * s, base - 54 * s, ASHLAR[2])
        px += 12 * s
    sh.rect(m0 + 6 * s, base - 84 * s, tw - 262 * s, base - 79 * s, shade(ASHLAR[2], 1.1), "cast")
    ruin_wall(sh, tw - 236 * s, base, 220 * s, 250 * s, s, rng, floors=2)
    for px in (190 * s, 570 * s, m0 - 180 * s, tw - 250 * s):
        lamp_post(sh, px, base, 120, s, arm=0, pool=110)
    img = sh.finish(rng, mood, depth=0.03, tex=0.8)
    haze_band(img, int(base - 110 * s), int(base - 10 * s), (110, 130, 180), 0.26)
    layers.append({"img": img, "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS)})

    def bench(sh, x, gy, s, rng):
        sh.rect(x, gy - 16 * s, x + 70 * s, gy - 12 * s, (70, 60, 52), "cast")
        sh.rect(x, gy - 34 * s, x + 70 * s, gy - 22 * s, (70, 60, 52), "cast")
        for px in (x + 6 * s, x + 60 * s):
            sh.rect(px, gy - 34 * s, px + 4 * s, gy + 6 * s, (36, 36, 40))
        return 70 * s
    layers.append(front(tw, H, s, rng, mood, (100, 100, 108), (bench, t_bush(DEEP), t_rocks(ASHLAR)), lip=(140, 140, 146), pools=5, gap=(240, 520), tex=0.8, bump=0.5))
    amb = {"stars": twinkle, "horizon": hz, "sun": sun, "explosions": True, "mist": (110, 130, 180), "fireflies": True, "plane": "heli", "plane_color": (30, 34, 52),
           "window": (255, 190, 110), "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 5, a ship alongside / un navire à quai
light("ms4_quay", "cine", sky=[(0.0, (20, 40, 90)), (0.3, (50, 90, 150)), (0.55, (140, 160, 180)), (0.67, (240, 190, 130)), (0.73, (250, 160, 100)), (1.0, (90, 80, 100))],
      sun=(0.20, 0.665), glare=(150, 90, 40), haze=(130, 120, 130), wall=(0.54, 0.52, 0.60), lamps=0.6, clouds=((255, 200, 150), (80, 90, 130), 0.7))


def cargo_quay(W, H, s, seed=245):
    """Mission 5. A quay in the evening: a dark shed full of iron boxes, their stacks outside under a crane, then the
    long flank of a ship made fast, her gangway, the open sea beyond. / Un quai le soir : un hangar sombre plein de
    caisses de fer, leurs piles dehors sous une grue, puis le long flanc d'un navire amarré, sa passerelle, la pleine mer
    au-delà."""
    mood = MOODS["ms4_quay"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.66)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=146, stretch=3.4, glare=1400)
    layers.append(sea(tw, H - hz, s, rng, mood, (70, 80, 110), ((255, 196, 130), (190, 140, 120), (30, 40, 70), (60, 76, 110)), hz, sunx=sun[0], depth=0.2))

    h = int(150 * s)                                                 # a mole and its light far out / une digue et son feu
    sh = Sheet(tw, h, s)
    base = h - 1
    far_blinks = []
    sh.rect(0, base - 16 * s, tw * 0.5, base + 1, (90, 92, 100))
    x = 0.0
    while x < tw * 0.5:
        sh.poly([(x, base - 16 * s), (x + 10 * s, base - 26 * s), (x + 24 * s, base - 16 * s)], (80, 82, 90))
        x += rng.uniform(16, 40) * s
    lx = tw * 0.5 - 30 * s
    sh.poly([(lx - 9 * s, base - 16 * s), (lx - 5 * s, base - 96 * s), (lx + 5 * s, base - 96 * s), (lx + 9 * s, base - 16 * s)], (200, 196, 186))
    sh.rect(lx - 7 * s, base - 60 * s, lx + 7 * s, base - 46 * s, (150, 60, 50))
    sh.rect(lx - 8 * s, base - 108 * s, lx + 8 * s, base - 96 * s, (40, 40, 44))
    far_blinks.append((lx, base - 102 * s))
    layers.append({"img": sh.finish(rng, mood, depth=0.46, blur=0.8, tex=0.4), "y": hz - h + int(22 * s), "f": 0.10, "stage": "far", "blinks": far_blinks})

    h = int(450 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    blinks = []
    s0 = tw * 0.44                                                   # where the ship lies / le navire
    deck = ship(sh, s0, base - 6 * s, tw - s0 - 20 * s, s, rng, mood, blinks=blinks)
    gx0, gx1 = s0 + (tw - s0) * 0.30, s0 + (tw - s0) * 0.30 - 190 * s   # the gangway / la passerelle
    sh.poly([(gx0, deck), (gx0 + 16 * s, deck), (gx1 + 16 * s, base), (gx1, base)], (150, 150, 144), "cast")
    sh.line([(gx0, deck - 22 * s), (gx1, base - 22 * s)], (200, 196, 180), 1.4 * s)
    for k in range(9):
        px, py = gx0 + (gx1 - gx0) * k / 8, deck + (base - deck) * k / 8
        sh.line([(px, py), (px, py - 22 * s)], (200, 196, 180), 1.0 * s)
    for k in (0.12, 0.62, 0.9):                                      # her lines to the quay / ses amarres
        ax = s0 + (tw - s0) * k
        sh.line([(ax, deck + 20 * s), (ax - 70 * s, base - 4 * s)], (90, 80, 66), 1.4 * s)
    wx, ww, wh = 10 * s, 520 * s, 230 * s                            # the shed / le hangar
    sheeting(sh, wx, base - wh, wx + ww, base + 1, s, rng, ((96, 104, 108), (84, 94, 100), (108, 112, 110), (90, 84, 80)), pw=34)
    sh.poly([(wx - 12 * s, base - wh), (wx + ww * 0.5, base - wh - 60 * s), (wx + ww + 12 * s, base - wh)], (70, 74, 80), "cast")
    sh.poly([(wx + ww * 0.5, base - wh - 60 * s), (wx + ww + 12 * s, base - wh), (wx + ww * 0.6, base - wh)], None, "dark", 120)
    sh.rect(wx + ww - 12 * s, base - wh, wx + ww, base + 1, None, "dark", 150)
    dx0, dx1 = wx + 120 * s, wx + 400 * s
    sh.rect(dx0 - 4 * s, base - 170 * s, dx1 + 4 * s, base, None, "hole")
    sh.rect(dx0, base - 166 * s, dx1, base + 1, (18, 20, 24))
    for cx_, cy_, col in ((dx0 + 16 * s, base, None), (dx0 + 16 * s, base - 46 * s, None), (dx0 + 140 * s, base, None)):
        container(sh, cx_, cy_, s, rng, w=118, h=46)
    sh.rect(dx0, base - 166 * s, dx0 + 96 * s, base + 1, (84, 90, 96), "cast")   # one door slid half over
    for k in range(1, 8):
        sh.line([(dx0 + k * 12 * s, base - 166 * s), (dx0 + k * 12 * s, base)], (60, 66, 72), 0.9 * s)
    sh.rect(dx0 - 10 * s, base - 176 * s, dx1 + 10 * s, base - 166 * s, (60, 64, 70), "cast")
    M2.cage_lamp(sh, (dx0 + dx1) / 2 + 40 * s, base - 150 * s, s, 110)
    lamp_post(sh, wx + ww + 40 * s, base, 150, s, arm=18, pool=120)
    x = wx + ww + 90 * s
    crane(sh, x + 150 * s, base, 390 * s, s, rng, to=1, blinks=blinks)
    stack(sh, x + 30 * s, base, s, rng, cols=1, rows=3, w=110, h=44)
    stack(sh, x + 250 * s, base, s, rng, cols=2, rows=3, w=110, h=44)
    lamp_post(sh, s0 - 40 * s, base, 150, s, arm=-18, pool=120)
    layers.append({"img": sh.finish(rng, mood, depth=0.03, tex=0.9), "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS), "blinks": blinks})

    def bollard(sh, x, gy, s, rng):
        sh.rect(x, gy - 20 * s, x + 16 * s, gy + 6 * s, (50, 48, 52), "cast")
        sh.rect(x - 4 * s, gy - 24 * s, x + 20 * s, gy - 18 * s, (50, 48, 52))
        sh.line([(x + 8 * s, gy - 10 * s), (x + 90 * s, gy + 14 * s)], (90, 80, 66), 2 * s)
        return 90 * s
    layers.append(front(tw, H, s, rng, mood, (112, 110, 114), (bollard, t_drums, t_crates, bollard), lip=(146, 142, 140), pools=6, gap=(170, 400), tex=0.9, bump=0.5))
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "heli", "plane_color": (44, 48, 66), "window": (255, 180, 96), "blink": (255, 60, 40),
           "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- the last mission, inside a base / la dernière mission, dans une base
light("ms4_base", "tunnel", sky=[(0.0, (10, 8, 16)), (1.0, (22, 18, 30))], haze=(30, 24, 40), wall=(0.30, 0.26, 0.36), lampc=(226, 232, 255), lampglow=(150, 220, 255),
      dust=(200, 210, 255), grade=grading(108, 1.22, (0.98, 2), (0.95, 0), (1.04, 6)))
MAUVE = ((116, 104, 136), (104, 94, 124), (126, 114, 146), (96, 88, 116))
TEAL = ((70, 112, 114), (62, 100, 104), (80, 122, 122), (56, 92, 98))


def turbine(sh, x, y, r, s, rng):
    """The round housing of a machine in the wall. / Le carter rond d'une machine dans le mur."""
    sh.ellipse(x - r - 6 * s, y - r - 6 * s, x + r + 6 * s, y + r + 6 * s, None, "hole")
    sh.ellipse(x - r, y - r, x + r, y + r, (64, 70, 80))
    sh.ellipse(x - r * 0.86, y - r * 0.86, x + r * 0.86, y + r * 0.86, (90, 100, 112))
    sh.ellipse(x - r * 0.86, y - r * 0.86, x + r * 0.4, y + r * 0.4, None, "light", 60)
    for k in range(12):
        a = math.tau * k / 12
        sh.line([(x + math.cos(a) * r * 0.3, y + math.sin(a) * r * 0.3), (x + math.cos(a + 0.5) * r * 0.82, y + math.sin(a + 0.5) * r * 0.82)], (50, 56, 66), 3 * s)
        sh.ellipse(x + math.cos(a) * r * 0.93 - 2 * s, y + math.sin(a) * r * 0.93 - 2 * s, x + math.cos(a) * r * 0.93 + 2 * s, y + math.sin(a) * r * 0.93 + 2 * s, (40, 44, 52))
    sh.ellipse(x - r * 0.3, y - r * 0.3, x + r * 0.3, y + r * 0.3, (44, 48, 58))
    sh.ellipse(x - r * 0.14, y - r * 0.14, x + r * 0.14, y + r * 0.14, (90, 230, 255))
    sh.ellipse(x - r * 0.3, y - r * 0.3, x + r * 0.3, y + r * 0.3, None, "glowC", 210)
    sh.lamps.append((x, y))


def base_hall(W, H, s, seed=246):
    """The last mission. Inside a base: long halls of steel plate, mauve then blue-green, machines turning in the wall,
    armoured doors, the cold lamps of the works. / Dans une base : de longues salles de tôle, mauves puis bleu-vert, des
    machines qui tournent dans le mur, des portes blindées, les lampes froides de l'ouvrage."""
    mood = MOODS["ms4_base"]
    rng, tw = begin(W, s, seed)
    sky = vgrad(W, H, mood["sky"])
    layers = []
    h = H
    floor_y = H - int(86 * s)
    sh = Sheet(tw, h, s)
    cut = tw * 0.52                                                  # mauve, then blue-green / mauve puis bleu-vert
    M2.panels(sh, 0, 0, cut, floor_y, s, rng, MAUVE, 130, 66)
    M2.panels(sh, cut, 0, tw, floor_y, s, rng, TEAL, 130, 66)
    for x0, x1, band in ((0, cut, (150, 84, 150)), (cut, tw, (60, 170, 160))):
        sh.rect(x0, 214 * s, x1, 222 * s, band)
        sh.rect(x0, 206 * s, x1, 210 * s, (40, 40, 48))
        sh.rect(x0, 226 * s, x1, 230 * s, (40, 40, 48))
    for cx in (cut, 0, tw):                                          # a bulkhead between the two / une cloison
        sh.rect(cx - 26 * s, 0, cx + 26 * s, floor_y, (60, 62, 72), "cast")
        sh.rect(cx - 26 * s, 0, cx - 20 * s, floor_y, (96, 100, 112))
        M2.hazard(sh, cx - 26 * s, floor_y - 40 * s, cx + 26 * s, floor_y, s)
    M2.pipe(sh, 0, tw, 46 * s, 10 * s, s, (96, 90, 110))
    M2.pipe(sh, 0, tw, 74 * s, 6 * s, s, (70, 110, 112), 140)
    M2.pipe(sh, 0, tw, 96 * s, 4 * s, s, (130, 124, 110), 110)
    x = rng.uniform(150, 260) * s
    k = 0
    while x < tw - 220 * s:
        if abs(x - cut) < 150 * s:
            x += 160 * s
            continue
        q = k % 3
        if q == 0:                                                   # a machine in the wall / une machine dans le mur
            turbine(sh, x + 90 * s, 300 * s, 78 * s, s, rng)
            sh.rect(x + 0 * s, 388 * s, x + 180 * s, floor_y, (70, 74, 86), "cast")
            sh.rect(x + 0 * s, 388 * s, x + 180 * s, 392 * s, (110, 116, 130))
            w = 190 * s
        elif q == 1:                                                 # an armoured door / une porte blindée
            dw, dh = 150 * s, 190 * s
            sh.rect(x - 8 * s, floor_y - dh - 8 * s, x + dw + 8 * s, floor_y, None, "hole")
            sh.rect(x - 8 * s, floor_y - dh - 8 * s, x + dw + 8 * s, floor_y, (50, 52, 60))
            sh.rect(x, floor_y - dh, x + dw, floor_y, (86, 92, 104))
            sh.rect(x + dw / 2 - 1.5 * s, floor_y - dh, x + dw / 2 + 1.5 * s, floor_y, (30, 32, 38))
            for yy in (0.2, 0.5, 0.8):
                sh.rect(x, floor_y - dh * yy - 3 * s, x + dw, floor_y - dh * yy + 3 * s, (64, 68, 80))
                rivets(sh, x + 6 * s, x + dw - 4 * s, floor_y - dh * yy, s, 10)
            M2.hazard(sh, x - 8 * s, floor_y - dh - 24 * s, x + dw + 8 * s, floor_y - dh - 8 * s, s)
            sh.ellipse(x + dw + 20 * s, floor_y - dh * 0.6, x + dw + 30 * s, floor_y - dh * 0.6 + 10 * s, (255, 80, 60))
            sh.ellipse(x + dw + 12 * s, floor_y - dh * 0.6 - 8 * s, x + dw + 38 * s, floor_y - dh * 0.6 + 18 * s, None, "glowR", 200)
            w = dw + 40 * s
        else:                                                        # windows on another hall / des vitres sur une autre salle
            for i in range(3):
                wx = x + i * 74 * s
                sh.rect(wx - 3 * s, 262 * s, wx + 63 * s, 346 * s, None, "hole")
                sh.rect(wx, 266 * s, wx + 60 * s, 342 * s, (30, 60, 80) if x > cut else (56, 40, 76))
                sh.rect(wx, 266 * s, wx + 60 * s, 342 * s, None, "glowC" if x > cut else "glowR", 70)
                sh.poly([(wx, 266 * s), (wx + 30 * s, 266 * s), (wx + 8 * s, 342 * s), (wx, 342 * s)], None, "light", 40)
            w = 230 * s
        M2.cage_lamp(sh, x + w / 2, 150 * s, s)
        x += w + rng.uniform(120, 220) * s
        k += 1
    for _ in range(22):                                              # what has run down the plates / des coulures
        cx, cy = rng.uniform(0, tw), rng.uniform(110, 190) * s
        sh.poly([(cx, cy), (cx + rng.uniform(4, 12) * s, cy), (cx + rng.uniform(-2, 6) * s, cy + rng.uniform(60, 190) * s)], None, "Dark", rng.randint(70, 140))
    sh.rect(0, floor_y - 24 * s, tw, floor_y + 2, None, "Dark", 140)
    sh.rect(0, floor_y, tw, h, (84, 86, 96))
    sh.rect(0, floor_y + 8 * s, tw, floor_y + 14 * s, (190, 160, 50))
    layers.append({"img": sh.finish(rng, mood, depth=0.08, blur=0.6, tex=0.8, bump_k=0.16), "y": 0, "f": 0.16, "stage": "far", "lights": some(rng, sh.lamps, LIGHTS)})

    h = H - int(34 * s)                                              # the steel in front / l'acier devant
    base = h - 32 * s
    sh = Sheet(tw, h, s)
    sh.rect(0, 0, tw, 8 * s, M2.STEEL, "cast")
    sh.rect(0, 40 * s, tw, 48 * s, M2.STEEL, "cast")
    x = 0.0
    while x < tw:
        sh.line([(x, 8 * s), (x + 40 * s, 40 * s)], shade(M2.STEEL, 0.9), 3 * s)
        sh.line([(x + 40 * s, 40 * s), (x + 80 * s, 8 * s)], shade(M2.STEEL, 0.76), 3 * s)
        x += 80 * s
    stacks, blinks = [], []
    x = rng.uniform(80, 180) * s
    while x < tw - 170 * s:
        M2.girder(sh, x, base, 38 * s, 0, s, rng)
        gap = rng.uniform(360, 470) * s
        mx = x + gap * 0.5
        sh.line([(mx, 48 * s), (mx, 92 * s)], (30, 34, 34), 1.4 * s)
        sh.poly([(mx - 18 * s, 106 * s), (mx - 6 * s, 92 * s), (mx + 6 * s, 92 * s), (mx + 18 * s, 106 * s)], (56, 60, 70), "cast")
        sh.ellipse(mx - 7 * s, 102 * s, mx + 7 * s, 114 * s, (232, 240, 255))
        sh.ellipse(mx - 18 * s, 96 * s, mx + 18 * s, 124 * s, None, "lamp")
        sh.poly([(mx - 14 * s, 106 * s), (mx + 14 * s, 106 * s), (mx + 170 * s, base + 10 * s), (mx - 170 * s, base + 10 * s)], None, "pool", 230)
        sh.lamps.append((mx, 108 * s))
        q = rng.random()
        px = x + 50 * s
        if q < 0.5:
            w, bl = M2.cabinet(sh, px + rng.uniform(0, 40) * s, base, s, rng)
            blinks += bl
            if rng.random() < 0.5:
                M2.cabinet(sh, px + w + 50 * s, base, s, rng)
        elif q < 0.75:
            for i in range(rng.randint(2, 4)):
                drum(sh, px + i * 24 * s, base - 6 * s, s, rng.choice(((112, 70, 58), (84, 96, 76), (150, 130, 50), (78, 90, 108))))
                sh.rect(px + i * 24 * s, base - 36 * s, px + i * 24 * s + 20 * s, base, None, "cast")
        else:
            vx = px + rng.uniform(20, 60) * s
            M2.pipe(sh, vx - 40 * s, vx + 90 * s, base - 40 * s, 8 * s, s, (96, 90, 110), 400)
            sh.rect(vx - 44 * s, base - 40 * s, vx - 32 * s, base, (86, 80, 100), "cast")
            sh.rect(vx + 82 * s, base - 40 * s, vx + 94 * s, base, (86, 80, 100), "cast")
            stacks.append((vx + 60 * s, base - 50 * s))
        x += gap
    img = sh.finish(rng, dict(mood, wall=(0.38, 0.34, 0.46)), tex=0.9, bump_k=0.2)
    for vx, vy in stacks:
        puff(img, [(vx + i * 6 * s, vy - i * 22 * s, (12 + i * 7) * s) for i in range(6)], (210, 220, 240), 9 * s, 0.4)
    layers.append({"img": img, "y": 0, "f": 0.38, "stage": "mid", "stacks": stacks[:2], "blinks": blinks[:6], "lights": some(rng, sh.lamps, 6)})

    h = int(104 * s)                                                 # the floor of plates / le sol de tôles
    sh = Sheet(tw, h, s)
    gy = h * 0.34
    sh.rect(0, gy, tw, h, (88, 90, 100))
    x = 0.0
    while x < tw:
        sh.rect(x, gy, x + 1.6 * s, h, (56, 58, 66))
        x += 90 * s
    for yy in (gy + 24 * s, gy + 52 * s):
        sh.rect(0, yy, tw, yy + 1.6 * s, (56, 58, 66))
    for _ in range(int(tw / (9 * s))):                               # the studs of the plates / les pastilles des tôles
        px, py = rng.uniform(0, tw), rng.uniform(gy + 3 * s, h)
        sh.rect(px, py, px + 5 * s, py + 1.2 * s, (116, 118, 130))
    for _ in range(7):
        px = rng.uniform(0, tw)
        sh.ellipse(px - 170 * s, gy - 30 * s, px + 170 * s, gy + 70 * s, None, "pool", 210)
    sh.rect(0, gy - 2 * s, tw, gy + 6 * s, None, "Dark", 150)
    sh.rect(0, h * 0.8, tw, h + 4, None, "Dark", 190)
    layers.append({"img": sh.finish(rng, mood, tex=0.8, bump_k=0.4, blur=0.5), "y": H - h, "f": 1.0, "stage": "near"})
    from . import hd_stages
    amb = {"stars": (), "horizon": int(H * 0.84), "sun": (W // 2, 0), "explosions": False, "dust": mood["dust"], "window": (150, 220, 255), "blink": (255, 40, 30),
           "hooks": {"mid": [hd_stages.hook_stacks]}}
    return {"sky": mood["grade"](sky), "layers": layers, "tw": tw, "amb": amb}


PLACES = {"ms4_city": city_street, "ms4_port": walled_port, "ms4_peaks": snow_peaks, "ms4_peaks_down": snow_peaks_down, "ms4_manor": manor_night, "ms4_ship": cargo_quay, "ms4_base": base_hall}
