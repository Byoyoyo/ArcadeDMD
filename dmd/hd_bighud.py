"""The shoot'em ups with the game's information in big (trial, ARCADEDMD_SHMUP_BIG=1): a panel for each player with
the score, the lives and the bombs as big icons, the shot's power, the energy or the combo when the game gives them;
in the middle the stage, and the boss with WARNING over the whole screen and its life, when the game file reads them.
A bomb shakes the screen. Nothing is shown that the game does not give.

Les shoot'em up avec les infos du jeu en gros (essai) : un panneau par joueur avec le score, les vies et les bombes en
grosses icônes, la puissance du tir, l'énergie ou le combo quand le jeu les donne ; au milieu le stage, et le boss avec
WARNING sur tout l'écran et sa vie, quand le fichier du jeu les lit. Une bombe fait trembler l'écran. Rien n'est
montré que le jeu ne donne pas.
"""
import math
import os

from .i18n import tr

GOLD = (255, 214, 120)                      # the colours of hd_games / les couleurs de hd_games
RED = (255, 64, 44)
CREAM = (238, 228, 208)
WHITE = (255, 255, 255)
BOMB = ((230, 50, 40), (70, 120, 255))      # bomb and frame of its icon / bombe et cadre de son icône
WARN_FOR = 2.4                              # seconds of WARNING / durée du WARNING
CLEAR_FOR = 3.4                             # seconds of the account of a stage / durée du bilan d'un stage


def enabled():
    return os.environ.get("ARCADEDMD_SHMUP_BIG") == "1"


def _n(v):
    if isinstance(v, bool):
        return int(v)
    return v if isinstance(v, (int, float)) else None


class BigHud:
    """Mixed into the shoot'em up scenes (BlazingStarScene). / Mêlé aux scènes de shoot'em up."""

    def bh_setup(self):
        self.bh_on = enabled() and not getattr(self, "BIG_HUD", False)   # DoDonPachi has its own big panels
        self.bh_stage_at = {}                  # score and lives of each player as the stage started
        self.bh_warn_t = -99.0
        self.bh_boss_hit = -99.0
        self.bh_clear_t = -99.0
        self.bh_clear_data = None
        self.bh_bomb = {"p1": -99.0, "p2": -99.0}

    # ------------------------------------------------------------------ what happens
    def bh_stage_key(self):
        """The value that holds the stage: "stage", or the one the game file names ("big": {"stage": ...})."""
        opt = self.hd_opts.get("big") if isinstance(getattr(self, "hd_opts", None), dict) else None
        if isinstance(opt, dict) and isinstance(opt.get("stage"), str):
            return opt["stage"]
        return "stage"

    def bh_events(self, vals, now):
        """The stage, the boss, the end of a stage and the bombs. / Le stage, le boss, la fin de stage, les bombes."""
        ch = self.changed(vals, "boss_hp")
        if ch:
            was, hp = _n(ch[0]) or 0, _n(ch[1]) or 0
            if was <= 0 < hp:                                          # WARNING: the boss comes, the whole screen says it
                self.bh_warn_t = now
                self.fx.shake(14, 2.6)
                self.fx.flash((255, 40, 30), 0.55, 0.5)
            elif was > 0 >= hp:                                        # the boss falls: a big blast, the screen shakes
                self.slam(tr("BOSS DÉTRUIT", "BOSS DESTROYED"), GOLD, now, 2.0)
                self.fx.shake(22, 1.4)
                self.fx.flash((255, 240, 200), 0.8, 0.5)
                for i in range(6):
                    self.fx.later(0.12 * i, self.fx.explosion, self.W / 2 + self.rng.uniform(-260, 260) * self.S(1),
                                  self.S(200) + self.rng.uniform(-80, 80) * self.S(1), 1.4, False)
            elif hp < was:
                self.bh_boss_hit = now
        for side, suf in (("p1", ""), ("p2", "_p2")):                  # a bomb spent shakes the whole screen
            ch = self.changed(vals, "bombs" + suf)
            lives = self.changed(vals, "lives" + suf)
            if ch and ch[1] < ch[0] and not (lives and lives[1] < lives[0]) and vals.get(side + "_mode") in (1, None):
                self.bh_bomb[side] = now
                self.fx.later(0.35, self.fx.shake, 20, 1.3)
                self.fx.later(0.4, self.fx.flash, (255, 230, 180), 0.35, 0.3)
        ch = self.changed(vals, "stage_clear")
        if ch and (_n(ch[1]) or 0) > 0:
            rows = []
            for side in ("p1", "p2"):
                if side == "p2" and not self.p2_in(vals):
                    continue
                suf = "" if side == "p1" else "_p2"
                at = self.bh_stage_at.get(side, {})
                sc, lv, bo = _n(vals.get("score" + suf)), _n(vals.get("lives" + suf)), _n(vals.get("bombs" + suf))
                gain = (sc - at["score"]) if sc is not None and at.get("score") is not None else None
                lost = max(0, at["lives"] - lv) if lv is not None and at.get("lives") is not None else None
                rows.append((side, gain, bo, lost))
            self.bh_clear_data = (_n(vals.get(self.bh_stage_key())), rows)
            self.bh_clear_t = now
        ch = self.changed(vals, self.bh_stage_key())
        if ch and (_n(ch[1]) or 0) > 0:
            self.slam(f"STAGE {int(ch[1])}", GOLD, now + (CLEAR_FOR if now - self.bh_clear_t < CLEAR_FOR else 0), 1.8)
            self.bh_mark_stage(vals)
        if not self.bh_stage_at and self.p1_in(vals):
            self.bh_mark_stage(vals)

    def bh_mark_stage(self, vals):
        for side in ("p1", "p2"):
            suf = "" if side == "p1" else "_p2"
            self.bh_stage_at[side] = {"score": _n(vals.get("score" + suf)), "lives": _n(vals.get("lives" + suf))}

    # ------------------------------------------------------------------ drawing
    def bh_life_icon(self, side, vals):
        """The player's plane, from the scene when it draws one, else a fighter seen from above."""
        S, pg = self.S, self.pg
        try:
            kind = self.kind(vals, side) if hasattr(self, "kind") else None
        except Exception:
            kind = None
        key = ("biglife", side, kind)
        icon = self.imgs.get(key)
        if icon is None:
            from .hd_games import draw_img
            fn = None
            if hasattr(self, "plane_fn"):
                try:
                    fn = self.plane_fn(side, kind)
                except Exception:
                    fn = None
            if fn is None:
                from .hd_games3 import jet_draw
                fn = jet_draw("hornet", (226, 232, 246), self.ACC[side])
            icon = self.hd._surf(draw_img(S(84), S(70), fn))
            icon.fill((220, 228, 240, 0), special_flags=pg.BLEND_RGBA_MAX)
            self.imgs[key] = icon
        return icon

    def bh_rows(self, vals, suf):
        """What the panel shows, in this order, the first three the game gives. / Ce que montre le panneau."""
        out = []
        if _n(vals.get("lives" + suf)) is not None:
            out.append("lives")
        if _n(vals.get("bombs" + suf)) is not None:
            out.append("bombs")
        if _n(vals.get("power" + suf)) is not None:
            out.append("power")
        for k in ("energy", "health"):
            if _n(vals.get(k + suf)) is not None:
                out.append(k)
                break
        for k in ("combo", "hits"):
            if _n(vals.get(k + suf)) is not None:
                out.append(k)
                break
        return out[:3]

    def bh_panel(self, screen, eng, vals, side, now):
        from .hd_games3 import bomb_icon_draw
        S, W, H, pg, hd = self.S, self.W, self.H, self.pg, self.hd
        right = side == "p2"
        suf = "_p2" if right else ""
        acc = self.ACC[side]
        pw_, ph_ = S(530), H - S(24)
        x0 = W - S(12) - pw_ if right else S(12)
        y0 = S(12)
        box = self.imgs.get(("bigpanel", side))
        if box is None:
            box = self.imgs[("bigpanel", side)] = pg.Surface((pw_, ph_), pg.SRCALPHA)
            pg.draw.rect(box, (8, 10, 20, 255), box.get_rect(), border_radius=S(22))
            pg.draw.rect(box, acc + (255,), box.get_rect(), width=S(4), border_radius=S(22))
            pg.draw.rect(box, acc + (255,), (S(22), 0, pw_ - S(44), S(8)), border_radius=S(4))
        screen.blit(box, (x0, y0))
        lx = x0 + S(32)
        mode = vals.get(side + "_mode")
        if (right and not self.p2_in(vals)) or (not right and not self.p1_in(vals)):   # nobody on that side
            word, col = self.invite(vals, now)
            k = 0.65 + 0.35 * (0.5 + 0.5 * math.sin(now * 4))
            hd.put(screen, hd.text(word, "stencil", S(64), col, glow=0.6), x0 + pw_ / 2, y0 + ph_ / 2, "center", "middle", alpha=k)
            return
        hd.put(screen, hd.text("1P" if side == "p1" else "2P", "black", S(46), acc, glow=0.4), lx, y0 + S(34), "left", "top")
        if _n(vals.get("score" + suf)) is not None:                    # the score, as big as the panel allows
            hd._score(screen, eng, "score" + suf, x0 + pw_ - S(32), y0 + S(26), "right", S(80))
        if mode == 2:                                                  # the game waits for a coin to continue
            k = 0.6 + 0.4 * (0.5 + 0.5 * math.sin(now * 6))
            hd.put(screen, hd.text("CONTINUE ?", "stencil", S(70), GOLD, glow=0.7), x0 + pw_ / 2, y0 + S(270), "center", "middle", alpha=k)
            return
        names = {"lives": tr("VIES", "LIVES"), "bombs": tr("BOMBES", "BOMBS"), "power": tr("PUISSANCE", "POWER"),
                 "energy": tr("ÉNERGIE", "ENERGY"), "health": tr("ÉNERGIE", "ENERGY"), "combo": "COMBO", "hits": "HITS"}
        for i, what in enumerate(self.bh_rows(vals, suf)):
            y = y0 + S(126) + i * S(106)
            self.text(screen, names[what], lx, y, 24, CREAM, key="xbold", glow=0)
            v = _n(vals.get(what + suf))
            if what == "lives":                                        # big planes, counted at a glance
                icon = self.bh_life_icon(side, vals)
                n = int(max(0, v))
                for j in range(min(n, 4)):
                    screen.blit(icon, (int(lx + j * S(92)), y + S(26)))
                if n > 4 or n == 0:
                    self.text(screen, f"x{n}", lx + min(n, 4) * S(92) + S(10), y + S(32), 58, WHITE if n else RED, glow=0.3)
            elif what == "bombs":                                      # big, and they jump when one is spent
                k = max(0.0, 1 - (now - self.bh_bomb[side]) / 0.5)
                bimg = self.img(("bigbomb",) + BOMB, S(46), S(72), bomb_icon_draw(*BOMB))
                n = int(max(0, v))
                shown = n if n <= 7 else 1                             # too many: one bomb and the count / trop : une bombe et le nombre
                for j in range(shown):
                    screen.blit(bimg, (int(lx + j * S(56)), y + S(26) - int(S(10) * k)))
                if n > 7 or n == 0:
                    self.text(screen, f"x{n}", lx + shown * S(56) + S(10), y + S(30), 58, WHITE if n else RED, glow=0.3)
            elif what == "power":                                      # the shot's power on big cases, MAX when full
                try:
                    lit, top = self.power_cases(vals, side, v)
                except Exception:
                    lit, top = int(v), None
                if top and 0 < top <= 8:
                    cw = min(S(78), int((pw_ - S(64) - S(110)) / top) - S(10))
                    for j in range(top):
                        pg.draw.rect(screen, (255, 206, 60) if j < lit else (52, 42, 26), (int(lx + j * (cw + S(10))), y + S(34), cw, S(44)),
                                     border_radius=S(8))
                    if lit >= top:
                        self.text(screen, "MAX", lx + top * (cw + S(10)) + S(8), y + S(56), 50, GOLD, key="black", valign="middle",
                                  scale=1 + 0.08 * math.sin(now * 10))
                else:
                    self.text(screen, f"Lv {int(v)}", lx, y + S(30), 58, GOLD, glow=0.3)
            elif what in ("energy", "health"):                         # a bar, red when low
                top = _n(self.tops.get(what + suf)) or 100
                k = max(0.0, min(1.0, v / top)) if top else 0.0
                bw = pw_ - S(64)
                pg.draw.rect(screen, (40, 16, 16), (lx, y + S(34), bw, S(44)), border_radius=S(8))
                col = (80, 220, 110) if k > 0.3 else (RED if int(now * 6) % 2 else (255, 150, 40))
                pg.draw.rect(screen, col, (lx, y + S(34), int(bw * k), S(44)), border_radius=S(8))
            else:                                                      # the combo, big
                self.text(screen, f"{int(v)}", lx, y + S(28), 64, (120, 220, 255), key="black", glow=0.4)

    def bh_middle(self, screen, eng, vals, logo, now):
        S, W, pg = self.S, self.W, self.pg
        if self.bh_clear_data and now - self.bh_clear_t < CLEAR_FOR:
            self.bh_clear(screen, now)
            return
        opt = self.hd_opts.get("big") if isinstance(getattr(self, "hd_opts", None), dict) else None
        stage = _n(vals.get(self.bh_stage_key())) if isinstance(opt, dict) else None   # the scenes with a stage show it already
        if stage:
            self.label(screen, f"STAGE {int(stage)}", W / 2, S(128), 40, GOLD, key="stencil", align="center", alpha=170)
        hp, top = _n(vals.get("boss_hp")), _n(vals.get("boss_max"))
        if hp and hp > 0 and now - self.bh_warn_t > WARN_FOR:            # the boss and its life, big, while it fights
            bw, by = S(780), S(176)
            k = max(0.0, min(1.0, hp / top)) if top else 1.0
            slide = min(1.0, (now - self.bh_warn_t - WARN_FOR) / 0.35)
            bw_ = bw * slide
            self.pill(screen, W / 2 - bw_ / 2 - S(16), by - S(14), bw_ + S(32), S(76), 210)
            if slide >= 1:
                hit = max(0.0, 1 - (now - self.bh_boss_hit) / 0.08)
                self.text(screen, "BOSS", W / 2 - bw / 2, by + S(24), 40, RED, key="stencil", valign="middle", glow=0.6,
                          scale=1 + 0.05 * math.sin(now * 8))
                bx, bl = W / 2 - bw / 2 + S(150), bw - S(150)
                pg.draw.rect(screen, (50, 10, 10), (int(bx), by, int(bl), S(48)), border_radius=S(8))
                col = (255, 160, 140) if hit > 0.5 else ((255, 60, 40) if k > 0.25 else (255, 150, 40) if int(now * 6) % 2 else (255, 60, 40))
                pg.draw.rect(screen, col, (int(bx), by, int(bl * k), S(48)), border_radius=S(8))
                for i in range(1, 10):                                 # notches, to read how much is left
                    pg.draw.line(screen, (20, 6, 6), (int(bx + bl * i / 10), by + S(4)), (int(bx + bl * i / 10), by + S(44)), S(2))
                pg.draw.rect(screen, (255, 200, 190), (int(bx), by, int(bl), S(48)), width=S(3), border_radius=S(8))
                self.text(screen, f"{int(round(k * 100))}%", bx + bl - S(12), by + S(24), 30, WHITE, key="black", align="right",
                          valign="middle", glow=0.3)
        if now - self.bh_warn_t < WARN_FOR:
            self.bh_warning(screen, now)

    def bh_warning(self, screen, now):
        """WARNING over the whole screen: red pulses, hazard stripes running, the word huge and blinking.
        / WARNING sur tout l'écran : le rouge qui bat, des bandes jaunes et noires qui défilent, le mot géant."""
        S, W, H, pg, hd = self.S, self.W, self.H, self.pg, self.hd
        k = now - self.bh_warn_t
        a = min(1.0, k / 0.12, max(0.0, (WARN_FOR - k) / 0.3))
        red = pg.Surface((W, H), pg.SRCALPHA)
        red.fill((160, 0, 0, int((90 + 70 * (0.5 + 0.5 * math.sin(k * 14))) * a)))
        screen.blit(red, (0, 0))
        bh = S(46)
        stripe = self.imgs.get("hazard")
        if stripe is None:
            stripe = self.imgs["hazard"] = pg.Surface((W + S(160), bh), pg.SRCALPHA)
            stripe.fill((255, 200, 20, 255))
            for i in range(-2, (W + S(160)) // S(80) + 3):
                x = i * S(80)
                pg.draw.polygon(stripe, (16, 12, 8, 255), [(x, 0), (x + S(40), 0), (x + S(40) - bh, bh), (x - bh, bh)])
        off = int((k * 300) % S(80))
        for y, d in ((S(66), -1), (H - S(66) - bh, 1)):
            stripe.set_alpha(int(255 * a))
            screen.blit(stripe, (d * off - S(80), y))
        on = int(k * 7) % 2 == 0
        sc = 1.6 - 0.6 * min(1.0, k / 0.18)
        hd.put(screen, hd.text("WARNING", "stencil", S(190), (255, 60, 40) if on else (255, 220, 200), glow=1.0), W / 2, H / 2 - S(10),
               "center", "middle", scale=sc, alpha=a)
        hd.put(screen, hd.text(tr("UN BOSS ARRIVE", "A BOSS IS COMING"), "black", S(40), (255, 230, 120), glow=0.6), W / 2,
               H - S(66) - bh - S(34), "center", "middle", alpha=a * min(1.0, max(0.0, (k - 0.3) / 0.2)))

    def bh_clear(self, screen, now):
        """The end of a stage, its account in the middle. / La fin d'un stage, son bilan au milieu."""
        S, W, pg, hd = self.S, self.W, self.pg, self.hd
        stage, rows = self.bh_clear_data
        a = min(1.0, (now - self.bh_clear_t) / 0.25, max(0.0, (CLEAR_FOR - (now - self.bh_clear_t)) / 0.25))
        cw = S(820)
        band = pg.Surface((cw, self.H), pg.SRCALPHA)
        band.fill((4, 6, 14, int(225 * a)))
        screen.blit(band, (W / 2 - cw / 2, 0))
        title = f"STAGE {int(stage)} CLEAR" if stage else "STAGE CLEAR"
        hd.put(screen, hd.text(title, "stencil", S(70), GOLD, glow=0.8), W / 2, S(70), "center", "middle", alpha=a)
        y = S(150)
        for side, gain, bombs, lost in rows:
            col = self.ACC[side]
            hd.put(screen, hd.text("1P" if side == "p1" else "2P", "black", S(44), col), W / 2 - S(370), y, "left", "top", alpha=a)
            if gain is not None:
                hd.put(screen, hd.text(f"+{gain:,}".replace(",", " "), "black", S(56), WHITE, glow=0.4), W / 2 + S(370), y - S(4),
                       "right", "top", alpha=a)
            bits = []
            if bombs is not None:
                bits.append(tr("aucune bombe gardée", "no bomb kept") if bombs == 0 else (tr("1 bombe gardée", "1 bomb kept") if bombs == 1
                            else tr(f"{int(bombs)} bombes gardées", f"{int(bombs)} bombs kept")))
            if lost is not None:
                bits.append(tr("aucune vie perdue", "no life lost") if lost == 0 else (tr("1 vie perdue", "1 life lost") if lost == 1
                            else tr(f"{int(lost)} vies perdues", f"{int(lost)} lives lost")))
            if bits:
                hd.put(screen, hd.text("  ·  ".join(bits), "xbold", S(28), CREAM), W / 2 - S(370), y + S(64), "left", "top", alpha=a)
            y += S(130)

    def bh_x(self, x, half=0):
        """A popup kept between the two big panels. / Une annonce gardée entre les deux panneaux."""
        if not getattr(self, "bh_on", False):
            return x
        lo, hi = self.S(560) + half, self.W - self.S(560) - half
        return min(max(x, lo), hi) if lo <= hi else self.W / 2

    def bh_draw(self, screen, eng, vals, logo, now):
        """Over everything the scene drew, under its banners. / Par-dessus ce que la scène a dessiné, sous ses bandeaux."""
        for side in ("p1", "p2"):
            self.bh_panel(screen, eng, vals, side, now)
        self.bh_middle(screen, eng, vals, logo, now)
