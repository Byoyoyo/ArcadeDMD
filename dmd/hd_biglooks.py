"""Other ways to lay the shoot'em ups' information (trial, ARCADEDMD_SHMUP_LOOK): floating on the game with its edge
darkened, panels of frosted glass that let the game through, a strip at the foot over the whole width, or a round
dial per player. The same events move them as the framed panels.

D'autres façons de poser les infos des shoot'em up (essai) : à même le jeu au bord assombri, des panneaux de verre
dépoli qui laissent voir le jeu, un bandeau en bas sur toute la largeur, ou un cadran rond par joueur. Les mêmes
événements les font bouger que les panneaux encadrés.
"""
import math

from .i18n import tr

GOLD = (255, 214, 120)
RED = (255, 64, 44)
CREAM = (238, 228, 208)
WHITE = (255, 255, 255)
BOMB = ((230, 50, 40), (70, 120, 255))


def _n(v):
    if isinstance(v, bool):
        return int(v)
    return v if isinstance(v, (int, float)) else None


def _mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


class BigLooks:

    def bh_look(self):
        from .hd_bighud import look
        return look()

    # ------------------------------------------------------------------ what moves every look
    def bh_motion(self, vals, side, now, amp=18):
        """The blow (shake) and the swell (scale) of a player's information. / Le coup et le gonflement."""
        S = self.S
        a = self.bh_a[side]
        t0, sh = a["shake"]
        k = now - t0
        dx = dy = 0
        if k < 0.55:
            d = (1 - k / 0.55) ** 2 * sh
            dx = int(math.sin(k * 70) * S(amp) * d)
            dy = int(math.cos(k * 53) * S(amp / 2) * d)
        pt, pk = a["pulse"]
        kp = now - pt
        z = 1.0 + (pk * math.exp(-kp * 5) * math.cos(kp * 16) if kp < 0.9 else 0.0)
        lives = _n(vals.get("lives" + ("_p2" if side == "p2" else "")))
        if lives is not None and int(lives) == 1 and self.bh_here(vals, side):
            z += 0.015 + 0.015 * math.sin(now * 7)
        return dx, dy, z

    def bh_here(self, vals, side):
        return self.p2_in(vals) if side == "p2" else self.p1_in(vals)

    def bh_colour(self, vals, side, now):
        """The player's colour, lit by what just happened, red and beating on the last life. / La couleur du joueur."""
        a = self.bh_a[side]
        acc = self.ACC[side]
        lives = _n(vals.get("lives" + ("_p2" if side == "p2" else "")))
        col = acc
        if lives is not None and int(lives) == 1 and self.bh_here(vals, side):
            col = _mix(acc, RED, 0.5 + 0.5 * math.sin(now * 7))
        fk = max(0.0, 1 - (now - a["flash"][0]) / 0.45)
        if fk > 0:
            col = _mix(col, a["flash"][1], fk)
        return col, fk

    def bh_small(self, key, img, k):
        """A smaller copy of an icon, kept. / Une copie réduite d'une icône, gardée."""
        s = self.imgs.get(key)
        if s is None:
            w, h = img.get_size()
            s = self.imgs[key] = self.pg.transform.smoothscale(img, (max(1, int(w * k)), max(1, int(h * k))))
        return s

    def bh_bomb_img(self):
        from .hd_games3 import bomb_icon_draw
        return self.img(("bigbomb",) + BOMB, self.S(46), self.S(72), bomb_icon_draw(*BOMB))

    # ------------------------------------------------------------------ floating, frosted glass
    def bh_vignette(self, screen, side, pw_):
        """The game darkened towards the edge, so the information reads on it. / Le jeu assombri vers le bord."""
        S, pg, H = self.S, self.pg, self.H
        w = pw_ + S(90)
        key = ("bigvignette", side, w)
        v = self.imgs.get(key)
        if v is None:
            v = self.imgs[key] = pg.Surface((w, H), pg.SRCALPHA)
            for x in range(w):
                k = x / w if side == "p2" else 1 - x / w
                pg.draw.line(v, (2, 3, 8, int(225 * k ** 0.7)), (x, 0), (x, H))
        screen.blit(v, (self.W - w if side == "p2" else 0, 0))

    def bh_glass(self, screen, side, pw_, ph_, now):
        """Frosted glass: the game behind, blurred and darkened, a light edge and a gloss. / Du verre dépoli."""
        S, pg, W = self.S, self.pg, self.W
        x0 = W - S(12) - pw_ if side == "p2" else S(12)
        y0 = S(12)
        sub = screen.subsurface((x0, y0, pw_, ph_)).copy()
        small = pg.transform.smoothscale(sub, (max(1, pw_ // 14), max(1, ph_ // 14)))
        blur = pg.transform.smoothscale(small, (pw_, ph_)).convert_alpha()
        blur.fill((120, 124, 140), special_flags=pg.BLEND_RGB_MULT)
        mask = self.imgs.get(("glassmask", pw_, ph_))
        if mask is None:
            mask = self.imgs[("glassmask", pw_, ph_)] = pg.Surface((pw_, ph_), pg.SRCALPHA)
            pg.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=S(28))
        blur.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MIN)
        screen.blit(blur, (x0, y0))
        edge = self.imgs.get(("glassedge", pw_, ph_))
        if edge is None:
            edge = self.imgs[("glassedge", pw_, ph_)] = pg.Surface((pw_, ph_), pg.SRCALPHA)
            pg.draw.rect(edge, (255, 255, 255, 70), edge.get_rect(), S(2), border_radius=S(28))
            for y in range(S(70)):
                pg.draw.line(edge, (255, 255, 255, int(26 * (1 - y / S(70)))), (S(20), S(4) + y), (pw_ - S(20), S(4) + y))
        screen.blit(edge, (x0, y0))

    # ------------------------------------------------------------------ the strip at the foot
    def bh_strip(self, screen, vals, side, now):
        """A strip at the foot over the whole width, each player on his half: the game keeps all the rest.
        / Un bandeau en bas sur toute la largeur, chaque joueur sur sa moitié : le jeu garde tout le reste."""
        S, W, H, pg, hd = self.S, self.W, self.H, self.pg, self.hd
        right = side == "p2"
        suf = "_p2" if right else ""
        a = self.bh_a[side]
        sh = S(128)
        y0 = H - sh
        key = ("bigstrip", W, sh)
        band = self.imgs.get(key)
        if band is None:
            band = self.imgs[key] = pg.Surface((W, sh + S(50)), pg.SRCALPHA)
            for y in range(sh + S(50)):
                k = min(1.0, y / S(50))
                pg.draw.line(band, (4, 5, 12, int(240 * k ** 1.4)), (0, y), (W, y))
        if side == "p1":
            screen.blit(band, (0, y0 - S(50)))
        dx, dy, z = self.bh_motion(vals, side, now, 12)
        hw = W // 2 - S(150)                                           # the credits keep the middle / les crédits gardent le milieu
        half = pg.Surface((hw, sh), pg.SRCALPHA)
        col, fk = self.bh_colour(vals, side, now)
        if fk > 0:
            half.fill(tuple(int(c * 0.22 * fk) for c in col) + (int(120 * fk),))
        pg.draw.rect(half, col, (S(16), 0, hw - S(32), S(6) + int(S(4) * fk)), border_radius=S(3))
        if not self.bh_here(vals, side):
            word, wc = self.invite(vals, now)
            hd.put(half, hd.text(word, "stencil", S(60), wc, glow=0.6), hw / 2, sh / 2 + S(4), "center", "middle",
                   alpha=0.65 + 0.35 * (0.5 + 0.5 * math.sin(now * 4)))
        else:
            hd.put(half, hd.text("1P" if side == "p1" else "2P", "black", S(36), self.ACC[side], glow=0.4), S(28), S(20), "left", "top")
            got = self.bh_score_now(vals, side, suf, now)
            if got is not None:
                shown, k, big = got
                hd.put(half, hd.text(str(shown), "black", S(84), (255, 236, 160) if k > 0.6 else (255, 186, 52), glow=0.3 + 0.5 * k),
                       S(96), S(64), "left", "middle", scale=1 + (0.22 if big else 0.08) * k)
            x = S(440)
            lv = _n(vals.get("lives" + suf))
            if lv is not None:                                         # the lives, on the top row
                icon = self.bh_small(("striplife", side), self.bh_life_icon(side, vals), 0.6)
                n = int(max(0, lv))
                kl = now - a["life_lost"][0]
                for j in range(min(n, 3)):
                    half.blit(icon, (int(x + j * S(52)), S(16) + int(math.sin(now * 3 + j) * S(2))))
                if n > 3 or n == 0:
                    self.text(half, f"x{n}", x + min(n, 3) * S(52) + S(6), S(18), 40, WHITE if n else RED, glow=0.3)
                if kl < 0.7:
                    self.bh_burst(half, x + min(n, 2) * S(52) + S(26), S(38), kl / 0.7, (255, 120, 60), S(10), S(60), 10)
            bo = _n(vals.get("bombs" + suf))
            if bo is not None:                                         # the bombs, on the bottom row
                bimg = self.bh_small(("stripbomb",), self.bh_bomb_img(), 0.62)
                n = int(max(0, bo))
                shown_b = n if n <= 6 else 1
                kb = max(0.0, 1 - (now - a["bomb_out"][0]) / 0.5)
                for j in range(shown_b):
                    half.blit(bimg, (int(x + j * S(34)), S(72) - int(S(8) * kb)))
                if n > 6 or n == 0:
                    self.text(half, f"x{n}", x + shown_b * S(34) + S(6), S(74), 40, WHITE if n else RED, glow=0.3)
            px = S(650)
            pw = _n(vals.get("power" + suf))
            en = None
            for kk in ("energy", "health"):
                if _n(vals.get(kk + suf)) is not None:
                    en = kk
            if pw is not None:                                         # the power, small cases on the right
                try:
                    lit, top = self.power_cases(vals, side, pw)
                except Exception:
                    lit, top = int(pw), None
                self.text(half, tr("PUISS.", "POWER"), px, S(18), 20, CREAM, key="xbold", glow=0)
                if top and 0 < top <= 8:
                    cw = int((hw - px - S(30)) / top) - S(6)
                    for j in range(top):
                        c = (255, 206, 60) if j < lit else (52, 42, 26)
                        if lit >= top:
                            w_ = 0.5 + 0.5 * math.sin(now * 8 - j)
                            c = (255, int(206 + 40 * w_), int(60 + 150 * w_))
                        pg.draw.rect(half, c, (int(px + j * (cw + S(6))), S(44), cw, S(26)), border_radius=S(5))
                    if lit >= top:
                        self.text(half, "MAX", px, S(76), 36, GOLD, key="black", glow=0.5, scale=1 + 0.06 * math.sin(now * 10))
                else:
                    self.text(half, f"Lv {int(pw)}", px, S(44), 44, GOLD, glow=0.3)
            elif en:
                top = _n(self.tops.get(en + suf)) or 100
                k = max(0.0, min(1.0, _n(vals.get(en + suf)) / top)) if top else 0.0
                self.text(half, tr("ÉNERGIE", "ENERGY"), px, S(18), 20, CREAM, key="xbold", glow=0)
                pg.draw.rect(half, (40, 16, 16), (px, S(48), hw - px - S(30), S(30)), border_radius=S(6))
                pg.draw.rect(half, (80, 220, 110) if k > 0.3 else RED, (px, S(48), int((hw - px - S(30)) * k), S(30)), border_radius=S(6))
        if abs(z - 1) > 0.004:
            img = pg.transform.smoothscale(half, (int(hw * z), int(sh * z)))
        else:
            img = half
        iw, ih = img.get_size()
        screen.blit(img, ((W - hw if right else 0) + (hw - iw) // 2 + dx, H - ih + dy))

    # ------------------------------------------------------------------ the round dial
    def bh_dial(self, screen, vals, side, now, glass=False):
        """A round dial per player: the score in the heart, the lives and bombs under it, the shot's power (or the
        energy) on the outer ring, ticks turning. / Un cadran rond par joueur : le score au cœur, la puissance autour."""
        S, W, H, pg, hd = self.S, self.W, self.H, self.pg, self.hd
        right = side == "p2"
        suf = "_p2" if right else ""
        a = self.bh_a[side]
        R = S(214)
        size = 2 * R + S(16)
        surf = self.imgs.get(("bigdial", side, size))
        if surf is None:
            surf = self.imgs[("bigdial", side, size)] = pg.Surface((size, size), pg.SRCALPHA)
        surf.fill((0, 0, 0, 0))
        c = size / 2
        col, fk = self.bh_colour(vals, side, now)
        if glass:                                                      # frosted glass: the game through it, blurred
            cx0 = W - S(18) - size if right else S(18)
            y0 = int(H / 2 - size / 2)
            box = pg.Rect(cx0, y0, size, size).clip(screen.get_rect())
            if box.w > 4 and box.h > 4:
                sub = screen.subsurface(box).copy()
                small = pg.transform.smoothscale(sub, (max(1, box.w // 14), max(1, box.h // 14)))
                blur = pg.transform.smoothscale(small, (box.w, box.h))
                blur.fill((118, 122, 140), special_flags=pg.BLEND_RGB_MULT)
                disc = pg.Surface((size, size), pg.SRCALPHA)
                disc.blit(blur, (box.x - cx0, box.y - y0))
                mask = self.imgs.get(("glassdisc", size))
                if mask is None:
                    mask = self.imgs[("glassdisc", size)] = pg.Surface((size, size), pg.SRCALPHA)
                    pg.draw.circle(mask, (255, 255, 255, 255), (int(c), int(c)), R)
                disc.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MIN)
                surf.blit(disc, (0, 0))
            shine = self.imgs.get(("glassshine", size))
            if shine is None:
                shine = self.imgs[("glassshine", size)] = pg.Surface((size, size), pg.SRCALPHA)
                pg.draw.circle(shine, (255, 255, 255, 60), (int(c), int(c)), R, S(2))
                for i in range(S(40)):                                 # a curved gloss on the top of the glass
                    pg.draw.arc(shine, (255, 255, 255, int(30 * (1 - i / S(40)))), (int(c - R + S(30) + i), int(c - R + S(20) + i),
                                int(2 * R - S(60) - 2 * i), int(2 * R - S(60) - 2 * i)), math.radians(30), math.radians(150), 2)
            surf.blit(shine, (0, 0))
        else:
            pg.draw.circle(surf, (6, 8, 16, 238), (int(c), int(c)), R)
        pg.draw.circle(surf, col, (int(c), int(c)), R, S(5) + int(S(5) * fk))
        turn = now * 0.35 + max(0.0, 1 - (now - a["flash"][0]) / 0.6) * 1.5
        for i in range(48):                                            # the ticks, turning / les graduations qui tournent
            ang = turn + i * math.tau / 48
            r0, r1 = R - S(46), R - S(38 if i % 4 else 30)
            pg.draw.line(surf, _mix(col, (0, 0, 0), 0.55), (c + math.cos(ang) * r0, c + math.sin(ang) * r0),
                         (c + math.cos(ang) * r1, c + math.sin(ang) * r1), S(2))
        if not self.bh_here(vals, side):
            word, wc = self.invite(vals, now)
            for i, part in enumerate(word.split(" ", 1) if " " in word else [word]):
                hd.put(surf, hd.text(part, "stencil", S(56), wc, glow=0.6), c, c + (i - 0.5) * S(62), "center", "middle",
                       alpha=0.65 + 0.35 * (0.5 + 0.5 * math.sin(now * 4)))
        else:
            ring = []                                                  # the outer ring: the power, else the energy
            pw = _n(vals.get("power" + suf))
            if pw is not None:
                try:
                    lit, top = self.power_cases(vals, side, pw)
                except Exception:
                    lit, top = int(pw), None
                if top and 0 < top <= 12:
                    full = lit >= top
                    for j in range(top):
                        cc = (255, 206, 60) if j < lit else (48, 40, 26)
                        if full:
                            w_ = 0.5 + 0.5 * math.sin(now * 8 - j)
                            cc = (255, int(206 + 40 * w_), int(60 + 150 * w_))
                        ring.append((j / top, (j + 0.86) / top, cc))
            for kk in ("energy", "health"):
                ev = _n(vals.get(kk + suf))
                if ev is not None and not ring:
                    top = _n(self.tops.get(kk + suf)) or 100
                    k = max(0.0, min(1.0, ev / top)) if top else 0.0
                    ring.append((0.0, 1.0, (40, 18, 18)))
                    ring.append((0.0, k, (80, 220, 110) if k > 0.3 else (RED if int(now * 6) % 2 else (255, 150, 40))))
            a0, span = math.radians(135), math.radians(270)            # from bottom left, round the top, to bottom right
            for f0, f1, cc in ring:
                pts_o, pts_i = [], []
                steps = max(2, int((f1 - f0) * 40))
                for i in range(steps + 1):
                    ang = a0 + span * (f0 + (f1 - f0) * i / steps)
                    pts_o.append((c + math.cos(ang) * (R - S(10)), c + math.sin(ang) * (R - S(10))))
                    pts_i.append((c + math.cos(ang) * (R - S(30)), c + math.sin(ang) * (R - S(30))))
                pg.draw.polygon(surf, cc, pts_o + pts_i[::-1])
            if ring and pw is not None:
                try:
                    lit, top = self.power_cases(vals, side, pw)
                except Exception:
                    lit, top = 0, None
                if top and lit >= top:
                    km = max(0.0, 1 - (now - a["max_t"]) / 0.5)
                    hd.put(surf, hd.text("MAX", "black", S(40), GOLD, glow=0.5 + 0.5 * km), c, c + R - S(40), "center", "middle",
                           scale=1 + 0.06 * math.sin(now * 10) + 0.8 * km)
            hd.put(surf, hd.text("1P" if side == "p1" else "2P", "black", S(34), self.ACC[side], glow=0.4), c, c - S(128), "center", "middle")
            got = self.bh_score_now(vals, side, suf, now)
            if got is not None:
                shown, k, big = got
                txt = hd.text(str(shown), "black", S(78), (255, 236, 160) if k > 0.6 else (255, 186, 52), glow=0.3 + 0.5 * k)
                sc = 1 + (0.22 if big else 0.08) * k
                sc = min(sc, (R * 1.5) / max(1, txt["w"]))
                hd.put(surf, txt, c, c - S(58), "center", "middle", scale=sc)
            lv = _n(vals.get("lives" + suf))
            if lv is not None:
                icon = self.bh_small(("diallife", side), self.bh_life_icon(side, vals), 0.58)
                n = int(max(0, lv))
                m = min(n, 4)
                iw = icon.get_width() + S(6)
                for j in range(m):
                    surf.blit(icon, (int(c - m * iw / 2 + j * iw), int(c + S(6) + math.sin(now * 3 + j) * S(2))))
                if n > 4 or n == 0:
                    self.text(surf, f"x{n}", c + m * iw / 2 + S(4), c + S(10), 38, WHITE if n else RED, glow=0.3)
                kl = now - a["life_lost"][0]
                if kl < 0.7:
                    self.bh_burst(surf, c, c + S(30), kl / 0.7, (255, 120, 60), S(20), S(150), 14)
            bo = _n(vals.get("bombs" + suf))
            if bo is not None:
                bimg = self.bh_small(("dialbomb",), self.bh_bomb_img(), 0.58)
                n = int(max(0, bo))
                m = n if n <= 6 else 1
                bw = bimg.get_width() + S(4)
                kb = max(0.0, 1 - (now - a["bomb_out"][0]) / 0.5)
                for j in range(m):
                    surf.blit(bimg, (int(c - m * bw / 2 + j * bw), int(c + S(70) - S(8) * kb)))
                if n > 6 or n == 0:
                    self.text(surf, f"x{n}", c + m * bw / 2 + S(4), c + S(74), 38, WHITE if n else RED, glow=0.3)
        dx, dy, z = self.bh_motion(vals, side, now)
        img = pg.transform.smoothscale(surf, (int(size * z), int(size * z))) if abs(z - 1) > 0.004 else surf
        iw = img.get_width()
        cx = W - S(18) - size / 2 if right else S(18) + size / 2
        screen.blit(img, (int(cx - iw / 2) + dx, int(H / 2 - iw / 2) + dy))

    # ------------------------------------------------------------------ the fighter's head-up display
    def bh_hud(self, screen, vals, side, now):
        """A fighter's head-up display: green lines of light straight on the game, no plate under them; the score in a
        reading box, the lives as chevrons, the bombs as missiles with their count, the power as a ladder that climbs.
        / Le viseur tête haute d'un chasseur : des traits de lumière verte à même le jeu, sans fond."""
        S, W, H, pg, hd = self.S, self.W, self.H, self.pg, self.hd
        right = side == "p2"
        suf = "_p2" if right else ""
        a = self.bh_a[side]
        G = (110, 255, 150)
        col, fk = self.bh_colour(vals, side, now)
        lives = _n(vals.get("lives" + suf))
        danger = lives is not None and int(lives) == 1 and self.bh_here(vals, side)
        g = _mix(G, RED, 0.5 + 0.5 * math.sin(now * 7)) if danger else (_mix(G, (255, 255, 255), fk) if fk else G)
        flick = 0.85 + 0.15 * (0.5 + 0.5 * math.sin(now * 37)) * (0.5 + 0.5 * math.sin(now * 13))
        pw_, ph_ = S(520), H - S(30)
        layer = pg.Surface((pw_, ph_), pg.SRCALPHA)
        for (x, y, dx, dy) in ((0, 0, 1, 1), (pw_, 0, -1, 1), (0, ph_, 1, -1), (pw_, ph_, -1, -1)):   # the brackets
            xx, yy = x - (1 if dx < 0 else 0), y - (1 if dy < 0 else 0)
            pg.draw.line(layer, g, (xx, yy), (xx + dx * S(60), yy), S(4))
            pg.draw.line(layer, g, (xx, yy), (xx, yy + dy * S(60)), S(4))
        if not self.bh_here(vals, side):
            word, _ = self.invite(vals, now)
            for i, part in enumerate(word.split(" ", 1)):
                hd.put(layer, hd.text(part, "stencil", S(60), G, glow=0.8), pw_ / 2, ph_ / 2 + (i - 0.5) * S(66), "center", "middle",
                       alpha=0.6 + 0.4 * (0.5 + 0.5 * math.sin(now * 4)))
        else:
            hd.put(layer, hd.text(("PILOTE 1" if side == "p1" else "PILOTE 2"), "xbold", S(24), g, glow=0.6), S(30), S(22), "left", "top")
            got = self.bh_score_now(vals, side, suf, now)
            if got is not None:                                        # the score in its reading box
                shown, k, big = got
                txt = hd.text(str(shown), "black", S(92), _mix(g, (255, 255, 255), 0.35 * k), glow=0.8)
                sc = 1 + (0.2 if big else 0.06) * k
                bw = min(pw_ - S(60), int(txt["w"] * sc) + S(40))
                pg.draw.rect(layer, g, (pw_ - S(30) - bw, S(52), bw, S(104)), S(3))
                pg.draw.polygon(layer, g, [(pw_ - S(30) - bw - S(18), S(104)), (pw_ - S(30) - bw - S(2), S(92)), (pw_ - S(30) - bw - S(2), S(116))])
                hd.put(layer, txt, pw_ - S(50), S(104), "right", "middle", scale=sc)
            y = S(186)
            if lives is not None:                                      # the lives, chevrons
                n = int(max(0, lives))
                kl = now - a["life_lost"][0]
                hd.put(layer, hd.text(tr("VIES", "LIVES"), "xbold", S(22), g, glow=0.6), S(30), y, "left", "top")
                for j in range(min(n, 6)):
                    x = S(130) + j * S(46)
                    pg.draw.lines(layer, g, False, [(x, y + S(34)), (x + S(18), y + S(6)), (x + S(36), y + S(34))], S(5))
                if n > 6 or n == 0:
                    hd.put(layer, hd.text(f"x{n}", "black", S(40), g if n else RED, glow=0.6), S(130) + min(n, 6) * S(46) + S(6), y + S(20),
                           "left", "middle")
                if kl < 0.7:
                    self.bh_burst(layer, S(130) + min(n, 5) * S(46) + S(18), y + S(20), kl / 0.7, (255, 120, 60), S(10), S(70), 10)
            bo = _n(vals.get("bombs" + suf))
            if bo is not None:                                         # the bombs, missiles under the wing
                y += S(76)
                n = int(max(0, bo))
                kb = max(0.0, 1 - (now - a["bomb_out"][0]) / 0.5)
                hd.put(layer, hd.text("BOMB", "xbold", S(22), g, glow=0.6), S(30), y, "left", "top")
                for j in range(min(n, 7)):
                    x = S(130) + j * S(40)
                    yy = y - int(S(10) * kb) if j == n - 1 else y
                    pg.draw.rect(layer, g, (x, yy + S(4), S(14), S(36)), S(3), border_radius=S(6))
                    pg.draw.line(layer, g, (x - S(4), yy + S(40)), (x + S(18), yy + S(40)), S(3))
                hd.put(layer, hd.text(f"{n:02d}", "black", S(40), g if n else RED, glow=0.6), pw_ - S(40), y + S(22), "right", "middle")
            pw = _n(vals.get("power" + suf))
            if pw is not None:                                         # the power, a ladder that climbs
                y += S(76)
                try:
                    lit, top = self.power_cases(vals, side, pw)
                except Exception:
                    lit, top = int(pw), None
                hd.put(layer, hd.text("PWR", "xbold", S(22), g, glow=0.6), S(30), y, "left", "top")
                if top and 0 < top <= 8:
                    for j in range(top):
                        x = S(130) + j * S(46)
                        hh = S(14) + j * S(5)
                        if j < lit:
                            pg.draw.rect(layer, g, (x, y + S(42) - hh, S(34), hh))
                        else:
                            pg.draw.rect(layer, g, (x, y + S(42) - hh, S(34), hh), S(2))
                    if lit >= top:
                        km = max(0.0, 1 - (now - a["max_t"]) / 0.5)
                        hd.put(layer, hd.text("MAX", "black", S(40), g, glow=0.9), pw_ - S(40), y + S(22), "right", "middle",
                               scale=1 + 0.06 * math.sin(now * 10) + 0.8 * km)
        for yy in range(0, ph_, S(4)):                                 # the lines of the projection / les lignes de projection
            pg.draw.line(layer, (0, 0, 0, 0), (0, yy), (pw_, yy))
        layer.set_alpha(int(255 * flick))
        dx, dy, z = self.bh_motion(vals, side, now)
        img = pg.transform.smoothscale(layer, (int(pw_ * z), int(ph_ * z))) if abs(z - 1) > 0.004 else layer
        iw, ih = img.get_size()
        self.bh_vignette(screen, side, S(470))
        x0 = W - S(16) - iw if right else S(16)
        screen.blit(img, (x0 + dx, S(15) + (ph_ - ih) // 2 + dy))
