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


def enabled(look="panel"):
    """ARCADEDMD_SHMUP_BIG=1 lays the trial on every shoot'em up, =0 on none; left out, only the war planes get their
    head-up display. / =1 sur tous les shoot'em up, =0 sur aucun ; sans elle, seuls les avions de guerre ont leur viseur."""
    v = os.environ.get("ARCADEDMD_SHMUP_BIG")
    if v in ("0", "1"):
        return v == "1"
    return look == "hud"


LOOKS = ("panel", "float", "glass", "strip", "dial", "glassdial", "hud", "dodonpachi")

# The look of each shoot'em up, by kind (trial): the fighter's head-up display for the war planes, the round dial for
# the space shooters, frosted glass for the fantasy and cute ones, DoDonPachi's own big panels for the Cave bullet hells.
# A game file can name its own ("big": {"look": ...}).
# / Le style de chaque shoot'em up, par genre : le viseur tête haute pour les avions de guerre, le cadran rond pour les
# shoot spatiaux, le verre dépoli pour les jeux fantastiques et mignons, les grands panneaux de DoDonPachi pour les Cave.
GAME_LOOKS = {}
for _look, _games in (
        ("hud", "1941 1944 19xx cawing s1945p sonicwi2 sonicwi3 unsquad varth gigawing gpilots alpham2 zedblade"),
        ("dial", "blazstar pulstar lresort lasthope androdun viewpoin forgottn ecofghtr mmatrix progear ctomaday preisle2 ironclad"),
        ("glass", "deathsml dsmbl guwange akatana dimahoo ibara ibarablk pinkswts mmpork mushisam futari15 futaribl matsuri15 "
                  "mazinger hotdogst agallet"),
        ("dodonpachi", "ddonpach donpachi ddp2 ddp3 ddpdfk dfkbl ddpsdoj espgal espgal2 esprade ket feversos")):
    for _g in _games.split():
        GAME_LOOKS[_g] = _look


def look_of(game, opts=None):
    """How a game's information is laid (trial): ARCADEDMD_SHMUP_LOOK for all, else the game file's, else by kind.
    / Comment les infos d'un jeu sont posées : la variable pour tous, sinon celle du fichier du jeu, sinon par genre."""
    v = os.environ.get("ARCADEDMD_SHMUP_LOOK")
    if v in LOOKS:
        return v
    big = opts.get("big") if isinstance(opts, dict) else None
    if isinstance(big, dict) and big.get("look") in LOOKS:
        return big["look"]
    return GAME_LOOKS.get((game or "").lower(), "panel")


def _n(v):
    if isinstance(v, bool):
        return int(v)
    return v if isinstance(v, (int, float)) else None


from .hd_biglooks import BigLooks  # noqa: E402


class BigHud(BigLooks):
    """Mixed into the shoot'em up scenes (BlazingStarScene). / Mêlé aux scènes de shoot'em up."""

    def bh_setup(self):
        self.bh_on = False                     # set for each game by bh_configure / réglé à chaque jeu
        self.bh_stage_at = {}                  # score and lives of each player as the stage started
        self.bh_warn_t = -99.0
        self.bh_boss_hit = -99.0
        self.bh_clear_t = -99.0
        self.bh_clear_data = None
        self.bh_bomb = {"p1": -99.0, "p2": -99.0}
        self.bh_a = {side: {"score": None, "gain_avg": 0.0, "floats": [], "shake": (-99.0, 0.0), "flash": (-99.0, WHITE),
                            "life_lost": (-99.0, 0), "life_new": (-99.0, 0), "bomb_out": (-99.0, 0), "bomb_new": (-99.0, 0),
                            "power_up": (-99.0, 0), "power_down": (-99.0, 0), "max_t": -99.0, "trail": None, "hit": -99.0,
                            "combo_t": -99.0, "score_t": -99.0, "pulse": (-99.0, 0.0)}
                     for side in ("p1", "p2")}

    # ------------------------------------------------------------------ what happens
    def bh_configure(self):
        """On a new game: its look. DoDonPachi's look turns on the Cave scenes' own big panels; the others lay the
        trial's. The scene's own small information then gives way, only its logo stays. Switched off, nothing changes.
        / À chaque jeu : son style. Le style DoDonPachi allume les grands panneaux propres aux scènes Cave ; les autres
        posent ceux de l'essai, et les petites infos de la scène s'effacent, seul son logo reste."""
        from .hd_cave import CaveShooterScene
        for k in ("status", "top_bar", "BIG_HUD"):
            self.__dict__.pop(k, None)
        self.bh_on = False
        self.bh_look_v = look_of(self.key, self.hd_opts)
        if not enabled(self.bh_look_v) or getattr(type(self), "BIG_HUD", False):
            return
        if self.bh_look_v == "dodonpachi":
            if isinstance(self, CaveShooterScene):
                self.BIG_HUD = True
                return
            self.bh_look_v = "panel"
        self.bh_on = True
        self.status = self.bh_logo_only
        self.top_bar = self.bh_logo_only

    def bh_logo_only(self, screen, eng, vals, logo, now, *rest, **kw):
        """In place of the scene's own top bar: the logo alone, in the middle. / À la place du bandeau : le logo seul."""
        self.hd.draw_logo(screen, logo, self.W / 2, self.S(8), self.S(420), self.S(86), now)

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
        for side, suf in (("p1", ""), ("p2", "_p2")):
            self.bh_side_events(vals, side, suf, now)

    def bh_side_events(self, vals, side, suf, now):
        """What makes a panel move: points won, a life lost or won, a bomb spent or won, the shot growing, the energy
        falling. / Ce qui fait bouger un panneau : les points gagnés, une vie perdue ou gagnée, une bombe, la puissance."""
        a = self.bh_a[side]
        ch = self.changed(vals, "score" + suf)
        if ch and ch[1] > ch[0]:
            gain = ch[1] - ch[0]
            avg = a["gain_avg"] or gain
            if gain >= max(3 * avg, 1000) and a["gain_avg"]:            # only a big win rises from the score
                a["floats"] = [f for f in a["floats"] if now - f[0] < 1.0][-1:] + [(now, gain, True)]
            a["score_t"] = now
            if gain >= max(8 * avg, 2000) and a["gain_avg"]:            # a big enemy down: the screen feels it
                self.fx.shake(min(16, 6 + gain / avg), 0.45)
                self.fx.explosion(self.W / 2 + self.rng.uniform(-220, 220) * self.S(1), self.S(230) + self.rng.uniform(-90, 90) * self.S(1),
                                  1.1, False)
                a["flash"] = (now, GOLD)
                a["pulse"] = (now, 0.06)
            a["gain_avg"] = avg * 0.85 + gain * 0.15
        ch = self.changed(vals, "lives" + suf)
        if ch:
            if ch[1] < ch[0]:                                          # a life lost: the panel takes the blow
                a["life_lost"] = (now, int(ch[1]))
                a["shake"] = (now, 1.0)
                a["flash"] = (now, RED)
                a["pulse"] = (now, -0.08)
            elif ch[1] > ch[0]:                                        # a life won: the new plane drops in
                a["life_new"] = (now, int(ch[1]) - 1)
                a["flash"] = (now, (120, 255, 160))
                a["pulse"] = (now, 0.09)
                a["floats"] = a["floats"][-4:] + [(now, "1UP !", True)]
        ch = self.changed(vals, "bombs" + suf)
        if ch:
            if ch[1] < ch[0]:
                a["bomb_out"] = (now, int(ch[1]))
                a["pulse"] = (now, 0.05)
                if a["life_lost"][0] != now:
                    a["flash"] = (now, (255, 236, 200))
            elif ch[1] > ch[0]:
                a["bomb_new"] = (now, int(ch[1]) - 1)
        ch = self.changed(vals, "power" + suf)
        if ch:
            try:
                lit_new, top = self.power_cases(vals, side, ch[1])
            except Exception:
                lit_new, top = int(ch[1]), None
            if ch[1] > ch[0]:
                a["power_up"] = (now, max(0, lit_new - 1))
                if top and lit_new >= top:
                    a["max_t"] = now
                    a["flash"] = (now, GOLD)
                    a["pulse"] = (now, 0.08)
            else:
                a["power_down"] = (now, lit_new)
        for k in ("energy", "health"):
            ch = self.changed(vals, k + suf)
            if ch and ch[1] < ch[0]:
                a["hit"] = now
                a["shake"] = (now, 0.45)
            if ch:
                break
        for k in ("combo", "hits"):
            ch = self.changed(vals, k + suf)
            if ch and ch[1] > ch[0]:
                a["combo_t"] = now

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

    def bh_widths(self, vals, now):
        """Each panel's width follows the game: a player alone gets a wider panel, the empty side shrinks to leave room
        to the fight. / La largeur suit la partie : un joueur seul a plus large, le côté vide se resserre."""
        S = self.S
        one, two = self.p1_in(vals), self.p2_in(vals)
        if one and two:
            tw = {"p1": 530, "p2": 530}
        elif one or two:
            tw = {"p1": 600 if one else 340, "p2": 600 if two else 340}
        else:
            tw = {"p1": 470, "p2": 470}
        cur = getattr(self, "bh_w", None) or {k: float(v) for k, v in tw.items()}
        dt = max(0.0, min(0.1, now - getattr(self, "bh_w_t", now)))
        for k in cur:
            cur[k] += (tw[k] - cur[k]) * min(1.0, dt * 6)
        self.bh_w, self.bh_w_t = cur, now
        return {k: S(int(round(v / 8.0)) * 8) for k, v in cur.items()}

    def bh_panel(self, screen, eng, vals, side, now):
        """A player's panel, alive: drawn on its own pane, then laid with its blow and its swell. / Le panneau, vivant."""
        S, W, H, pg = self.S, self.W, self.H, self.pg
        right = side == "p2"
        pw_, ph_ = self.bh_widths(vals, now)[side], H - S(24)
        y0 = S(12)
        pane = self.imgs.get(("bigpane", side, pw_))
        if pane is None:
            pane = self.imgs[("bigpane", side, pw_)] = pg.Surface((pw_, ph_), pg.SRCALPHA)
        pane.fill((0, 0, 0, 0))
        self.bh_panel_body(pane, eng, vals, side, now, pw_, ph_)
        a = self.bh_a[side]
        lk = self.bh_look()
        if lk == "float":                                              # the game darkened at the edge, the information on it
            self.bh_vignette(screen, side, pw_)
        elif lk == "glass":                                            # the game seen through frosted glass
            self.bh_glass(screen, side, pw_, ph_, now)
        t0, amp = a["shake"]
        k = now - t0
        dx = dy = 0
        if k < 0.55:                                                   # the blow: the panel jumps and settles
            d = (1 - k / 0.55) ** 2 * amp
            dx = int(math.sin(k * 70) * S(18) * d)
            dy = int(math.cos(k * 53) * S(9) * d)
        pt, pk = a["pulse"]                                            # the swell: big news makes the panel grow
        kp = now - pt
        z = 1.0 + (pk * math.exp(-kp * 5) * math.cos(kp * 16) if kp < 0.9 else 0.0)
        lives = _n(vals.get("lives" + ("_p2" if right else "")))
        if lives is not None and int(lives) == 1 and (self.p2_in(vals) if right else self.p1_in(vals)):
            z += 0.015 + 0.015 * math.sin(now * 7)                     # the last life: the panel breathes
        if abs(z - 1) > 0.004:
            img = pg.transform.smoothscale(pane, (int(pw_ * z), int(ph_ * z)))
        else:
            img, z = pane, 1.0
        iw, ih = img.get_size()
        x0 = W - S(12) - iw if right else S(12)                       # it grows towards the middle / il grandit vers le milieu
        screen.blit(img, (x0 + dx, int(y0 + (ph_ - ih) / 2) + dy))

    def bh_panel_body(self, scr, eng, vals, side, now, pw_, ph_):
        from .hd_games3 import bomb_icon_draw
        from .hd_bigframe import Frames, style_of
        S, pg, hd = self.S, self.pg, self.hd
        right = side == "p2"
        suf = "_p2" if right else ""
        acc = self.ACC[side]
        a = self.bh_a[side]
        frames = getattr(self, "bh_frames", None)
        if frames is None:
            frames = self.bh_frames = Frames(pg, S, self.imgs)
        style = style_of(self.key, self.hd_opts) if self.bh_look() == "panel" else "none"
        scr.blit(frames.background(style, pw_, ph_, side), (0, 0))
        lx = S(48) if style == "gothic" else S(36)
        lives = _n(vals.get("lives" + suf))
        here = self.p2_in(vals) if right else self.p1_in(vals)
        last = here and lives is not None and int(lives) == 1
        fk = max(0.0, 1 - (now - a["flash"][0]) / 0.45)
        col = acc
        if last:
            beat = 0.5 + 0.5 * math.sin(now * 7)
            col = tuple(int(c + (r - c) * beat) for c, r in zip(acc, RED))
        if fk > 0 and style == "none":
            col = tuple(int(c + (f - c) * fk) for c, f in zip(col, a["flash"][1]))
        elif fk > 0:
            col = tuple(int(c + (f - c) * fk) for c, f in zip(col, a["flash"][1]))
            glow = pg.Surface((pw_, ph_), pg.SRCALPHA)
            glow.fill(tuple(int(c * 0.28 * fk) for c in a["flash"][1]))
            scr.blit(glow, (0, 0), special_flags=pg.BLEND_RGB_ADD)
        self.bh_shine(scr, now, pw_, ph_, side)
        self.bh_style, self.bh_col, self.bh_fk, self.bh_last = style, col, fk, last
        mode = vals.get(side + "_mode")
        if (right and not self.p2_in(vals)) or (not right and not self.p1_in(vals)):   # nobody on that side
            word, wc = self.invite(vals, now)
            k = 0.65 + 0.35 * (0.5 + 0.5 * math.sin(now * 4))
            narrow = pw_ < S(420)
            for i, part in enumerate(word.split(" ", 1) if narrow and " " in word else [word]):
                yy = ph_ / 2 + (i - (0.5 if narrow and " " in word else 0)) * S(70)
                hd.put(scr, hd.text(part, "stencil", S(64), wc, glow=0.6), pw_ / 2, yy, "center", "middle", alpha=k,
                       scale=1 + 0.04 * math.sin(now * 4))
            frames.frame(scr, style, col, fk, False, now, side)
            return
        hd.put(scr, hd.text("1P" if side == "p1" else "2P", "black", S(40), acc, glow=0.4), lx, S(30), "left", "top")
        self.bh_score(scr, vals, side, suf, now, pw_)
        if mode == 2:                                                  # the game waits for a coin to continue
            k = 0.6 + 0.4 * (0.5 + 0.5 * math.sin(now * 6))
            hd.put(scr, hd.text("CONTINUE ?", "stencil", S(70), GOLD, glow=0.7), pw_ / 2, S(270), "center", "middle", alpha=k,
                   scale=1 + 0.06 * math.sin(now * 6))
            frames.frame(scr, style, col, fk, False, now, side)
            return
        names = {"lives": tr("VIES", "LIVES"), "bombs": tr("BOMBES", "BOMBS"), "power": tr("PUISSANCE", "POWER"),
                 "energy": tr("ÉNERGIE", "ENERGY"), "health": tr("ÉNERGIE", "ENERGY"), "combo": "COMBO", "hits": "HITS"}
        for i, what in enumerate(self.bh_rows(vals, suf)):
            y = S(132) + i * S(96)
            v = _n(vals.get(what + suf))
            label, lc = names[what], CREAM
            if what == "lives" and last:
                label, lc = tr("DERNIÈRE VIE", "LAST LIFE"), (RED if int(now * 4) % 2 else (255, 170, 150))
            elif what == "bombs" and v is not None and int(v) <= 1:
                label, lc = (tr("DERNIÈRE BOMBE", "LAST BOMB"), (255, 170, 120)) if int(v) == 1 else (tr("PLUS DE BOMBE", "NO BOMB"), RED)
            self.text(scr, label, lx, y, 24, lc, key="xbold", glow=0)
            if what == "lives":
                self.bh_lives(scr, vals, side, int(max(0, v)), lx, y, now)
            elif what == "bombs":
                bimg = self.img(("bigbomb",) + BOMB, S(46), S(72), bomb_icon_draw(*BOMB))
                self.bh_bombs(scr, bimg, side, int(max(0, v)), lx, y, now, pw_)
            elif what == "power":
                self.bh_power(scr, vals, side, v, lx, y, now, pw_)
            elif what in ("energy", "health"):
                self.bh_energy(scr, what, suf, side, v, lx, y, now, pw_)
            else:                                                      # the combo, swelling as it climbs
                k = max(0.0, 1 - (now - a["combo_t"]) / 0.3)
                heat = min(1.0, v / 100.0)
                cc = (int(120 + 135 * heat), int(220 - 120 * heat), int(255 - 215 * heat))
                self.text(scr, f"{int(v)}", lx, y + S(28), 64, cc, key="black", glow=0.4 + 0.4 * k, scale=1 + 0.35 * k)
        self.bh_floats(scr, side, now, pw_)
        frames.frame(scr, style, col, fk, last, now, side)

    def bh_shine(self, scr, now, pw_, ph_, side):
        """Now and then a light runs across the panel. / De temps en temps une lumière traverse le panneau."""
        S, pg = self.S, self.pg
        period = 6.0
        k = ((now + (0 if side == "p1" else 3.0)) % period) / 0.9
        if k >= 1:
            return
        band = self.imgs.get("bigshine")
        if band is None:
            bw = S(120)
            band = self.imgs["bigshine"] = pg.Surface((bw + ph_, ph_), pg.SRCALPHA)
            for x in range(bw):
                v = int(38 * math.sin(math.pi * x / bw))
                pg.draw.line(band, (v, v, v, 255), (x + ph_, 0), (x, ph_))
        x = int(-band.get_width() + (pw_ + band.get_width()) * k)
        scr.blit(band, (x, 0), special_flags=pg.BLEND_RGB_ADD)

    def bh_score_now(self, vals, side, suf, now):
        """The score shown, rolling up to its value: (shown, how fresh the last win is, big win). / Le score qui roule."""
        v = _n(vals.get("score" + suf))
        if v is None:
            return None
        a = self.bh_a[side]
        shown, last_t = a["score"] if isinstance(a["score"], tuple) else (v, now)
        dt = max(0.0, min(0.1, now - last_t))
        shown = v if shown > v or v - shown < 1 else shown + (v - shown) * min(1.0, dt * 9)
        a["score"] = (shown, now)
        k = max(0.0, 1 - (now - a["score_t"]) / 0.3)
        big = any(f[2] and now - f[0] < 0.3 for f in a["floats"] if not isinstance(f[1], str))
        return int(round(shown)), k, big

    def bh_score(self, scr, vals, side, suf, now, pw_):
        """The score rolls up to its value, and jumps on a big win. / Le score roule jusqu'à sa valeur, saute sur un gros gain."""
        S, hd = self.S, self.hd
        got = self.bh_score_now(vals, side, suf, now)
        if got is None:
            return
        shown, k, big = got
        sc = 1 + (0.22 if big else 0.08) * k
        col = (255, 236, 160) if k > 0.6 else (255, 186, 52)
        size = S(104) if pw_ >= S(560) else S(96)
        txt = hd.text(str(int(round(shown))), "black", size, col, glow=0.3 + 0.5 * k)
        room = pw_ - S(130)
        if txt["w"] * sc > room:                                       # a long score keeps inside the panel
            sc = room / txt["w"]
        hd.put(scr, txt, pw_ - S(32), S(16), "right", "top", scale=sc)

    def bh_floats(self, scr, side, now, pw_):
        """The points won rise from the score and fade. / Les points gagnés montent du score et s'effacent."""
        S, hd = self.S, self.hd
        for i, (t, what, big) in enumerate(self.bh_a[side]["floats"]):
            k = now - t
            if k > 1.0:
                continue
            txt = what if isinstance(what, str) else f"+{int(what)}"
            col = (120, 255, 160) if isinstance(what, str) else (GOLD if big else WHITE)
            sc = 1.7 - 0.7 * min(1.0, k / 0.15)                    # it lands under the score, then fades
            hd.put(scr, hd.text(txt, "black", S(40), col, glow=0.6), pw_ - S(34), S(116) + k * S(8),
                   "right", "top", alpha=max(0.0, min(1.0, (1.0 - k) / 0.35)), scale=sc)

    def bh_burst(self, scr, x, y, k, col, r0, r1, n=10):
        """A ring and shards flying out, k from 0 to 1. / Un anneau et des éclats qui partent."""
        S, pg = self.S, self.pg
        if not 0 <= k < 1:
            return
        r = int(r0 + (r1 - r0) * (1 - (1 - k) ** 2))
        a = int(255 * (1 - k))
        ring = pg.Surface((r * 2 + 8, r * 2 + 8), pg.SRCALPHA)
        pg.draw.circle(ring, col + (a,), (r + 4, r + 4), r, max(1, int(S(6) * (1 - k))))
        scr.blit(ring, (int(x - r - 4), int(y - r - 4)))
        for i in range(n):
            ang = i * math.tau / n + 0.4
            d0, d1 = r * 0.55, r * 1.05
            pg.draw.line(scr, col, (int(x + math.cos(ang) * d0), int(y + math.sin(ang) * d0)),
                         (int(x + math.cos(ang) * d1), int(y + math.sin(ang) * d1)), max(1, int(S(4) * (1 - k))))

    def bh_glow(self, key, w, h, col):
        """A soft oval of light, added under an icon. / Un ovale de lumière douce, ajouté sous une icône."""
        g = self.imgs.get(key)
        if g is None:
            g = self.imgs[key] = self.pg.Surface((int(w), int(h)), self.pg.SRCALPHA)
            for i in range(8, 0, -1):
                f = i / 8
                c = tuple(int(v * (1 - f) ** 0.5) for v in col)
                self.pg.draw.ellipse(g, c + (255,), (int(w * (1 - f) / 2), int(h * (1 - f) / 2), int(w * f), int(h * f)))
        return g

    def bh_lives(self, scr, vals, side, n, lx, y, now):
        S, pg = self.S, self.pg
        a = self.bh_a[side]
        icon = self.bh_life_icon(side, vals)
        iw, ih = icon.get_size()
        lt, lslot = a["life_lost"]
        nt, nslot = a["life_new"]
        for j in range(min(n, 4)):
            bob = math.sin(now * 3 + j * 0.9) * S(3)
            ix, iy = lx + j * S(92), y + S(26) + bob
            kn = now - nt
            if j == nslot and kn < 0.5:                                # a new life drops in and bounces
                d = 1 - kn / 0.5
                iy -= S(80) * d * d * abs(math.cos(kn * 9))
                self.bh_burst(scr, ix + iw / 2, iy + ih / 2, kn / 0.5, (120, 255, 160), S(20), S(70))
            if n == 1:                                                 # the last plane glows red
                g = self.bh_glow(("lastglow", iw), iw + S(30), ih + S(30), (110, 18, 12))
                scr.blit(g, (int(ix - S(15)), int(iy - S(15))), special_flags=pg.BLEND_RGB_ADD)
            scr.blit(icon, (int(ix), int(iy)))
        if n > 4 or n == 0:
            blink = n == 0 and int(now * 4) % 2
            self.text(scr, f"x{n}", lx + min(n, 4) * S(92) + S(10), y + S(32), 58, WHITE if n else (RED if blink else (255, 150, 130)), glow=0.3)
        k = (now - lt) / 0.7
        if 0 <= k < 1 and lslot < 4:                                   # the lost plane blows up where it stood
            ix, iy = lx + lslot * S(92), y + S(26)
            big = pg.transform.rotozoom(icon, k * 40, 1 + 0.9 * k)
            big.fill((255, 90, 60, int(255 * (1 - k))), special_flags=pg.BLEND_RGBA_MULT)
            scr.blit(big, (int(ix + iw / 2 - big.get_width() / 2), int(iy + ih / 2 - big.get_height() / 2)))
            self.bh_burst(scr, ix + iw / 2, iy + ih / 2, k, (255, 120, 60), S(20), S(110), 12)

    def bh_bombs(self, scr, bimg, side, n, lx, y, now, pw_):
        S, pg = self.S, self.pg
        a = self.bh_a[side]
        bw_, bh_ = bimg.get_size()
        ot, oslot = a["bomb_out"]
        nt, nslot = a["bomb_new"]
        shown = n if n <= 7 else 1                                     # too many: one bomb and the count
        for j in range(shown):
            bx, by = lx + j * S(56), y + S(26) + math.sin(now * 4 + j * 0.7) * S(2)
            kn = now - nt
            if j == nslot and kn < 0.4:                                # a bomb won pops in
                z = 1.5 - 0.5 * min(1.0, kn / 0.4) if kn > 0.08 else kn / 0.08 * 1.5
                im = pg.transform.rotozoom(bimg, 0, max(0.05, z))
                scr.blit(im, (int(bx + bw_ / 2 - im.get_width() / 2), int(by + bh_ / 2 - im.get_height() / 2)))
                continue
            if n == 1:
                g = self.bh_glow(("lastbombglow", bw_), bw_ + S(24), bh_ + S(24), (120, 56, 12))
                scr.blit(g, (int(bx - S(12)), int(by - S(12))), special_flags=pg.BLEND_RGB_ADD)
            scr.blit(bimg, (int(bx), int(by)))
        if n > 7 or n == 0:
            blink = n == 0 and int(now * 4) % 2
            self.text(scr, f"x{n}", lx + shown * S(56) + S(10), y + S(30), 58, WHITE if n else (RED if blink else (255, 150, 130)), glow=0.3)
        k = (now - ot) / 0.65
        if 0 <= k < 1 and oslot < 8:                                   # the spent bomb leaves for the fight, spinning
            sx, sy = lx + min(oslot, 6) * S(56), y + S(26)
            tx = pw_ + S(120) if side == "p1" else -S(160)
            bx = sx + (tx - sx) * k * k
            by = sy - S(150) * math.sin(math.pi * k) - S(40) * k
            im = pg.transform.rotozoom(bimg, (-1 if side == "p1" else 1) * 540 * k, 1 + 0.8 * k)
            im.fill((255, 255, 255, int(255 * (1 - k))), special_flags=pg.BLEND_RGBA_MULT)
            scr.blit(im, (int(bx + bw_ / 2 - im.get_width() / 2), int(by + bh_ / 2 - im.get_height() / 2)))
            self.bh_burst(scr, sx + bw_ / 2, sy + bh_ / 2, min(1.0, k * 1.6), (255, 220, 120), S(10), S(70), 8)

    def bh_power(self, scr, vals, side, v, lx, y, now, pw_):
        S, pg = self.S, self.pg
        a = self.bh_a[side]
        try:
            lit, top = self.power_cases(vals, side, v)
        except Exception:
            lit, top = int(v), None
        if not (top and 0 < top <= 8):
            k = max(0.0, 1 - (now - a["power_up"][0]) / 0.35)
            self.text(scr, f"Lv {int(v)}", lx, y + S(30), 58, GOLD, glow=0.3 + 0.5 * k, scale=1 + 0.3 * k)
            return
        cw = min(S(78), int((pw_ - S(64) - S(110)) / top) - S(10))
        ut, uslot = a["power_up"]
        dt_, dslot = a["power_down"]
        full = lit >= top
        for j in range(top):
            x, yy, hh = lx + j * (cw + S(10)), y + S(34), S(44)
            col = (255, 206, 60) if j < lit else (52, 42, 26)
            grow = 0
            ku = now - ut
            if j == uslot and ku < 0.45:                               # the new case flashes white, then gold
                f = 1 - ku / 0.45
                col = tuple(int(c + (255 - c) * f) for c in col)
                grow = int(S(10) * f)
            if full:                                                   # full: a light runs along the cases
                w = 0.5 + 0.5 * math.sin(now * 8 - j * 0.9)
                col = (255, int(206 + 40 * w), int(60 + 150 * w))
            kd = now - dt_
            if dslot <= j and kd < 0.6 and j < max(dslot + 1, top):     # lost cases flash red
                f = 1 - kd / 0.6
                if j >= lit:
                    col = (int(52 + 200 * f), int(42 * (1 - f)), int(26 * (1 - f)))
            pg.draw.rect(scr, col, (int(x - grow / 2), int(yy - grow / 2), cw + grow, hh + grow), border_radius=S(8))
        if full:
            km = max(0.0, 1 - (now - a["max_t"]) / 0.5)
            self.text(scr, "MAX", lx + top * (cw + S(10)) + S(8), y + S(56), 50, GOLD, key="black", valign="middle",
                      scale=1 + 0.08 * math.sin(now * 10) + 0.9 * km, glow=0.4 + 0.6 * km)
        ku = (now - ut) / 0.45
        if 0 <= ku < 1 and uslot < top:
            self.bh_burst(scr, lx + uslot * (cw + S(10)) + cw / 2, y + S(56), ku, (255, 230, 140), S(12), S(60), 8)

    def bh_energy(self, scr, what, suf, side, v, lx, y, now, pw_):
        """A bar, with the lost part falling behind it in red. / Une barre, la partie perdue qui tombe en rouge derrière."""
        S, pg = self.S, self.pg
        a = self.bh_a[side]
        top = _n(self.tops.get(what + suf)) or 100
        k = max(0.0, min(1.0, v / top)) if top else 0.0
        trail = a["trail"] if a["trail"] is not None else k
        if trail < k:
            trail = k
        elif now - a["hit"] > 0.35:
            trail = max(k, trail - 0.9 * (1 / 30))
        a["trail"] = trail
        bw = pw_ - S(64)
        hit = max(0.0, 1 - (now - a["hit"]) / 0.3)
        dx = int(math.sin(now * 80) * S(6) * hit)
        pg.draw.rect(scr, (40, 16, 16), (lx + dx, y + S(34), bw, S(44)), border_radius=S(8))
        pg.draw.rect(scr, (255, 90, 70), (lx + dx, y + S(34), int(bw * trail), S(44)), border_radius=S(8))
        col = (80, 220, 110) if k > 0.3 else (RED if int(now * 6) % 2 else (255, 150, 40))
        if hit > 0:
            col = tuple(int(c + (255 - c) * hit) for c in col)
        pg.draw.rect(scr, col, (lx + dx, y + S(34), int(bw * k), S(44)), border_radius=S(8))

    def bh_middle(self, screen, eng, vals, logo, now):
        S, W, pg = self.S, self.W, self.pg
        if self.bh_clear_data and now - self.bh_clear_t < CLEAR_FOR:
            self.bh_clear(screen, now)
            return
        stage = _n(vals.get(self.bh_stage_key()))                      # the scene's own stage is gone with its bar
        if stage:
            self.label(screen, f"STAGE {int(stage)}", W / 2, S(100), 32, GOLD, key="stencil", align="center", alpha=170)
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
                hitk = max(0.0, 1 - (now - self.bh_boss_hit) / 0.25)      # each blow shakes the bar
                bx += math.sin(now * 90) * S(8) * hitk
                by = by + int(math.cos(now * 70) * S(4) * hitk)
                trail = getattr(self, "bh_boss_trail", k)              # the lost part falls behind, white then red
                trail = k if trail < k else (trail if now - self.bh_boss_hit < 0.3 else max(k, trail - 0.02))
                self.bh_boss_trail = trail
                pg.draw.rect(screen, (50, 10, 10), (int(bx), by, int(bl), S(48)), border_radius=S(8))
                pg.draw.rect(screen, (255, 236, 220), (int(bx), by, int(bl * trail), S(48)), border_radius=S(8))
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
        if self.bh_look() == "strip":
            return min(max(x, self.S(40) + half), self.W - self.S(40) - half)
        w = getattr(self, "bh_w", None) or {"p1": 530, "p2": 530}
        if self.bh_look() in ("dial", "glassdial", "hud"):
            w = {"p1": 450, "p2": 450}
        lo, hi = self.S(w["p1"] + 30) + half, self.W - self.S(w["p2"] + 30) - half
        return min(max(x, lo), hi) if lo <= hi else self.W / 2

    def bh_draw(self, screen, eng, vals, logo, now):
        """Over everything the scene drew, under its banners. / Par-dessus ce que la scène a dessiné, sous ses bandeaux."""
        lk = self.bh_look()
        for side in ("p1", "p2"):
            if lk == "strip":
                self.bh_strip(screen, vals, side, now)
            elif lk in ("dial", "glassdial"):
                self.bh_dial(screen, vals, side, now, glass=lk == "glassdial")
            elif lk == "hud":
                self.bh_hud(screen, vals, side, now)
            else:
                self.bh_panel(screen, eng, vals, side, now)
        if lk == "strip":                                              # the credits over the strip, in its middle
            self.draw_credits(screen, eng, vals, now)
        self.bh_middle(screen, eng, vals, logo, now)
