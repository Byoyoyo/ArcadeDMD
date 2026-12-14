"""The frames of the big panels of the shoot'em ups (trial): one look per kind of game. Each draws a background under
the panel's content and a frame over it, in the player's colour, lit by what just happened (flash) and beating red
on the last life (danger).

Les cadres des grands panneaux des shoot'em up (essai) : un style par genre de jeu. Chacun dessine un fond sous le
contenu du panneau et un cadre par-dessus, à la couleur du joueur, éclairé par ce qui vient d'arriver et qui bat en
rouge sur la dernière vie.

    cockpit   the war planes (Aero Fighters, 1941 to 19XX, Strikers 1945, U.N. Squadron): a riveted steel plate, cut
              corners, a stencil tab, hazard stripes at the foot / les avions de guerre : une plaque d'acier rivetée
    neon      the bullet hells (Cave, Takumi): black glass, corner brackets of light, a fine grid / les danmaku : verre
              noir, équerres de lumière, une grille fine
    chrome    the Neo Geo space shooters: a bevelled chrome frame, a gloss on the glass / les shoot spatiaux Neo Geo
    gothic    the fantasy ones (Deathsmiles, Guwange, Akai Katana, Dimahoo): a double gold frame with flourishes
              at the corners / les shoot fantastiques : un double cadre doré, des volutes aux coins
"""
import math
import os

COCKPIT = {"1941", "1944", "19xx", "cawing", "s1945p", "sonicwi2", "sonicwi3", "unsquad", "varth", "zedblade", "gigawing",
           "mmatrix", "progear"}
GOTHIC = {"deathsml", "dsmbl", "guwange", "akatana", "dimahoo", "ibara", "ibarablk", "pinkswts"}
CHROME = {"blazstar", "pulstar", "lresort", "lasthope", "alpham2", "androdun", "viewpoin", "gpilots", "preisle2", "ctomaday",
          "ironclad", "forgottn", "ecofghtr", "mazinger", "hotdogst", "feversos", "agallet"}
STYLES = ("cockpit", "neon", "chrome", "gothic")


def style_of(game, opts=None):
    """The look of a game: the one its file names ("big": {"frame": ...}), else by kind. / Le style d'un jeu."""
    forced = os.environ.get("ARCADEDMD_SHMUP_FRAME")                  # trial: one look for all, to compare
    if forced in STYLES:
        return forced
    big = opts.get("big") if isinstance(opts, dict) else None
    if isinstance(big, dict) and big.get("frame") in STYLES:
        return big["frame"]
    g = (game or "").lower()
    if g in COCKPIT:
        return "cockpit"
    if g in GOTHIC:
        return "gothic"
    if g in CHROME:
        return "chrome"
    return "neon"


def _mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def _cut(w, h, c):
    """A rectangle with its corners cut. / Un rectangle aux coins coupés."""
    return [(c, 0), (w - c, 0), (w, c), (w, h - c), (w - c, h), (c, h), (0, h - c), (0, c)]


class Frames:
    def __init__(self, pg, S, cache):
        self.pg, self.S, self.cache = pg, S, cache

    # ------------------------------------------------------------------ backgrounds, kept
    def background(self, style, w, h, side):
        if style == "none":                                            # no frame: the information on the game itself
            key = ("bigbg-none", w, h)
            if key not in self.cache:
                self.cache[key] = self.pg.Surface((w, h), self.pg.SRCALPHA)
            return self.cache[key]
        key = ("bigbg", style, w, h, side)
        bg = self.cache.get(key)
        if bg is None:
            bg = self.cache[key] = getattr(self, "_bg_" + style)(w, h)
        return bg

    def _bg_cockpit(self, w, h):
        pg, S = self.pg, self.S
        s = pg.Surface((w, h), pg.SRCALPHA)
        pg.draw.polygon(s, (30, 34, 32, 255), _cut(w, h, S(30)))
        for i in range(-h, w, S(6)):                                   # brushed metal / métal brossé
            c = 34 + (i * 7919 % 9)
            pg.draw.line(s, (c, c + 4, c + 1, 255), (i, h), (i + h, 0), 1)
        inner = pg.Surface((w - S(36), h - S(36)), pg.SRCALPHA)
        pg.draw.polygon(inner, (10, 13, 12, 255), _cut(w - S(36), h - S(36), S(18)))
        s.blit(inner, (S(18), S(18)))
        for x, y in ((S(10), h / 2), (w - S(10), h / 2), (w / 2, S(9)), (w / 2, h - S(9)), (S(40), S(9)), (w - S(40), S(9)),
                     (S(40), h - S(9)), (w - S(40), h - S(9))):
            pg.draw.circle(s, (88, 92, 86, 255), (int(x), int(y)), S(5))
            pg.draw.circle(s, (150, 156, 146, 255), (int(x - S(1)), int(y - S(1))), S(2))
        return s

    def _bg_neon(self, w, h):
        pg, S = self.pg, self.S
        s = pg.Surface((w, h), pg.SRCALPHA)
        pg.draw.rect(s, (5, 6, 14, 255), s.get_rect(), border_radius=S(10))
        for x in range(0, w, S(24)):                                   # a fine grid / une grille fine
            pg.draw.line(s, (18, 22, 40, 255), (x, 0), (x, h))
        for y in range(0, h, S(24)):
            pg.draw.line(s, (18, 22, 40, 255), (0, y), (w, y))
        for y in range(0, h, S(4)):                                    # scanlines
            pg.draw.line(s, (3, 4, 9, 255), (S(4), y), (w - S(4), y))
        return s

    def _bg_chrome(self, w, h):
        pg, S = self.pg, self.S
        s = pg.Surface((w, h), pg.SRCALPHA)
        r = S(26)
        for i in range(S(14), 0, -1):                                  # the bevel, light at the top / le biseau
            k = i / S(14)
            pg.draw.rect(s, _mix((70, 78, 96), (210, 218, 232), k) + (255,), (S(14) - i, S(14) - i, w - 2 * (S(14) - i), h - 2 * (S(14) - i)),
                         border_radius=r)
        pg.draw.rect(s, (40, 44, 58, 255), (S(14), S(14), w - S(28), h - S(28)), border_radius=r - S(6))
        glass = pg.Surface((w - S(36), h - S(36)), pg.SRCALPHA)
        for y in range(glass.get_height()):
            k = y / glass.get_height()
            pg.draw.line(glass, _mix((22, 26, 48), (6, 8, 18), k) + (255,), (0, y), (glass.get_width(), y))
        mask = pg.Surface(glass.get_size(), pg.SRCALPHA)
        pg.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=r - S(10))
        glass.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MIN)
        s.blit(glass, (S(18), S(18)))
        gloss = pg.Surface((w - S(60), S(60)), pg.SRCALPHA)            # a gloss on the top of the glass
        for y in range(S(60)):
            pg.draw.line(gloss, (255, 255, 255, int(28 * (1 - y / S(60)))), (0, y), (w - S(60), y))
        s.blit(gloss, (S(30), S(22)))
        return s

    def _bg_gothic(self, w, h):
        pg, S = self.pg, self.S
        s = pg.Surface((w, h), pg.SRCALPHA)
        pg.draw.rect(s, (22, 10, 26, 255), s.get_rect(), border_radius=S(16))
        for y in range(h):                                             # a darker heart / un cœur plus sombre
            k = abs(y / h - 0.5) * 2
            pg.draw.line(s, _mix((14, 6, 18), (36, 14, 34), k) + (255,), (S(10), y), (w - S(10), y))
        return s

    # ------------------------------------------------------------------ frames, every image
    def frame(self, scr, style, col, fk, danger, now, side):
        if style == "none":
            return
        getattr(self, "_fr_" + style)(scr, col, fk, danger, now, side)

    def _glow_line(self, scr, col, a, b, width, glow):
        pg = self.pg
        for i in range(3, 0, -1):
            g = pg.Surface(scr.get_size(), pg.SRCALPHA)
            pg.draw.line(g, col + (int(40 * glow / i),), a, b, width + i * self.S(6))
            scr.blit(g, (0, 0))
        pg.draw.line(scr, col, a, b, width)

    def _fr_cockpit(self, scr, col, fk, danger, now, side):
        pg, S = self.pg, self.S
        w, h = scr.get_size()
        width = S(5) + int(S(5) * fk)
        pg.draw.polygon(scr, col, _cut(w, h, S(30)), width)
        stripe_h = S(10)                                               # hazard stripes at the foot, running on danger
        y = h - S(16) - stripe_h
        clip = scr.get_clip()
        scr.set_clip((S(40), y, w - S(80), stripe_h))
        off = int((now * (180 if danger else 30)) % S(28))
        c1 = RED_D if danger else (230, 180, 30)
        for x in range(S(40) - S(28) + off, w - S(40), S(28)):
            pg.draw.polygon(scr, c1, [(x, y + stripe_h), (x + S(14), y + stripe_h), (x + S(14) + stripe_h, y), (x + stripe_h, y)])
        scr.set_clip(clip)
        tab = [(S(26), 0), (S(150), 0), (S(136), S(20)), (S(40), S(20))]  # the stencil tab of the player
        pg.draw.polygon(scr, col, tab)

    def _fr_neon(self, scr, col, fk, danger, now, side):
        pg, S = self.pg, self.S
        w, h = scr.get_size()
        L = S(70) + int(S(40) * fk)
        t = S(5) + int(S(3) * fk)
        glow = 0.8 + 0.6 * fk + (0.5 + 0.5 * math.sin(now * 3)) * 0.4
        g = pg.Surface((w, h), pg.SRCALPHA)
        for i in range(4, 0, -1):                                      # the light of the brackets / le halo des équerres
            a = int(36 * glow / i)
            wd = t + i * S(5)
            for (x, y, dx, dy) in ((0, 0, 1, 1), (w, 0, -1, 1), (0, h, 1, -1), (w, h, -1, -1)):
                pg.draw.line(g, col + (a,), (x, y + dy * S(3)), (x + dx * L, y + dy * S(3)), wd)
                pg.draw.line(g, col + (a,), (x + dx * S(3), y), (x + dx * S(3), y + dy * L), wd)
        scr.blit(g, (0, 0))
        for (x, y, dx, dy) in ((0, 0, 1, 1), (w, 0, -1, 1), (0, h, 1, -1), (w, h, -1, -1)):
            pg.draw.line(scr, _mix(col, (255, 255, 255), 0.5), (x, y + dy * S(3)), (x + dx * L, y + dy * S(3)), t)
            pg.draw.line(scr, _mix(col, (255, 255, 255), 0.5), (x + dx * S(3), y), (x + dx * S(3), y + dy * L), t)
        pg.draw.rect(scr, col, scr.get_rect(), S(1), border_radius=S(10))
        k = (now * 0.5 + (0 if side == "p1" else 0.5)) % 1.0            # a dot of light runs round the frame
        per = 2 * (w + h)
        d = k * per
        px, py = (d, 0) if d < w else ((w, d - w) if d < w + h else ((w - (d - w - h), h) if d < 2 * w + h else (0, h - (d - 2 * w - h))))
        pg.draw.circle(scr, _mix(col, (255, 255, 255), 0.7), (int(px), int(py)), S(5))

    def _fr_chrome(self, scr, col, fk, danger, now, side):
        pg, S = self.pg, self.S
        w, h = scr.get_size()
        width = S(4) + int(S(5) * fk)
        pg.draw.rect(scr, col, (S(16), S(16), w - S(32), h - S(32)), width, border_radius=S(20))
        for x in (S(60), w - S(60)):                                   # two lamps on the bevel / deux voyants
            on = (math.sin(now * 5 + (0 if x < w / 2 else math.pi)) > 0) or fk > 0
            pg.draw.circle(scr, (30, 30, 36), (int(x), S(8)), S(6))
            pg.draw.circle(scr, col if on else _mix(col, (0, 0, 0), 0.7), (int(x), S(8)), S(4))

    def _fr_gothic(self, scr, col, fk, danger, now, side):
        pg, S = self.pg, self.S
        w, h = scr.get_size()
        gold = _mix((214, 170, 80), col, 0.35 if not fk else 0.35 + 0.6 * fk)
        if danger:
            gold = _mix(gold, (230, 40, 40), 0.5 + 0.5 * math.sin(now * 7))
        pg.draw.rect(scr, gold, scr.get_rect(), S(4) + int(S(4) * fk), border_radius=S(16))
        pg.draw.rect(scr, _mix(gold, (0, 0, 0), 0.4), (S(12), S(12), w - S(24), h - S(24)), S(2), border_radius=S(10))
        for (x, y, dx, dy) in ((0, 0, 1, 1), (w, 0, -1, 1), (0, h, 1, -1), (w, h, -1, -1)):   # flourishes
            cx, cy = x + dx * S(26), y + dy * S(26)
            pg.draw.circle(scr, gold, (int(cx), int(cy)), S(10), S(3))
            pg.draw.circle(scr, gold, (int(cx), int(cy)), S(5))
            for i in range(3):
                r = S(18) + i * S(9)
                rect = (int(cx - r), int(cy - r), 2 * r, 2 * r)
                a0 = {(1, 1): -math.pi / 2, (-1, 1): math.pi, (1, -1): 0, (-1, -1): math.pi / 2}[(dx, dy)]
                pg.draw.arc(scr, gold, rect, a0 + 0.25, a0 + math.pi / 2 - 0.25, S(2))
        dx = w / 2
        pg.draw.polygon(scr, gold, [(dx, -S(2)), (dx + S(16), S(12)), (dx, S(26)), (dx - S(16), S(12))])
        pg.draw.polygon(scr, _mix(gold, (255, 255, 255), 0.5), [(dx, S(4)), (dx + S(8), S(12)), (dx, S(20)), (dx - S(8), S(12))])


RED_D = (230, 40, 30)
