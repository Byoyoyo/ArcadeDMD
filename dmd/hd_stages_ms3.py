"""The places of Metal Slug 3, one per mission, in the real look of dmd/hd_real.py and the light of the
cinema. Our own drawings, nothing comes from a game."""
import math

from . import hd_bg
from .hd_real import (cloud_layer, crate, drum, FIRES, lantern, LIGHTS, MOODS, mountains, opening, shade, Sheet, some,
                      WOOD)
from .hd_places import (beams, begin, cliff, close, crest, DRY, dune_line, front, grading, haze_band, heaven, LEAF, leaves,
                        light, pine, pines, puff, rock, sea, smoke, SNOW, snowcap, t_bags, t_bush, t_crates, t_drums,
                        t_logs, t_rocks, water)
from .hd_places_b import lamp_post, WARM
from .hd_places_c import (boat_wreck, bow_wreck, crane, factory, plane_wreck, pyramid, rocket, RUST, sheeting, stack,
                          tank, tent)
from . import hd_stages_ms as M1
from . import hd_stages_ms2 as M2
from .hd_stages_ms1 import walkway

# ---------------------------------------------------------------------------- mission 1, a shore in full daylight / un rivage en plein jour
light("ms3_day", "dore", sky=[(0.0, (30, 96, 186)), (0.32, (70, 146, 222)), (0.52, (140, 196, 236)), (0.62, (206, 230, 240)), (0.64, (120, 190, 214)), (1.0, (90, 160, 180))],
      sun=(0.24, 0.26), glare=(120, 120, 96), haze=(186, 216, 232), wall=(0.92, 0.90, 0.84), lamps=0.0, cast=(40, 14), shadow=(96, 116, 160), rim=(255, 250, 230),
      sunc=(255, 252, 240), dust=(250, 246, 226), clouds=((255, 255, 255), (150, 178, 214), 1.0), grade=grading(122, 1.18, (1.0, 0), (1.0, 1), (1.02, 2)))
DAYSEA = ((236, 250, 250), (150, 214, 226), (30, 110, 140), (70, 170, 190))
# the same shore at sunset, for the end of the mission (its boss is fought under an orange sky) / le même au couchant
light("ms3_sunset", "cine", sky=[(0.0, (24, 30, 70)), (0.2, (70, 60, 110)), (0.38, (190, 100, 90)), (0.50, (250, 160, 80)), (0.60, (255, 204, 116)), (0.63, (206, 124, 80)), (1.0, (90, 60, 60))],
      sun=(0.58, 0.585), glare=(170, 90, 30), haze=(196, 120, 90), wall=(0.56, 0.46, 0.46), lamps=0.3, clouds=((255, 180, 110), (96, 70, 100), 0.9))
SUNSEA = ((255, 214, 140), (255, 170, 96), (110, 60, 60), (160, 90, 70))
SHORES = {
    "day": dict(mood="ms3_day", cover=116, stretch=1.7, glare=1100, disc=(255, 255, 244), sea=(48, 150, 176), glints=DAYSEA, head=(96, 128, 84), sand=(232, 212, 158),
                pool=(56, 140, 150), pool_glints=((236, 250, 246), (150, 210, 210), (30, 96, 104), (50, 120, 124)), haze=((206, 232, 240), 0.2), front=(226, 204, 150)),
    "dusk": dict(mood="ms3_sunset", cover=134, stretch=3.0, glare=1500, disc=(255, 232, 180), sea=(150, 92, 70), glints=SUNSEA, head=(92, 96, 70), sand=(206, 178, 132),
                 pool=(96, 70, 62), pool_glints=((255, 200, 130), (200, 120, 80), (50, 40, 44), (60, 50, 50)), haze=((230, 150, 110), 0.22), front=(198, 170, 126)),
}


def mangrove(sh, x, wy, h, s, rng):
    """A tree of the shore standing on its roots in the water. / Un arbre du rivage debout sur ses racines dans l'eau."""
    bark = shade((58, 48, 42), rng.uniform(0.8, 1.1))
    ty = wy - h * 0.40
    lean = rng.uniform(-14, 14) * s
    sh.line([(x, ty + 10 * s), (x + lean, wy - h * 0.62)], bark, 9 * s, "cast")
    for a in (-0.9, -0.3, 0.4, 1.0):
        sh.line([(x + lean, wy - h * 0.60), (x + lean + a * h * 0.26, wy - h * 0.78)], bark, 4 * s)
    for i in range(rng.randint(8, 11)):                                                              # the roots / les racines
        sx = rng.choice((-1, 1))
        y0 = ty + rng.uniform(-0.04, 0.12) * h
        reach = rng.uniform(0.08, 0.30) * h
        sh.line([(x, y0), (x + sx * reach * 0.75, y0 + (wy - y0) * 0.35), (x + sx * reach, wy + 14 * s)], bark, rng.uniform(4.4, 6.4) * s, "cast")
    spots = [(x + lean + rng.uniform(-0.36, 0.36) * h, wy - h * rng.uniform(0.66, 1.0)) for _ in range(8)]
    for i, (px, py) in enumerate(sorted(spots, key=lambda p_: -p_[1])):
        leaves(sh, px, py, h * 0.17, h * 0.09, s, rng, LEAF, tone=0.8 + 0.4 * i / 8)


def beach(W, H, s, seed=231, look="day"):
    """Mission 1. A shore in full daylight, a blue sky and a green sea (the mission is played by day; it was drawn at
    sunset until 1.42): wrecks half in the sand, palms, then mangroves over still water and a landing stage of planks.
    / Un rivage en plein jour, ciel bleu et mer verte : des épaves à demi dans le sable, des palmiers, puis une mangrove
    au-dessus d'une eau calme et un ponton de planches."""
    lk = SHORES[look]
    mood = MOODS[lk["mood"]]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.62)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=lk["cover"], stretch=lk["stretch"], glare=lk["glare"], disc=lk["disc"])
    layers.append(sea(tw, H - hz, s, rng, mood, lk["sea"], lk["glints"], hz, sunx=sun[0], depth=0.2))

    h = int(190 * s)                                                 # a headland far away / une pointe au loin
    sh = Sheet(tw, h, s)
    base = h - 1
    fn = hd_bg.periodic(tw, rng, 3, 26 * s)
    top = lambda x: base - 30 * s - max(0.0, fn(x) + 14 * s)
    sh.poly([(0, h)] + [(x, top(x)) for x in range(0, tw + 1, 10)] + [(tw, h)], lk["head"])
    x = 0.0
    while x < tw:
        if top(x) < base - 40 * s:
            M1.palm(sh, x, top(x) + 6 * s, rng.uniform(60, 110) * s, s * 0.5, rng)
        x += rng.uniform(30, 110) * s
    layers.append({"img": sh.finish(rng, mood, depth=0.50, blur=1.0, tex=0.5), "y": hz - h + int(34 * s), "f": 0.10, "stage": "far"})

    h = int(430 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    gy = base - 40 * s
    wy = base - 52 * s
    m0 = tw * 0.52                                                   # where the mangrove begins / le début de la mangrove
    sand = lk["sand"]
    fn = hd_bg.periodic(tw, rng, 4, 7 * s)
    water(sh, m0 - 40 * s, tw, wy, h, s, rng, lk["pool"], lk["pool_glints"], dense=1.5)
    bf = hd_bg.periodic(tw, rng, 3, 16 * s)                          # the beach rising behind / la plage qui monte derrière
    berm = lambda x: gy - 64 * s + bf(x) + max(0.0, x - (m0 - 420 * s)) * 0.22
    sh.poly([(0, h)] + [(x, berm(x)) for x in range(0, int(m0 - 40 * s), 8)] + [(m0 - 40 * s, h)], shade(sand, 0.92))
    sh.poly([(x, berm(x)) for x in range(0, int(m0 - 40 * s), 8)] + [(x, berm(x) + 12 * s) for x in range(int(m0 - 40 * s), 0, -8)], None, "Light", 110)
    for _ in range(40):
        px = rng.uniform(0, m0 - 100 * s)
        py = berm(px) + rng.uniform(16, 60) * s
        sh.line([(px, py), (px + rng.uniform(30, 90) * s, py + rng.uniform(-2, 2) * s)], shade(sand, 0.84), 0.9 * s)
    sh.poly([(0, h)] + [(x, gy + fn(x)) for x in range(0, int(m0 - 40 * s), 8)] + [(m0 + 30 * s, wy + 10 * s), (m0 + 30 * s, h)], sand)
    sh.poly([(tw - 150 * s, h), (tw - 150 * s, wy + 10 * s), (tw - 40 * s, gy + fn(tw - 40 * s)), (tw, gy + fn(tw)), (tw, h)], sand)
    bow_wreck(sh, tw * 0.03, gy + 10 * s, 330 * s, 250 * s, s, rng)
    for px in (tw * 0.05, tw * 0.185, tw * 0.22, tw * 0.37, tw * 0.47):
        M1.palm(sh, px, gy + fn(px) + 4 * s, rng.uniform(250, 350) * s, s, rng)
    boat_wreck(sh, tw * 0.26, gy + 8 * s, 250 * s, s, rng)
    bx = tw * 0.40                                                   # nets drying on poles / des filets qui sèchent
    for i in range(4):
        sh.line([(bx + i * 46 * s, gy + 6 * s), (bx + i * 46 * s + rng.uniform(-4, 4) * s, gy - 80 * s)], shade(WOOD, 1.1), 2.6 * s, "cast")
    for i in range(3):
        a, b = bx + i * 46 * s, bx + (i + 1) * 46 * s
        sh.poly([(a, gy - 76 * s), (b, gy - 76 * s), (b - 4 * s, gy - 30 * s), ((a + b) / 2, gy - 20 * s), (a + 4 * s, gy - 34 * s)], (96, 100, 84), "cast")
        for k in range(1, 6):
            sh.line([(a + k * 7.6 * s, gy - 76 * s), (a + k * 7.6 * s, gy - 28 * s)], (70, 74, 64), 0.6 * s)
    for _ in range(5):
        rx = rng.uniform(0.05, 0.48) * tw
        rock(sh, rx, gy + 8 * s, rng.uniform(40, 90) * s, rng.uniform(16, 34) * s, s, rng, (120, 104, 92), n=5)
    x = m0 + 50 * s
    prev = None
    while x < tw - 220 * s:                                          # the mangrove and its landing stage
        mangrove(sh, x, wy, rng.uniform(210, 320) * s, s, rng)
        if prev is not None and rng.random() < 0.7:
            walkway(sh, prev + 40 * s, x - 30 * s, wy - 30 * s, wy, s, rng)
        prev = x
        x += rng.uniform(150, 250) * s
    hx = m0 + 300 * s                                                # a hut at the end of the planks, a lamp in it
    planks_col = M2.planks(sh, hx, wy - 118 * s, hx + 110 * s, wy - 34 * s, s, rng)
    sh.poly([(hx - 12 * s, wy - 118 * s), (hx + 50 * s, wy - 150 * s), (hx + 124 * s, wy - 118 * s)], shade(planks_col, 0.7), "cast")
    sh.rect(hx + 20 * s, wy - 96 * s, hx + 48 * s, wy - 70 * s, WARM)
    sh.rect(hx + 20 * s, wy - 96 * s, hx + 48 * s, wy - 70 * s, None, "lamp", 190)
    sh.ellipse(hx - 40 * s, wy - 150 * s, hx + 120 * s, wy + 10 * s, None, "pool", 220)
    sh.lamps.append((hx + 34 * s, wy - 83 * s))
    for px in (hx + 10 * s, hx + 100 * s):
        sh.line([(px, wy - 34 * s), (px, wy + 20 * s)], shade(WOOD, 0.9), 3 * s, "cast")
    boat_wreck(sh, tw - 330 * s, wy + 14 * s, 170 * s, s, rng, (90, 72, 56))
    img = sh.finish(rng, mood, depth=0.03, tex=0.8)
    haze_band(img, int(wy - 50 * s), int(wy + 20 * s), *lk["haze"])
    layers.append({"img": img, "y": H - h - int(30 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS)})

    def drift(sh, x, gy, s, rng):
        sh.line([(x, gy + 4 * s), (x + 70 * s, gy - 8 * s), (x + 120 * s, gy - 2 * s)], (150, 130, 104), 6 * s, "cast")
        sh.line([(x + 60 * s, gy - 6 * s), (x + 84 * s, gy - 30 * s)], (150, 130, 104), 3.4 * s, "cast")
        return 120 * s
    layers.append(front(tw, H, s, rng, mood, lk["front"], (t_rocks(((120, 104, 92),)), drift, t_crates, drift), gap=(160, 420), bands=(0.6,), tex=0.6, bump=0.3))
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "bomber", "plane_color": (70, 60, 70), "dust": mood["dust"],
           "window": (255, 170, 80), "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 2, a night in the snow / une nuit dans la neige
light("ms3_moon", "neige", sky=[(0.0, (4, 8, 22)), (0.4, (12, 22, 50)), (0.75, (30, 48, 84)), (1.0, (40, 56, 90))], sun=(0.74, 0.2), glare=(0, 0, 0), haze=(40, 56, 88),
      wall=(0.34, 0.40, 0.58), rim=(120, 150, 210), lamps=0.7, shadow=(70, 84, 130), sunc=(190, 210, 255), lampc=(255, 232, 196), pool_r=36, pool_k=1.9,
      clouds=((120, 136, 170), (30, 40, 66), 0.7), grade=grading(108, 1.2, (0.94, 0), (0.99, 1), (1.08, 6)))


def night_snow(W, H, s, seed=232):
    """Mission 2. A night under a thin moon: the snow, an aircraft that came down and the tents beside it, a slope of
    rock, then a dark wood where a column of lorries waits under its floodlights. / Une nuit sous un croissant de lune :
    la neige, un avion tombé et les tentes à côté, une pente de roche, puis un bois sombre où une colonne de camions
    attend sous ses projecteurs."""
    mood = MOODS["ms3_moon"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.72)
    sky, sun, layers, twinkle = heaven(W, H, s, tw, rng, mood, cover=140, stretch=3.4, stars=150, moon=(0.74, 0.2, 34, 0.30))
    layers.append(snowcap(mountains(tw, int(280 * s), rng, s, mood, (120, 134, 170), 0.40, int(30 * s), 0.05, rough=1.2), s, (170, 186, 220), 0.9, 60))
    layers.append(snowcap(mountains(tw, int(220 * s), rng, s, mood, (100, 112, 150), 0.24, int(120 * s), 0.10, rough=0.8), s, (150, 168, 206)))

    h = int(290 * s)                                                 # the wood / le bois
    sh = Sheet(tw, h, s)
    base = h - 1
    fn = hd_bg.periodic(tw, rng, 3, 14 * s)
    sh.poly([(0, h)] + [(x, base - 34 * s + fn(x)) for x in range(0, tw + 1, 12)] + [(tw, h)], SNOW)
    pines(sh, 0, tw, lambda x: base - 30 * s + fn(x), s, rng, 130, 250, (26, 70), (34, 56, 56), SNOW)
    layers.append({"img": sh.finish(rng, mood, depth=0.30, blur=0.8, tex=0.5), "y": H - int(60 * s) - h, "f": 0.16, "stage": "far"})

    h = int(430 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    fn = hd_bg.periodic(tw, rng, 4, 9 * s)
    gy = lambda x: base - 40 * s + fn(x)
    sh.poly([(0, h)] + [(x, gy(x)) for x in range(0, tw + 1, 8)] + [(tw, h)], SNOW)
    fires = []
    px = 40 * s
    plane_wreck(sh, px, gy(px + 260 * s) + 10 * s, 560 * s, s, rng, (104, 114, 120), cap=SNOW)
    for tx, lit in ((px + 620 * s, True), (px + 800 * s, False)):
        tent(sh, tx, gy(tx) + 6 * s, 170 * s, 88 * s, s, rng, cap=SNOW, lit=lit)
    dx = px + 590 * s
    drum(sh, dx, gy(dx) + 2 * s, s, (70, 60, 56))
    sh.ellipse(dx - 80 * s, gy(dx) - 120 * s, dx + 100 * s, gy(dx) + 40 * s, None, "pool", 230)
    fires.append((dx + 10 * s, gy(dx) - 34 * s))
    r0 = tw * 0.42                                                   # the slope of rock / la pente de roche
    ctop = crest(r0, r0 + 380 * s, 230 * s, base, None, 250 * s, 90 * s, rng=rng, step=40 * s)
    cliff(sh, r0, r0 + 380 * s, ctop, base, s, rng, (96, 102, 120), cap=SNOW, capk=1.5)
    for qx in (r0 + 150 * s, r0 + 250 * s):
        pine(sh, qx, ctop(qx) + 6 * s, rng.uniform(80, 120) * s, s, rng, (34, 56, 56), SNOW)
    x = r0 + 410 * s                                                 # the lorries in the wood / les camions dans le bois
    first = True
    while x < tw - 190 * s:
        for _ in range(rng.randint(1, 2)):
            M2.fir(sh, x + rng.uniform(0, 30) * s, gy(x) + 4 * s, rng.uniform(220, 330) * s, s, rng)
            x += rng.uniform(30, 60) * s
        M2.floodlight(sh, x + 10 * s, gy(x) + 4 * s, rng.uniform(190, 230) * s, s, to=1)
        M2.truck(sh, x + 40 * s, gy(x + 100 * s) + 4 * s, s, rng)
        M2.snow_on(sh, x + 104 * s, x + 210 * s, gy(x + 100 * s) - 104 * s, s, rng, 4)
        if first:
            crate(sh, x + 230 * s, gy(x + 240 * s) + 6 * s, 40 * s, 30 * s, s, (110, 92, 70))
            first = False
        x += rng.uniform(250, 300) * s
    for _ in range(int(tw / (60 * s))):
        qx = rng.uniform(0, tw)
        sh.ellipse(qx - rng.uniform(30, 90) * s, gy(qx) - 4 * s, qx + rng.uniform(30, 90) * s, gy(qx) + 16 * s, None, "light", 90)
    layers.append({"img": sh.finish(rng, mood, depth=0.02, tex=0.5, bump_k=0.16), "y": H - h - int(30 * s), "f": 0.38, "stage": "mid", "fires": some(rng, fires, FIRES),
                   "lights": some(rng, sh.lamps, LIGHTS)})
    layers.append(front(tw, H, s, rng, mood, SNOW, (t_bags(((140, 140, 130), (126, 126, 118), (152, 152, 142)), SNOW), t_logs(SNOW), t_rocks(((96, 102, 120),), SNOW)),
                        h=96, bands=(0.62, 0.82), gap=(180, 420), pools=5, tex=0.4, bump=0.2, stones=False))
    from . import hd_stages
    amb = {"stars": twinkle, "horizon": hz, "sun": sun, "explosions": True, "snow": True, "plane": "heli", "plane_color": (30, 36, 54), "window": (255, 200, 130),
           "searchlights": [(0.66, 0.9)], "hooks": {"mid": [hd_stages.hook_fires]}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 3, a harbour under the storm / un port sous l'orage
light("ms3_storm", "cine", sky=[(0.0, (22, 26, 40)), (0.3, (50, 54, 72)), (0.52, (96, 80, 90)), (0.64, (214, 120, 80)), (0.71, (250, 170, 100)), (0.78, (120, 80, 80)), (1.0, (50, 44, 56))],
      sun=(0.28, 0.69), glare=(150, 74, 30), haze=(110, 84, 86), wall=(0.44, 0.42, 0.50), lamps=0.6, rim=(255, 150, 90), clouds=((230, 150, 110), (36, 40, 56), 1.0),
      grade=grading(110, 1.24, (1.03, 2), (0.97, 0), (0.94, 6), grey=0.08))


def hung_stage(sh, x, top, y, w, s, rng):
    """A stage of planks hung on its chains. / Une plate-forme de planches pendue à ses chaînes."""
    for px in (x + 6 * s, x + w - 6 * s):
        sh.line([(px, top), (px, y)], (40, 38, 40), 1.0 * s)
    sh.rect(x, y, x + w, y + 6 * s, shade(WOOD, 1.2), "cast")
    sh.rect(x, y, x + w, y + 1.6 * s, shade(WOOD, 1.7))
    sh.line([(x, y - 18 * s), (x + w, y - 18 * s)], (60, 54, 50), 1.2 * s)
    px = x
    while px <= x + w:
        sh.line([(px, y), (px, y - 18 * s)], (60, 54, 50), 1.0 * s)
        px += 14 * s


def storm_harbour(W, H, s, seed=233):
    """Mission 3. A harbour at the end of a day of storm: cranes over the quay, stages hung on chains, then a works of
    rusty iron with its furnaces alight. / Un port à la fin d'un jour d'orage : des grues sur le quai, des plates-formes
    pendues à des chaînes, puis une usine de fer rouillé aux fours allumés."""
    mood = MOODS["ms3_storm"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.70)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=112, stretch=2.2, glare=1300, disc=(255, 214, 150))
    white, grey, k = mood["clouds"]
    layers.append(cloud_layer(tw, int(H * 0.40), rng, s, cover=124, white=(120, 100, 104), grey=(26, 28, 40), k=1.0, stretch=4.0, f=0.02))
    layers.append(sea(tw, H - hz, s, rng, mood, (60, 56, 70), ((250, 170, 100), (150, 96, 80), (30, 30, 44), (40, 40, 56)), hz, sunx=sun[0], depth=0.2))

    h = int(300 * s)                                                 # the far side of the dock / l'autre bord du bassin
    sh = Sheet(tw, h, s)
    base = h - 1
    blinks_far = []
    x = rng.uniform(0, 100) * s
    while x < tw - 120 * s:
        q = rng.random()
        if q < 0.4:
            crane(sh, x + 60 * s, base, rng.uniform(170, 250) * s, s * 0.6, rng, to=rng.choice((-1, 1)), blinks=blinks_far, load=False)
            x += rng.uniform(150, 240) * s
        elif q < 0.7:
            w = rng.uniform(40, 70) * s
            tank(sh, x, base, w, rng.uniform(50, 110) * s, s * 0.7, rng, rng.choice(RUST), ladder=False)
            x += w + rng.uniform(6, 60) * s
        else:
            w = rng.uniform(130, 240) * s
            sheeting(sh, x, base - rng.uniform(50, 90) * s, x + w, base, s * 0.7, rng)
            x += w + rng.uniform(10, 60) * s
    layers.append({"img": sh.finish(rng, mood, depth=0.46, blur=0.9, tex=0.6), "y": H - int(96 * s) - h, "f": 0.16, "stage": "far", "blinks": some(rng, blinks_far, 4)})

    h = int(450 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    blinks, stacks, fires = [], [], []
    f0 = tw * 0.50                                                   # where the works begin / le début de l'usine
    x = 60 * s
    tips = []
    for to in (1, -1):
        cx = x + (200 if to > 0 else 420) * s
        tips.append(crane(sh, cx, base, rng.uniform(380, 410) * s, s, rng, to=to, blinks=blinks, load=False))
        x += 520 * s
    stack(sh, 300 * s, base, s, rng, cols=2, rows=3, w=108, h=44)
    stack(sh, 820 * s, base, s, rng, cols=2, rows=2, w=108, h=44)
    for (tx, ty), yy in zip(tips, (base - 150 * s, base - 210 * s)):
        hung_stage(sh, tx - 60 * s, ty + 40 * s, yy, 120 * s, s, rng)
    for px in (40 * s, 560 * s, 1080 * s):
        lamp_post(sh, px, base, 150, s, arm=18, pool=120)
    factory(sh, f0, base, tw - f0 - 30 * s, 250 * s, s, rng, mood, stacks=stacks, fires=fires)
    gx = f0 + 200 * s                                                # a gallery up to a tower of the works
    tank(sh, f0 + 40 * s, base, 90 * s, 330 * s, s, rng, RUST[3], dome=False, bands=6)
    sh.poly([(f0 + 130 * s, base - 300 * s), (gx + 260 * s, base - 250 * s), (gx + 260 * s, base - 226 * s), (f0 + 130 * s, base - 274 * s)], RUST[1], "cast")
    for k in range(6):
        wx = f0 + 150 * s + k * 52 * s
        sh.rect(wx, base - 292 * s + k * 7.6 * s, wx + 16 * s, base - 282 * s + k * 7.6 * s, (255, 180, 100))
    img = sh.finish(rng, mood, depth=0.03, tex=0.9)
    for sx, sy in stacks:
        smoke(img, sx, sy, s, rng, (40, 36, 40), n=9, k=0.55, lean=14)
    layers.append({"img": img, "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "fires": some(rng, fires, FIRES), "stacks": stacks[:2],
                   "lights": some(rng, sh.lamps, LIGHTS), "blinks": blinks})

    def bollard(sh, x, gy, s, rng):
        sh.rect(x, gy - 20 * s, x + 16 * s, gy + 6 * s, (50, 48, 52), "cast")
        sh.rect(x - 4 * s, gy - 24 * s, x + 20 * s, gy - 18 * s, (50, 48, 52))
        sh.line([(x + 8 * s, gy - 10 * s), (x + 90 * s, gy + 14 * s)], (70, 62, 50), 2 * s)
        return 90 * s
    layers.append(front(tw, H, s, rng, mood, (110, 106, 108), (bollard, t_drums, t_crates, bollard), lip=(140, 134, 130), pools=6, gap=(160, 380), tex=0.9, bump=0.5))
    from . import hd_stages
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "lightning": True, "plane": "bomber", "plane_color": (40, 40, 52), "window": (255, 160, 80),
           "blink": (255, 60, 40), "hooks": {"mid": [hd_stages.hook_fires, hd_stages.hook_stacks]}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 4, a pyramid in the dunes / une pyramide dans les dunes
light("ms3_desert", "dore", sky=[(0.0, (36, 76, 140)), (0.3, (90, 132, 184)), (0.52, (178, 188, 190)), (0.66, (240, 212, 156)), (0.76, (232, 186, 130)), (1.0, (190, 150, 104))],
      sun=(0.22, 0.56), glare=(190, 140, 70), haze=(226, 196, 150), wall=(0.84, 0.74, 0.64), lamps=0.0, cast=(56, 16), shadow=(116, 100, 128), rim=(255, 224, 170),
      clouds=((255, 236, 200), (170, 160, 170), 0.6), grade=grading(118, 1.22, (1.03, 2), (0.99, 0), (0.92, 4)))
SANDSTONE = ((196, 160, 112), (182, 146, 100), (208, 172, 124), (170, 136, 96))


def cactus(sh, x, base, h, s, rng):
    col = shade((84, 110, 70), rng.uniform(0.86, 1.1))
    w = 13 * s

    def limb(pts, ww):
        sh.line(pts, col, ww, "cast")
        sh.line([(px + ww * 0.28, py) for px, py in pts], shade(col, 0.66), ww * 0.34)
        sh.line([(px - ww * 0.26, py) for px, py in pts], shade(col, 1.24), ww * 0.16)
        ex, ey = pts[-1]
        sh.ellipse(ex - ww / 2, ey - ww / 2, ex + ww / 2, ey + ww / 2, col)
    limb([(x, base), (x, base - h)], w)
    for sx in rng.sample((-1, 1), rng.randint(1, 2)):
        y0 = base - h * rng.uniform(0.3, 0.55)
        ax = x + sx * rng.uniform(20, 30) * s
        limb([(x, y0), (ax, y0), (ax, y0 - h * rng.uniform(0.2, 0.4))], w * 0.76)


def desert_pyramid(W, H, s, seed=234):
    """Mission 4. Dunes late in the day and, in them, a pyramid in steps with a scaffold of timber against it, the
    stumps of columns, a camp. / Des dunes en fin de journée et, au milieu, une pyramide à degrés avec un échafaudage
    de bois, des tronçons de colonnes, un camp."""
    mood = MOODS["ms3_desert"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.70)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=150, stretch=4.0, glare=1500)
    layers.append(mountains(tw, int(220 * s), rng, s, mood, (196, 150, 112), 0.5, int(110 * s), 0.05, rough=0.7))
    for depth, y, f, hh, stage in ((0.44, 210, 0.10, 150, "sky"), (0.24, 250, 0.16, 170, "far")):
        sh = Sheet(tw, int(hh * s), s)
        dune_line(sh, tw, int(hh * s) - 1, hh * 0.8 * s, s, rng, n=3)
        layers.append({"img": sh.finish(rng, mood, depth=depth, blur=0.8, tex=0.4, bump_k=0.1), "y": int(y * s), "f": f, "stage": stage})

    h = int(440 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    top = dune_line(sh, tw, base, 90 * s, s, rng, n=2)
    gy = lambda x: top(x) + 30 * s
    p0 = tw * 0.30
    pyramid(sh, p0, base - 14 * s, 800 * s, 350 * s, s, rng, SANDSTONE, steps=7)
    for cx, k in ((p0 - 250 * s, 1.0), (p0 - 170 * s, 0.6), (p0 - 96 * s, 0.34), (p0 + 880 * s, 0.8), (p0 + 960 * s, 0.42)):   # the stumps of columns
        ch = 200 * s * k
        cy = gy(cx) + 10 * s
        sh.rect(cx - 17 * s, cy - ch, cx + 17 * s, cy, SANDSTONE[0], "cast")
        sh.rect(cx + 3 * s, cy - ch, cx + 17 * s, cy, None, "dark", 140)
        sh.rect(cx - 13 * s, cy - ch, cx - 7 * s, cy, None, "light", 80)
        yy = cy - 40 * s
        while yy > cy - ch:
            sh.line([(cx - 17 * s, yy), (cx + 17 * s, yy)], shade(SANDSTONE[0], 0.66), 1.0 * s)
            yy -= 40 * s
        if k > 0.9:
            sh.rect(cx - 24 * s, cy - ch - 14 * s, cx + 24 * s, cy - ch, SANDSTONE[2], "cast")
        else:
            sh.poly([(cx - 17 * s, cy - ch), (cx - 6 * s, cy - ch - 10 * s), (cx + 4 * s, cy - ch - 2 * s), (cx + 17 * s, cy - ch)], SANDSTONE[1])
    x = 30 * s
    while x < p0 - 300 * s:
        cactus(sh, x, gy(x) + 8 * s, rng.uniform(70, 130) * s, s, rng)
        x += rng.uniform(110, 260) * s
    x = p0 + 1040 * s
    while x < tw - 60 * s:
        cactus(sh, x, gy(x) + 8 * s, rng.uniform(70, 130) * s, s, rng)
        x += rng.uniform(130, 300) * s
    tx = tw * 0.84                                                   # a camp in the lee of a dune / un camp
    tent(sh, tx, gy(tx) + 12 * s, 190 * s, 96 * s, s, rng, (176, 164, 130))
    crate(sh, tx - 60 * s, gy(tx - 60 * s) + 12 * s, 40 * s, 30 * s, s, (150, 122, 88))
    sh.rect(tx - 60 * s, gy(tx - 60 * s) - 18 * s, tx - 20 * s, gy(tx - 60 * s) + 12 * s, None, "cast")
    M1.palm(sh, tx + 230 * s, gy(tx + 230 * s) + 10 * s, 250 * s, s, rng)
    layers.append({"img": sh.finish(rng, mood, depth=0.03, tex=0.6, bump_k=0.2, foot=0.2), "y": H - h - int(30 * s), "f": 0.38, "stage": "mid"})
    layers.append(front(tw, H, s, rng, mood, (212, 186, 138), (t_rocks(SANDSTONE), t_bush(DRY), t_rocks(SANDSTONE), t_crates), gap=(200, 480), bands=(0.6,), tex=0.5, bump=0.24))
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "bomber", "plane_color": (90, 86, 84), "dust": mood["dust"],
           "window": (255, 170, 80), "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- the last mission, a launch site at dusk / la dernière mission, un pas de tir au crépuscule
light("ms3_launch", "cine", sky=[(0.0, (30, 40, 84)), (0.3, (80, 80, 130)), (0.5, (190, 120, 120)), (0.62, (250, 170, 110)), (0.72, (240, 190, 130)), (1.0, (100, 80, 90))],
      sun=(0.46, 0.68), glare=(150, 84, 40), haze=(150, 110, 116), wall=(0.48, 0.44, 0.52), lamps=0.6, clouds=((255, 196, 150), (84, 80, 120), 1.0))


def flat_tree(sh, x, base, h, s, rng):
    """A tree of the plain, its crown spread flat. / Un arbre de la plaine, la cime étalée à plat."""
    bark = shade((64, 54, 46), rng.uniform(0.8, 1.1))
    ty = base - h * 0.74
    sh.line([(x, base), (x + rng.uniform(-6, 6) * s, base - h * 0.5), (x, ty)], bark, max(2 * s, h * 0.035), "cast")
    for a in (-1, -0.4, 0.4, 1):
        sh.line([(x, base - h * 0.52), (x + a * h * 0.34, ty - h * 0.06)], bark, max(1.4 * s, h * 0.018))
    for a in (-0.8, -0.3, 0.3, 0.8):
        leaves(sh, x + a * h * 0.36, ty - h * 0.10, h * 0.22, h * 0.07, s, rng, DRY, tone=rng.uniform(0.74, 0.96))


def crawler(sh, x, base, s, rng):
    """A machine on tracks that carries the loads of the site. / Un engin à chenilles qui porte les charges du site."""
    col = (118, 122, 110)
    sh.rect(x, base - 24 * s, x + 200 * s, base, (40, 40, 42), "cast")
    for i in range(7):
        cx = x + 16 * s + i * 28 * s
        sh.ellipse(cx - 11 * s, base - 22 * s, cx + 11 * s, base, (70, 70, 72))
        sh.ellipse(cx - 4 * s, base - 15 * s, cx + 4 * s, base - 7 * s, (36, 36, 38))
    sh.rect(x - 6 * s, base - 58 * s, x + 206 * s, base - 24 * s, col, "cast")
    sh.rect(x - 6 * s, base - 58 * s, x + 206 * s, base - 54 * s, shade(col, 1.3))
    sh.rect(x + 150 * s, base - 58 * s, x + 206 * s, base - 24 * s, None, "dark", 120)
    sh.rect(x + 8 * s, base - 96 * s, x + 60 * s, base - 58 * s, shade(col, 0.9), "cast")
    sh.rect(x + 16 * s, base - 88 * s, x + 50 * s, base - 70 * s, WARM)
    sh.rect(x + 16 * s, base - 88 * s, x + 50 * s, base - 70 * s, None, "lamp", 170)
    sh.lamps.append((x + 33 * s, base - 79 * s))
    tank(sh, x + 80 * s, base - 58 * s, 110 * s, 50 * s, s, rng, (160, 150, 120), dome=False, bands=1, ladder=False)
    return 210 * s


def launch_site(W, H, s, seed=235):
    """The last mission. Dusk under great heaps of cloud: a landing stage with two huts over the water, a plain of
    flat-topped trees, then a launch site, its tanks, its machines on tracks and a rocket in its tower. / Le crépuscule
    sous de grands amas de nuages : un ponton et deux cabanes au-dessus de l'eau, une plaine d'arbres à cime plate, puis
    un pas de tir, ses réservoirs, ses engins à chenilles et une fusée dans sa tour."""
    mood = MOODS["ms3_launch"]
    rng, tw = begin(W, s, seed)
    hz = int(H * 0.72)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=112, stretch=1.5, glare=1300)
    white, grey, k = mood["clouds"]
    layers.append(cloud_layer(tw, int(H * 0.74), rng, s, cover=122, white=white, grey=grey, k=1.0, stretch=1.1, f=0.02))
    layers.append(mountains(tw, int(160 * s), rng, s, mood, (120, 104, 110), 0.5, int(190 * s), 0.05, rough=0.5))

    h = int(250 * s)                                                 # the plain and its trees / la plaine et ses arbres
    sh = Sheet(tw, h, s)
    base = h - 1
    fn = hd_bg.periodic(tw, rng, 3, 10 * s)
    sh.poly([(0, h)] + [(x, base - 30 * s + fn(x)) for x in range(0, tw + 1, 12)] + [(tw, h)], (120, 112, 76))
    x = rng.uniform(20, 60) * s
    while x < tw - 40 * s:
        flat_tree(sh, x, base - 26 * s + fn(x), rng.uniform(110, 200) * s, s, rng)
        x += rng.uniform(70, 190) * s
    layers.append({"img": sh.finish(rng, mood, depth=0.40, blur=0.9, tex=0.6), "y": H - int(64 * s) - h, "f": 0.16, "stage": "far"})

    h = int(450 * s)
    sh = Sheet(tw, h, s)
    base = h - 1
    wy = base - 50 * s
    l0 = tw * 0.25                                                   # where the land begins / là où la terre commence
    blinks = []
    water(sh, 0, l0 + 20 * s, wy, h, s, rng, (70, 60, 76), ((255, 190, 130), (150, 110, 120), (36, 34, 50), (50, 46, 62)), dense=1.5)
    sh.poly([(l0 - 30 * s, h), (l0 - 20 * s, wy + 8 * s), (l0 + 30 * s, base - 30 * s), (tw, base - 30 * s), (tw, h)], (120, 116, 112))
    sh.rect(l0 + 30 * s, base - 30 * s, tw, base - 24 * s, (150, 146, 140))
    deck = wy - 46 * s
    walkway(sh, 20 * s, l0 + 10 * s, deck, wy, s, rng)
    for hx in (70 * s, 330 * s):                                     # the two huts / les deux cabanes
        col = M2.planks(sh, hx, deck - 100 * s, hx + 150 * s, deck - 4 * s, s, rng)
        sh.rect(hx + 126 * s, deck - 100 * s, hx + 150 * s, deck - 4 * s, None, "dark", 140)
        sh.poly([(hx - 14 * s, deck - 98 * s), (hx + 50 * s, deck - 136 * s), (hx + 166 * s, deck - 122 * s), (hx + 166 * s, deck - 98 * s)], shade(col, 0.66), "cast")
        opening(sh, hx + 44 * s, deck - 36 * s, 30 * s, 34 * s, s, rng, col, dict(mood, lamps=1.0), kind="void", soot=0)
        opening(sh, hx + 110 * s, deck - 4 * s, 28 * s, 62 * s, s, rng, col, dict(mood, lamps=0.0), kind="void", soot=0)
        lantern(sh, hx + 134 * s, deck - 74 * s, s, 70)
    gy = base - 30 * s
    x = l0 + 60 * s
    for tw_, th in ((64, 210), (64, 240), (90, 150)):                # tanks / des réservoirs
        tank(sh, x, gy, tw_ * s, th * s, s, rng, (160, 158, 150))
        x += (tw_ + 14) * s
    sh.rect(l0 + 60 * s, gy - 120 * s, x - 14 * s, gy - 114 * s, (124, 60, 50), "cast")
    M2.floodlight(sh, x + 30 * s, gy, 250 * s, s, to=1)
    x += 70 * s
    x += crawler(sh, x, gy, s, rng) + 60 * s
    M2.hangar(sh, x, gy, 330 * s, 150 * s, s, rng, mood)
    x += 370 * s
    M2.floodlight(sh, x, gy, 260 * s, s, to=1)
    rx = x + 260 * s
    nose = rocket(sh, rx, gy, 400 * s, s, rng, mood, blinks)
    M2.floodlight(sh, rx + 190 * s, gy, 240 * s, s, to=-1)
    x = rx + 240 * s
    M2.mast(sh, x, gy, 210 * s, s, blinks)
    x += 50 * s
    if x < tw - 260 * s:
        crawler(sh, x, gy, s, rng)
    stack(sh, tw - 150 * s, gy, s, rng, cols=1, rows=2, w=110, h=44)
    img = sh.finish(rng, mood, depth=0.03, tex=0.8)
    puff(img, [(rx + rng.uniform(-70, 70) * s, gy - rng.uniform(0, 50) * s, rng.uniform(26, 50) * s) for _ in range(9)], (236, 226, 220), 12 * s, 0.5)   # the breath of the tanks
    layers.append({"img": img, "y": H - h - int(36 * s), "f": 0.38, "stage": "mid", "lights": some(rng, sh.lamps, LIGHTS), "blinks": blinks, "stacks": [nose]})
    layers.append(front(tw, H, s, rng, mood, (116, 112, 110), (t_drums, t_crates, t_bags(), t_drums), lip=(146, 142, 136), pools=6, gap=(170, 400), tex=0.9, bump=0.5))
    amb = {"stars": (), "horizon": hz, "sun": sun, "explosions": True, "plane": "heli", "plane_color": (50, 48, 64), "window": (255, 180, 96), "blink": (255, 60, 40),
           "searchlights": [(0.6, 0.8)], "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


# ---------------------------------------------------------------------------- mission 1, under the sea / sous la mer
light("ms3_deep", "cine", sky=[(0.0, (150, 226, 200)), (0.12, (70, 180, 160)), (0.4, (22, 110, 112)), (0.75, (10, 62, 76)), (1.0, (6, 36, 52))],
      sun=(0.42, 0.0), glare=(70, 120, 100), haze=(24, 96, 100), dust=(200, 250, 230), wall=(0.42, 0.66, 0.60), shadow=(40, 84, 96), rim=(150, 236, 210), lamps=0.0,
      sunc=(190, 250, 224), clouds=None, cast=(20, 10), grade=grading(108, 1.2, (0.86, 0), (1.04, 2), (1.02, 4)))
WEED = ((40, 120, 84), (54, 140, 90), (30, 100, 80), (70, 150, 96))
DEEPROCK = ((70, 104, 100), (60, 92, 92), (82, 116, 106), (52, 84, 88))


def kelp(sh, x, base, h, s, rng):
    """A long weed swaying up from the bottom. / Une longue algue qui monte du fond."""
    col = shade(rng.choice(WEED), rng.uniform(0.8, 1.1))
    ph = rng.uniform(0, math.tau)
    pts = [(x + math.sin(ph + i * 0.7) * 9 * s, base - h * i / 12) for i in range(13)]
    sh.line(pts, shade(col, 0.7), 2.6 * s, "cast")
    for i, (px, py) in enumerate(pts[2:]):
        sx = 1 if i % 2 else -1
        sh.poly([(px, py), (px + sx * 16 * s, py - 10 * s), (px + sx * 20 * s, py - 22 * s), (px + sx * 4 * s, py - 12 * s)], col)


def deep(W, H, s, seed=236):
    """Mission 1, the way under the sea: green water lit from above, walls and pillars of rock, the wreck of a ship of
    iron on the bottom, tall weeds. / La mission 1 par le fond : une eau verte éclairée d'en haut, des parois et des
    piliers de roche, l'épave d'un navire de fer posée au fond, de grandes algues."""
    mood = MOODS["ms3_deep"]
    rng, tw = begin(W, s, seed)
    sky, sun, layers, _ = heaven(W, H, s, tw, rng, mood, cover=0, disc=(220, 255, 236), glare=1500)

    h = int(430 * s)                                                 # pillars lost in the water / des piliers perdus dans l'eau
    sh = Sheet(tw, h, s)
    base = h - 1
    x = rng.uniform(10, 120) * s
    while x < tw - 260 * s:
        w = min(tw - x - 10 * s, rng.uniform(220, 420) * s)
        top = crest(x, x + w, rng.uniform(200, 400) * s, base, None, 90 * s, 90 * s, 0.45, rng=rng, step=44 * s)
        cliff(sh, x, x + w, top, base, s, rng, rng.choice(DEEPROCK), strata=False)
        x += w + rng.uniform(80, 320) * s
    layers.append({"img": sh.finish(rng, mood, depth=0.62, blur=1.2, tex=0.5), "y": H - int(40 * s) - h, "f": 0.16, "stage": "far"})

    h = int(450 * s)                                                 # the bottom itself / le fond lui-même
    sh = Sheet(tw, h, s)
    base = h - 1
    fn = hd_bg.periodic(tw, rng, 4, 10 * s)
    floor = lambda x: base - 36 * s + fn(x)
    sh.poly([(0, h)] + [(x, floor(x)) for x in range(0, tw + 1, 8)] + [(tw, h)], (96, 128, 108))
    for k0, k1, hh in ((0.01, 0.17, 420), (0.42, 0.53, 300), (0.75, 0.91, 440)):                    # the walls / les parois
        top = crest(tw * k0, tw * k1, hh * s, base, None, 80 * s, 110 * s, 0.4, rng=rng, step=40 * s)
        cliff(sh, tw * k0, tw * k1, top, base, s, rng, rng.choice(DEEPROCK), cap=WEED, capk=1.6)
    bow_wreck(sh, tw * 0.21, floor(tw * 0.28) + 12 * s, 400 * s, 270 * s, s, rng, ((78, 108, 100), (70, 96, 92), (92, 120, 104), (64, 90, 92), (104, 110, 90)))
    for k in (0.19, 0.38, 0.56, 0.62, 0.68, 0.72, 0.93, 0.97):
        px = tw * k + rng.uniform(-20, 20) * s
        for i in range(rng.randint(2, 4)):
            kelp(sh, px + i * 26 * s, floor(px) + 8 * s, rng.uniform(120, 260) * s, s, rng)
    for _ in range(9):
        px = rng.uniform(0.02, 0.96) * tw
        rock(sh, px, floor(px) + 10 * s, rng.uniform(50, 120) * s, rng.uniform(20, 50) * s, s, rng, rng.choice(DEEPROCK), WEED[1], n=5)
    img = sh.finish(rng, mood, depth=0.05, tex=0.8)
    beams(img, s, rng, 6, (190, 255, 230), 60, lean=-90)
    haze_band(img, int(base - 120 * s), int(base), (20, 90, 96), 0.3)
    layers.append({"img": img, "y": H - h - int(30 * s), "f": 0.38, "stage": "mid"})

    def weeds(sh, x, gy, s, rng):
        for i in range(3):
            kelp(sh, x + i * 22 * s, gy + 8 * s, rng.uniform(40, 80) * s, s, rng)
        return 70 * s
    layers.append(front(tw, H, s, rng, mood, (78, 110, 96), (t_rocks(DEEPROCK, WEED[0]), weeds, t_rocks(DEEPROCK, WEED[2])), h=92, top=0.5, bands=(), gap=(200, 460),
                        tex=0.5, bump=0.2))
    amb = {"stars": (), "horizon": int(H * 0.92), "sun": sun, "explosions": False, "mist": (30, 110, 110), "dust": mood["dust"], "window": (190, 250, 224), "hooks": {}}
    return close(sky, layers, W, tw, mood, amb)


def beach_dusk(W, H, s, seed=231):
    """The shore of mission 1 at sunset. / Le rivage de la mission 1 au couchant."""
    return beach(W, H, s, seed, "dusk")


PLACES = {"ms3_beach": beach, "ms3_dusk": beach_dusk, "ms3_deep": deep, "ms3_night": night_snow, "ms3_harbour": storm_harbour, "ms3_pyramid": desert_pyramid, "ms3_launch": launch_site}
