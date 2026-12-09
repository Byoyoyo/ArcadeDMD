"""Trial: the control panel of a player in the middle of the fight screen, without the stage.

The stick and the four Neo Geo buttons as the player moves them: the ball of the stick leans where it is pushed, a
button lights up while it is held. Over them, the name of the move being done, in gold as the stick follows its
command, DM ! or RATÉ when the game answers. Off unless ARCADEDMD_FIGHT_PAD=1.

Essai : le panneau de commande d'un joueur au milieu de l'écran de combat, sans le décor. Le stick et les quatre
boutons Neo Geo comme le joueur les manie : la boule du stick penche où elle est poussée, un bouton s'allume tant
qu'il est tenu. Au-dessus, le nom du coup en train d'être fait, en doré quand le stick suit sa commande, DM ! ou
RATÉ quand le jeu répond. Coupé sauf avec ARCADEDMD_FIGHT_PAD=1.
"""
import math

from .hd_moves import BTN_COL, GOLD, CREAM, GREY, VEC, SHOW
from .hd_specials import fighter_rows
from .hd_stick import progress, steps_of

IDLE = 2.5          # the panel dims that long after the last input / le panneau s'assombrit après ce temps sans touche
ORDER = "ABCD"
# the buttons of a Neo Geo panel: A lower, B, C and D rising / les boutons d'un panneau Neo Geo, A plus bas
LIFT = {"A": 0.34, "B": 0.0, "C": -0.16, "D": -0.16}


def _mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def doing(moves, sd, game, name, now):
    """The move the player is doing now and its colour, or (None, None).
    / Le coup que le joueur est en train de faire et sa couleur."""
    rows = moves.rows(game, name) if moves is not None else []
    r = sd.result
    if r is not None and now - r[0] < SHOW and 0 <= r[1] < len(rows):     # DM !, SDM !, RATÉ
        return f"{rows[r[1]][0]}  {r[2]}", r[3]
    for got in (sd.attempt and sd.attempt[1:3], sd.live and sd.live[0:2]):   # a desperation move under way first
        if got and 0 <= got[0] < len(rows) and sum(1 for s in got[1] if s == "ok") >= 3:
            return rows[got[0]][0], GOLD
    best, most = None, 2                                          # then a special move, three steps done at least
    for row in fighter_rows(game, name)[0] if isinstance(name, str) else []:
        steps = steps_of(row)
        if row.get("hold") or len(steps) < 2:
            continue
        n = progress(steps, sd.dirs, now)
        if n > most or (n == most and best is not None and n == len(steps)):
            best, most = row, n
    return (str(best.get("name", "")), GOLD) if best else (None, None)


def draw_pad(hd, screen, moves, side, game, name, x0, x1, y0, y1, now, small=False):
    """A player's stick, buttons and move in progress, in the box given. / Le stick, les boutons et le coup en cours."""
    pg, S = hd.pg, hd.S
    sd = moves.sides.get(side) if moves is not None else None
    if sd is None:
        return
    names = game.get("buttons") if isinstance(game, dict) and isinstance(game.get("buttons"), dict) else {}
    last = max(sd.dirs[-1][0] if sd.dirs else -99.0, sd.groups[-1][0] if sd.groups else -99.0)
    wake = 1.0 if now - last < IDLE else max(0.35, 1.0 - (now - last - IDLE) / 0.8)
    d = sd.dirs[-1][1] if sd.dirs else 5
    held = set(sd.prev_btn or ())
    w, h = x1 - x0, y1 - y0
    title, tcol = doing(moves, sd, game, name, now)
    top = y0
    if not small:                                                 # the move in progress over the panel / le coup en cours
        tsize = S(26)
        if title:
            size = hd.fit_size(title, "xbold", tsize, int(w - S(10)), S(14))
            hd.put(screen, hd.text(title, "xbold", size, tcol, glow=0.35), (x0 + x1) / 2, y0 + tsize * 0.55, "center", "middle")
        top = y0 + tsize * 1.15
    # the stick on the left, the four buttons on the right / le stick à gauche, les quatre boutons à droite
    R = min((y1 - top) * 0.36, (w - S(8)) / 6.3)                 # the whole panel holds in its box / tient dans sa boîte
    rb = R * 0.42
    gap = rb * 2.3
    total = 2 * R + R * 0.45 + 3 * gap + 2 * rb
    sx = x0 + (w - total) / 2 + R
    sy = top + (y1 - top) / 2 + R * 0.06
    bx0 = sx + R + R * 0.45 + rb
    ox, oy = x0, y0
    q = 3                                                         # the shapes drawn bigger then brought down: smooth
    key = (int(w), int(h), round(sx - ox, 1), round(sy - oy, 1), round(R, 1), d, tuple(sorted(held)), round(wake, 2))
    cache = hd.__dict__.setdefault("pad_kept", {})               # / les formes en grand puis réduites : bords lisses
    surf = cache.get(key)
    if surf is None:
        if len(cache) > 64:
            cache.clear()
        big = pg.Surface((int(w) * q, int(h) * q), pg.SRCALPHA)

        def P(x, y):
            return int((x - ox) * q), int((y - oy) * q)

        def disc(col, xy, rad, width=0):
            pg.draw.circle(big, col, P(*xy), max(1, int(rad * q)), width * q if width else 0)

        ring = _mix((60, 64, 84), GOLD, 0.5 * wake)
        disc((14, 15, 22, 235), (sx, sy), R)
        disc(ring + (255,), (sx, sy), R, max(2, S(3)))
        for k in (1, 2, 3, 4, 6, 7, 8, 9):                        # the eight ways, notched / les huit directions
            vx, vy = VEC[k]
            n = math.hypot(vx, vy)
            on = k == d and wake > 0.9
            disc((GOLD if on else (70, 76, 96)) + (255,), (sx + vx / n * R * 0.80, sy + vy / n * R * 0.80),
                 max(2, R * (0.10 if on else 0.06)))
        vx, vy = VEC.get(d, (0, 0))
        n = math.hypot(vx, vy) or 1.0
        bx, by = sx + vx / n * R * 0.42, sy + vy / n * R * 0.42
        pg.draw.line(big, (150, 150, 165, 255), P(sx, sy), P(bx, by), max(3, int(R * 0.16)) * q)
        ball = (220, 40, 40) if d != 5 else (170, 40, 40)
        disc(_mix((90, 30, 30), ball, wake) + (255,), (bx, by), R * 0.34)
        disc((255, 255, 255, int(120 * wake)), (bx - R * 0.10, by - R * 0.10), max(2, R * 0.10))
        for i, b in enumerate(ORDER):
            cx, cy = bx0 + i * gap, sy + LIFT[b] * R
            col = BTN_COL[b]
            on = b in held
            if on:
                disc(col + (90,), (cx, cy), rb * 1.45)
            rr = rb * (1.08 if on else 1.0)
            disc(_mix((40, 42, 54), col, 1.0 if on else 0.42 * wake) + (255,), (cx, cy), rr)
            disc((255, 255, 255, 230 if on else int(60 * wake)), (cx, cy), rr, max(1, S(2)))
        surf = cache[key] = pg.transform.smoothscale(big, (int(w), int(h)))
    screen.blit(surf, (int(ox), int(oy)))
    for i, b in enumerate(ORDER):                                 # the letters over them / les lettres par-dessus
        cx, cy = bx0 + i * gap, sy + LIFT[b] * R
        on = b in held
        label = str(names.get(b, b))
        t = hd.text(b, "black", int(rb * 0.95), (20, 20, 26) if on else _mix((90, 94, 110), CREAM, 0.6 * wake), glow=0)
        hd.put(screen, t, cx, cy, "center", "middle")
        if not small and label != b:                              # the game's name under it / son nom dans le jeu dessous
            hd.put(screen, hd.text(label, "xbold", max(S(10), int(rb * 0.62)), CREAM if on else GREY, glow=0),
                   cx, cy + rb * 1.55, "center", "middle")
