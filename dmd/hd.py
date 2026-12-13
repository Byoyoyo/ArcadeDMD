"""Smooth HD display for an LCD screen (e.g. the 1920 x 460 marquee of a Vewlix): the scene is drawn at the
screen size with vector fonts, gradients, glowing texts and the game's logo from LaunchBox (Clear Logo).
Two layouts: fighting games, and all the other games.

Affichage HD lisse pour un écran LCD (le marquee 1920 x 460 d'une Vewlix par exemple).

La scène n'est plus dessinée en 128 x 32 puis agrandie. Elle est dessinée directement à la taille de l'écran,
avec des polices vectorielles (Inter, dossier fonts), des dégradés, une lueur sous les textes et le logo du jeu
pris dans les médias de LaunchBox et BigBox (Clear Logo). Sans logo trouvé, le titre du jeu le remplace.

Deux mises en page
- combat (King of Fighters, Samurai Shodown...) : score ou CHALLENGER et BEAT BY en haut, logo, barres de vie
  avec traînée des coups encaissés, chrono, nom des combattants, équipes des King of Fighters, crédits ;
- les autres jeux : logo, score de chaque joueur, puis vies, bombes, arme, crédits... en bas.

Rendu avec pygame. Les textes, dégradés et logos sont préparés une fois avec Pillow puis gardés en cache.
"""

import math
import os
import time
from collections import OrderedDict

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .hd_coin import CoinDoors, coin_rates
from .hd_credits import CreditsBar
from .hd_fight import FightFX
from .hd_games import SCENES as _SCENES_117
from .hd_games2 import SCENES as _SCENES_118
from .hd_games3 import SCENES as _SCENES_119
from .hd_games4 import SCENES as _SCENES_120
from .hd_games5 import SCENES as _SCENES_121
from .hd_games6 import SCENES as _SCENES_122
from .hd_games7 import SCENES as _SCENES_123
from .hd_games8 import SCENES as _SCENES_124
from .hd_games9 import SCENES as _SCENES_125
from .hd_games10 import SCENES as _SCENES_126
from .hd_games11 import SCENES as _SCENES_127
from .hd_games13 import SCENES as _SCENES_CPS_SHOOT
from .hd_games14 import SCENES as _SCENES_CPS_ACTION
from .hd_games16 import SCENES as _SCENES_CPS_SMALL
from .hd_cave import SCENES as _SCENES_CAVE
from .hd_panels import SCENES as _SCENES_CPS_PANELS
from .hd_spf import SCENES as _SCENES_SPF
from .hd_games6 import SCENES_PB1 as _SCENES_PB1
from .hd_mercs import SCENES as _SCENES_MERCS
from .hd_squad import SCENES as _SCENES_SQUAD
from .hd_moves import draw_inputs, draw_panel, draw_wins
from .hd_book import draw_book
from .hd_pad import draw_pad
from .hd_specials import draw_specials, fighter_rows, hyper_rows, power_label, timer_name
from .hd_mslug import MetalSlugScene, family
from .i18n import tr
from .memvalues import distinct

AMBER, RED, CREAM, LINE = (255, 168, 48), (255, 52, 30), (235, 225, 205), (168, 112, 30)
GREY = (150, 150, 165)
# the fighters' names (1.33): cream letters with a black outline, P1, P2 and the teams outlined too, no glow. They
# were red with a red glow, which melted into the warm stages. / Les noms des combattants : lettres crème à contour noir,
# P1, P2 et les équipes aussi, sans lueur. Ils étaient rouges à lueur rouge, fondus dans les décors chauds.
INK = (10, 8, 14)
TEAM_GREY, TEAM_DONE = (205, 210, 225), (150, 152, 165)
# the game's own colours (1.33 test 6): player 1's name and score in blue, player 2's or the CPU's in red
# les couleurs du jeu : le nom et le score du joueur 1 en bleu, ceux du joueur 2 ou du CPU en rouge
P1_BLUE, P2_RED = (92, 172, 255), (255, 84, 64)


def side_color(side):
    return P1_BLUE if side == "p1" else P2_RED
MAX_INK = (70, 36, 6)
BARS = {"g": ((48, 240, 160), (20, 150, 110)), "y": ((255, 214, 60), (190, 130, 20)), "r": ((255, 70, 50), (160, 30, 20))}
FONT_FILES = {"black": "Inter-Black.otf", "xbold": "Inter-ExtraBold.otf", "bold": "Inter-Bold.otf",
              "logo": "InterDisplay-BlackItalic.otf", "stencil": "BlackOpsOne-Regular.ttf"}
FALLBACK_FONTS = ("C:\\Windows\\Fonts\\arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
# étiquettes (français, anglais) : tr() au moment du dessin, la langue est choisie après l'import
CHIPS = (("lives", ("VIES", "LIVES")), ("lives_p2", ("VIES J2", "LIVES P2")), ("bombs", ("BOMBES", "BOMBS")),
         ("bombs_p2", ("BOMBES J2", "BOMBS P2")), ("prisoners", ("PRISONNIERS", "PRISONERS")), ("rings", ("ANNEAUX", "RINGS")),
         ("time", ("TEMPS", "TIME")), ("record", ("RECORD", "HI-SCORE")), ("credits", ("CRÉDITS", "CREDITS")))
GAME_SCENES = dict(_SCENES_117, **_SCENES_118, **_SCENES_119, **_SCENES_120, **_SCENES_121, **_SCENES_122, **_SCENES_123,
                   **_SCENES_124, **_SCENES_125, **_SCENES_126,
                   **_SCENES_127,     # Neo Geo games done one by one
                   **_SCENES_CPS_SHOOT, **_SCENES_CPS_ACTION,
                   **_SCENES_CPS_SMALL,     # Capcom CPS games done one by one
                   **_SCENES_CAVE)          # the Cave games (1.31)
GAME_SCENES.update(_SCENES_CPS_PANELS)       # the Capcom games with characters, shown like Metal Slug (1.30)
GAME_SCENES.update(_SCENES_SPF)              # Super Puzzle Fighter II Turbo, its wells read gem by gem (1.34)
GAME_SCENES.update(_SCENES_PB1)              # Puzzle Bobble as in the game (1.35)
GAME_SCENES.update(_SCENES_MERCS)            # Mercs laid out like Metal Slug, its boss announced (1.36)
GAME_SCENES.update(_SCENES_SQUAD)            # Shock Troopers 2nd Squad laid out like Metal Slug, its power levels (1.39.2)
MSLUG_WEAPONS = {0: ("PISTOLET", "HANDGUN"), 1: ("FUSIL À POMPE", "SHOTGUN"), 2: ("LANCE-FLAMMES", "FLAMETHROWER"),
                 3: ("LANCE-ROQUETTES", "ROCKET LAUNCHER"), 4: ("MITRAILLETTE", "MACHINE GUN")}



def _where(e):
    """Where an error came from, the last four places. / L'endroit d'une erreur, les quatre derniers appels."""
    import traceback
    return " < ".join(f"{os.path.basename(f.filename)}:{f.lineno}" for f in traceback.extract_tb(e.__traceback__)[::-1][:4])

def _num(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return v
    return None


class ZoomedHD:
    """The marquee seen bigger by what draws through it: its S() gives z times the pixels (trial without the stage, the
    panel of the moves). tall: the gauge on its own line over the moves. / Le fronton vu en plus gros par ce qui dessine
    à travers lui. tall : la jauge sur sa ligne au-dessus des coups."""

    def __init__(self, hd, z, tall=False):
        self._hd, self._z, self.tall = hd, z, tall
        self.s = hd.s * z

    def S(self, v):
        return self._hd.S(v * self._z)

    def __getattr__(self, name):
        return getattr(self._hd, name)


class HDRenderer:
    FPS = 25        # the waiting screen and the plain screen: one picture every other step of the engine. They asked for
                    # 40 and got these 25 since the first day, the figure now says it (1.40.2) / l'écran d'attente et
                    # l'écran simple : une image un pas du moteur sur deux, ce qu'ils ont toujours eu

    def __init__(self, pg, size, root, cfg=None, log=print, logos=None):
        self.pg = pg
        self.W, self.H = size
        self.s = min(self.W / 1920.0, self.H / 460.0)
        self.root = root
        self.log = log
        self.fonts = {}
        self.fits = {}
        self.metrics = {}
        self.scaled = OrderedDict()
        self.cache = OrderedDict()
        self.bars = {}
        self.trails = {}
        self.logo_key = None
        self.logo = None
        self.logo_file = False
        self.logo_retry = 0.0
        self.fitted = {}
        if logos is None and (cfg or {}).get("logos", True):
            from .launchbox import LogoFinder
            logos = LogoFinder(root, cfg, log)
        self.logos = logos
        self.bg = self._background()
        self.badge = self._badge()
        self.clock = time.monotonic           # remplacé par une horloge simulée pour les vidéos de démo
        self.themed = (cfg or {}).get("themes", True)
        self.mslug = None
        self.fight = None
        self.game_scene = None        # (key, scene) of the game played, games done one by one (hd_games)
        self.scene_key = None         # the game those three were built for (1.40.2) / le jeu pour lequel ils sont faits
        self.coins_on = (cfg or {}).get("coins", True)   # fighting games: coin doors on the attract screen
        self.coins = None
        self.ach_serial = None        # the RetroAchievements unlock being shown, and since when (1.41)
        self.ach_t0 = -99.0
        self.ach_key = None           # (unlock, place) the name was laid out for / pour lequel le nom a été mis en page
        self.ach_title = (82, [""])
        self.ach_top = False          # the scene keeps its middle for itself (a fight and its life bars) / garde son milieu
        self.ach_veil = None
        # the fights without their stage (1.41): on black, and where the game lists its desperation moves, its logo small
        # and those moves bigger. "fight_stage" in the settings of the marquee brings the stage back.
        # ARCADEDMD_FIGHT_STAGE=1 or 0 decides for the tools.
        # les combats sans leur décor : sur noir, et là où le jeu liste ses coups désespérés, son logo en petit et ces
        # coups en plus gros. "fight_stage" dans les réglages du marquee remet le décor.
        stage = os.environ.get("ARCADEDMD_FIGHT_STAGE")
        self.fight_plain = not (stage == "1" if stage in ("0", "1") else bool((cfg or {}).get("fight_stage")))
        self.ach_low = False          # the life bars are near the top: an achievement comes at the bottom / en bas
        # there, the panel under a player's name lists every move of his fighter (hd_book), unless "fight_book" is
        # false in the settings of the marquee. ARCADEDMD_FIGHT_BOOK=1 or 0 decides for the tools.
        # là, le panneau sous le nom d'un joueur liste tous les coups de son combattant, sauf si "fight_book" est faux.
        book = os.environ.get("ARCADEDMD_FIGHT_BOOK")
        self.fight_book = book == "1" if book in ("0", "1") else (cfg or {}).get("fight_book") is not False
        self.book_k, self.book_w, self.book_lay = {}, {}, {}
        self.fight_pad = os.environ.get("ARCADEDMD_FIGHT_PAD") == "1"   # trial: the stick and buttons in the middle (hd_pad)
        self.fight_compact = os.environ.get("ARCADEDMD_FIGHT_COMPACT") != "0"   # test: _fight_compact, on with the book
        # trial: no logo over the timer, which takes its room, and the game's name behind the whole screen instead
        # ("none" no name at all, "line", "poster", "outline", "books", "number", "caption", "logo")
        # / essai : plus de logo au-dessus du chrono, qui prend sa place, et le nom du jeu en fond d'écran à la place
        self.fight_mark = os.environ.get("ARCADEDMD_FIGHT_MARK", "")
        self.fight_mark_level = int(os.environ.get("ARCADEDMD_FIGHT_MARK_LEVEL", "0") or 0)
        self.inputs_strip = False
        self.fx_sheet = self.wins_buf = None
        self.compact_kept = {}
        self.plain_buf = None
        self.plain_jobs = []
        self.compact_sides, self.compact_game, self.compact_names, self.compact_wins = [], {}, {}, False
        self.compact_on = self.compact_both = False
        self.compact_teams, self.team_size = {}, {}
        self.intro_serial = 0         # game logo when a game starts (the engine counts the starts)
        self.intro_t0 = None
        self.intro_len = 2.6
        self.logo_alpha = 1.0         # logo of the scene, hidden during the intro
        self.logo_rect = None         # where the scene drew its logo
        self.enter = 1.0              # attract screen coming in after the intro
        self.veil = None
        self.flash_glow = None
        # the backdrops a little darker, so that the information stands out ("dim" in the preview section, 0 to 80 %)
        # les décors un peu assombris, pour que les infos ressortent (« dim » dans la section preview, de 0 à 80 %)
        try:
            self.dim = max(0, min(80, int((cfg or {}).get("dim", 30))))
        except (TypeError, ValueError):
            self.dim = 30
        # the fighting games darker still, their names, bars and buttons over the stage (1.32 test 5, "dim_fight")
        # les jeux de combat plus sombres encore, leurs noms, barres et boutons par-dessus le décor
        try:
            self.dim_fight = max(0, min(80, int((cfg or {}).get("dim_fight", 55))))
        except (TypeError, ValueError):
            self.dim_fight = 55
        self.dim_veils = {}
        # the look of the stages of The King of Fighters '98: "cartoon" (inked, 1.33) or "flat" (as drawn in 1.32)
        # le style des décors de KOF '98 : "cartoon" (encré) ou "flat" (tels que dessinés en 1.32)
        from . import hd_themes18
        style = str((cfg or {}).get("stage_style", "cartoon")).lower()
        hd_themes18.STYLE["name"] = style if style in ("cartoon", "flat") else "cartoon"
        self.credit_pills = {}
        self.fight_cbar = None        # the credits of the fights, as in Metal Slug / les crédits des combats

    # ------------------------------------------------------------ outils
    def dim_veil(self, size, level=None):
        """The dark veil laid on every backdrop, or None. level: its own darkness, in percent (the fights).
        / Le voile sombre posé sur chaque décor, ou None. level : son propre assombrissement, en pour cent."""
        level = self.dim if level is None else level
        if level <= 0:
            return None
        v = self.dim_veils.get((size, level))
        if v is None:
            v = self.dim_veils[(size, level)] = self.pg.Surface(size).convert()
            v.fill((0, 0, 0))
            v.set_alpha(int(level * 255 / 100))
        return v

    def S(self, v):
        return int(round(v * self.s))

    def _surf(self, img):
        pg = self.pg
        fn = getattr(pg.image, "frombytes", None) or pg.image.fromstring
        surf = fn(img.tobytes(), img.size, img.mode)
        try:
            return surf.convert_alpha() if img.mode == "RGBA" else surf.convert()
        except pg.error:                         # pas encore de fenêtre (tests)
            return surf

    def font(self, key, size):
        k = (key, size)
        f = self.fonts.get(k)
        if f is None:
            paths = [os.path.join(self.root, "fonts", FONT_FILES.get(key, FONT_FILES["black"]))] + list(FALLBACK_FONTS)
            for p in paths:
                try:
                    f = ImageFont.truetype(p, size)
                    break
                except OSError:
                    continue
            if f is None:
                f = ImageFont.load_default()
            self.fonts[k] = f
        return f

    def text(self, text, key, size, color, glow=0.5, outline=None, stroke=0):
        """Texte prêt à poser (surface, lueur), gardé en cache. outline et stroke (1.33) : un contour d'une autre
        couleur, de stroke pixels, autour des lettres ; la largeur donnée reste celle des lettres."""
        ck = (text, key, size, color, glow, outline, stroke)
        hit = self.cache.get(ck)
        if hit is not None:
            self.cache.move_to_end(ck)
            return hit
        f = self.font(key, size)
        l, t, r, b = f.getbbox(text) if text else (0, 0, 1, 1)
        pad = int(size * 0.45) + 4 if glow else 2
        stroke = int(stroke) if outline is not None else 0
        pad = max(pad, stroke + 2)
        w, h = max(1, r - l) + 2 * pad, max(1, b - t) + 2 * pad
        if stroke > 0:                                            # the outline under the letters / le contour sous les lettres
            img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(img).text((pad - l, pad - t), text, font=f, fill=tuple(color) + (255,), stroke_width=stroke,
                                     stroke_fill=tuple(outline) + (255,))
            alpha = img.getchannel("A")
        else:
            alpha = Image.new("L", (w, h), 0)
            ImageDraw.Draw(alpha).text((pad - l, pad - t), text, font=f, fill=255)
            img = Image.new("RGBA", (w, h), tuple(color) + (0,))
            img.putalpha(alpha)
        out = {"surf": self._surf(img), "w": r - l, "h": b - t, "pad": pad, "key": ck}
        if glow:
            gl = Image.new("RGB", (w, h))
            gl.paste(tuple(int(c * glow) for c in color), (0, 0, w, h), alpha.filter(ImageFilter.MaxFilter(3)))
            out["glow"] = self._surf(gl.filter(ImageFilter.GaussianBlur(max(2, size * 0.16))))
        self.cache[ck] = out
        while len(self.cache) > 400:
            self.cache.popitem(last=False)
        return out

    def put(self, screen, t, x, y, align="left", valign="top", scale=1.0, alpha=1.0):
        """Pose un texte. (x, y) vise le bord ou le centre des lettres elles-mêmes. Renvoie la largeur.
        alpha < 1 : texte transparent (sa lueur disparaît sous 0,55)."""
        pg = self.pg
        surf, glow = t["surf"], t.get("glow")
        if scale != 1.0:
            scale = round(scale * 50) / 50.0                     # tailles gardées en cache (pas de 2 %)
            size = (max(1, int(surf.get_width() * scale)), max(1, int(surf.get_height() * scale)))
            if size[0] * size[1] > 250000:                       # très grand texte qui grossit (bandeau) : rapide
                surf = pg.transform.scale(surf, size)
                glow = pg.transform.scale(glow, size) if glow is not None else None
            else:
                sk = (t.get("key"), scale)
                hit = self.scaled.get(sk) if sk[0] is not None else None
                if hit is None:
                    hit = (pg.transform.smoothscale(surf, size), pg.transform.smoothscale(glow, size) if glow is not None else None)
                    if sk[0] is not None:
                        self.scaled[sk] = hit
                        while len(self.scaled) > 120:     # 300 until 1.40.2: a score that pops leaves ten sizes of
                            self.scaled.popitem(last=False)   # each of its values here, 100 MB kept for good
                surf, glow = hit
        w, h, pad = t["w"] * scale, t["h"] * scale, t["pad"] * scale
        ix = x if align == "left" else (x - w / 2 if align == "center" else x - w)
        iy = y if valign == "top" else (y - h / 2 if valign == "middle" else y - h)
        pos = (int(ix - pad), int(iy - pad))
        if glow is not None and alpha > 0.55:
            screen.blit(glow, pos, special_flags=pg.BLEND_RGB_ADD)
        if alpha < 1.0:
            surf.set_alpha(max(0, int(255 * alpha)))
            screen.blit(surf, pos)
            surf.set_alpha(255)
        else:
            screen.blit(surf, pos)
        return w

    def fit_size(self, text, key, size, max_w, min_size=10):
        """Taille de police pour que le texte tienne dans max_w pixels (mémorisée)."""
        ck = (text, key, size, max_w, min_size)
        hit = self.fits.get(ck)
        if hit is not None:
            return hit
        s0 = size
        while size > min_size:
            l, _, r, _ = self.font(key, size).getbbox(text)
            if r - l <= max_w:
                break
            size = int(size * 0.9)
        if len(self.fits) > 2000:
            self.fits.clear()
        self.fits[(text, key, s0, max_w, min_size)] = size
        return size

    def _glyph(self, key, size, c):
        """Mesures d'un caractère : (décalage gauche, haut de l'encre, avance, bas de l'encre)."""
        k = (key, size, c)
        m = self.metrics.get(k)
        if m is None:
            f = self.font(key, size)
            l, t, r, b = f.getbbox(c) if c.strip() else (0, 0, 0, 0)
            m = self.metrics[k] = (l, t, f.getlength(c), b, r)
        return m

    def text_width(self, text, key, size):
        """Largeur de l'encre, du premier au dernier caractère."""
        if not text:
            return 0
        return sum(self._glyph(key, size, c)[2] for c in text[:-1]) + self._glyph(key, size, text[-1])[4]

    def put_number(self, screen, text, key, size, color, x, y, align="left", valign="top", scale=1.0, glow=0.5):
        """Nombre posé chiffre par chiffre : un score qui défile ne redessine aucun texte."""
        total = self.text_width(text, key, size) * scale
        x0 = x if align == "left" else (x - total / 2 if align == "center" else x - total)
        _, top, _, bottom, _ = self._glyph(key, size, "0")
        if valign == "middle":
            y -= (bottom - top) * scale / 2
        elif valign == "bottom":
            y -= (bottom - top) * scale
        pen = 0.0
        for c in text:
            l, t, adv, _, _ = self._glyph(key, size, c)
            if c.strip():
                self.put(screen, self.text(c, key, size, color, glow), x0 + (pen + l) * scale, y + (t - top) * scale,
                         scale=scale)
            pen += adv                                            # scaled once, above / agrandi une seule fois
        return total

    # ------------------------------------------------------------ éléments fixes
    def _background(self):
        W, H = self.W, self.H
        bg = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(bg)
        for y in range(H):
            k = y / max(1, H)
            d.line([0, y, W, y], fill=(int(7 + 9 * k), int(9 + 5 * k), int(22 + 16 * k)))
        streak = Image.new("L", (W, H), 0)
        sd = ImageDraw.Draw(streak)
        step, wd, sl = max(40, self.S(140)), max(10, self.S(46)), self.S(200)
        for i, x in enumerate(range(-sl * 2, W + sl * 2, step)):      # rayures obliques très discrètes
            sd.polygon([(x, 0), (x + wd, 0), (x + wd - sl, H), (x - sl, H)], fill=10 + (i % 3) * 4)
        bg = Image.composite(Image.new("RGB", (W, H), (60, 90, 170)), bg, streak)
        vign = Image.new("L", (W, H), 0)
        ImageDraw.Draw(vign).ellipse([-W // 6, -H // 2, W + W // 6, H + H // 2], fill=255)
        vign = vign.filter(ImageFilter.GaussianBlur(max(20, self.S(120))))
        return self._surf(Image.composite(bg, Image.new("RGB", (W, H)), vign))

    def _badge(self):
        w, h = self.S(200), self.S(160)
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(img).rounded_rectangle([0, 0, w - 1, h - 1], radius=self.S(26), fill=(14, 16, 34, 235),
                                              outline=CREAM + (255,), width=max(2, self.S(4)))
        return self._surf(img)

    def _bar(self, w, h, side):
        key = (w, h, side)
        b = self.bars.get(key)
        if b is not None:
            return b
        sl = self.S(26)
        shape = [(sl, 0), (w - 1, 0), (w - 1 - sl, h - 1), (0, h - 1)] if side == "left" else \
                [(0, 0), (w - 1 - sl, 0), (w - 1, h - 1), (sl, h - 1)]
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).polygon(shape, fill=255)

        def solid(color):
            img = Image.new("RGBA", (w, h), tuple(color) + (0,))
            img.putalpha(mask)
            return self._surf(img)

        def gradient(top, bottom):
            img = Image.new("RGB", (w, h))
            d = ImageDraw.Draw(img)
            for i in range(h):
                k = i / max(1, h - 1)
                d.line([0, i, w, i], fill=tuple(int(top[j] * (1 - k) + bottom[j] * k) for j in range(3)))
            hi = max(1, self.S(3))
            d.line([0, hi, w, hi], fill=(235, 255, 248))
            img = img.convert("RGBA")
            img.putalpha(mask)
            return self._surf(img)

        line = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(line).line(shape + [shape[0]], fill=CREAM + (255,), width=max(2, self.S(4)))
        # the empty part stays dark and neutral: a nearly empty bar must not look full and red (X-Men, the cabinet)
        # la partie vide reste sombre et neutre : une barre presque vide ne doit pas paraître pleine et rouge
        b = {"back": solid((24, 26, 34)), "trail": solid((255, 235, 235)), "line": self._surf(line),
             "red": solid((225, 30, 30)), "white": solid((255, 255, 255)),
             "fill": {k: gradient(*v) for k, v in BARS.items()}}
        self.bars[key] = b
        return b

    def draw_bar(self, screen, x, y, w, h, frac, trail, side, dm=None):
        """dm: the bar taking a desperation move (FightFX.dm.bar, 1.33 test 51), jolted, its lost part red, the part just
        lost white. / la barre qui prend un coup désespéré : secouée, sa part perdue rouge, la part qui vient de partir blanche."""
        pg = self.pg
        b = self._bar(w, h, side)
        if dm:
            x, y = x + dm.get("dx", 0), y + dm.get("dy", 0)
        screen.blit(b["back"], (x, y))

        def span(f):
            n = int(round(w * max(0.0, min(1.0, f))))
            return (w - n, n) if side == "left" else (0, n)

        tx, tw = span(trail)
        if tw > 0:
            screen.blit(b["red" if dm and dm.get("red") else "trail"], (x + tx, y), area=pg.Rect(tx, 0, tw, h))
        fx, fw = span(frac)
        if fw > 0:
            col = "g" if frac > 0.5 else ("y" if frac > 0.25 else "r")
            screen.blit(b["fill"][col], (x + fx, y), area=pg.Rect(fx, 0, fw, h))
        if dm and dm.get("white"):
            lo, hi = dm["white"]
            ax, aw = span(hi)
            bx, bw_ = span(lo)
            cx0, cx1 = (ax, bx) if side == "left" else (bw_, aw)
            if cx1 > cx0:
                screen.blit(b["white"], (x + cx0, y), area=pg.Rect(cx0, 0, cx1 - cx0, h))
        screen.blit(b["line"], (x, y))

    def trail(self, side, frac, now):
        """Traînée des dégâts : reste 0,3 s sur l'ancienne vie, puis la rattrape en 0,5 s."""
        st = self.trails.get(side)
        if st is None or frac > st["hp"] + 0.005:          # nouveau round, vie remplie
            self.trails[side] = {"hp": frac, "from": frac, "t": now}
            return frac
        if frac < st["hp"] - 0.0001:
            st["from"] = max(self._trail_at(st, now), st["hp"])
            st["hp"], st["t"] = frac, now
        return self._trail_at(st, now)

    @staticmethod
    def _trail_at(st, now):
        dt = now - st["t"]
        if dt < 0.3:
            return st["from"]
        if dt < 0.8:
            return st["from"] - (st["from"] - st["hp"]) * (dt - 0.3) / 0.5
        return st["hp"]

    # ------------------------------------------------------------ logo du jeu
    def _title_logo(self, title):
        """Titre du jeu en métal, quand LaunchBox n'a pas de logo."""
        text = (title or "ARCADE").upper()
        size = self.fit_size(text, "logo", self.S(96), self.S(1100), self.S(30))
        f = self.font("logo", size)
        l, t, r, b = f.getbbox(text)
        pad = self.S(14) + 4
        w, h = r - l + 2 * pad, b - t + 2 * pad
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).text((pad - l, pad - t), text, font=f, fill=255)
        grad = Image.new("RGB", (w, h))
        gd = ImageDraw.Draw(grad)
        for y in range(h):
            k = y / max(1, h - 1)
            if k < 0.45:
                c = (255 - int(40 * k), 255 - int(30 * k), 255)
            elif k < 0.55:
                c = (120, 140, 190)
            else:
                c = (190 + int(40 * (k - 0.55)), 200 + int(30 * (k - 0.55)), 240)
            gd.line([0, y, w, y], fill=c)
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        img.paste((20, 24, 60, 255), (0, 0, w, h), mask.filter(ImageFilter.MaxFilter(max(3, (self.S(9) // 2) * 2 + 1))))
        img.paste(grad, (0, 0), mask)
        return img

    def _logo_image(self, path):
        img = Image.open(path)
        img.load()
        img = img.convert("RGBA")
        box = img.getchannel("A").getbbox()
        return img.crop(box) if box else img

    def logo_for(self, meta, title):
        key = (meta.get("system") or "", meta.get("parent") or "", title)
        now = time.monotonic()
        if key != self.logo_key:
            self.logo_key, self.logo, self.logo_file, self.logo_retry, self.fitted = key, None, False, 0.0, {}
        if not self.logo_file and now >= self.logo_retry:
            path = self.logos.find([key[0], key[1]], title) if self.logos is not None else None
            if path:
                try:
                    self.logo, self.logo_file, self.fitted = self._logo_image(path), True, {}
                except OSError as e:
                    self.log(tr(f"écran HD : logo illisible {path} ({e})", f"HD screen: unreadable logo {path} ({e})"))
            done = self.logos is None or self.logos.ready
            self.logo_retry = float("inf") if (self.logo_file or done) else now + 1.0
            if self.logo is None:
                self.logo = self._title_logo(title)
        return self.logo

    def fit_logo(self, img, max_w, max_h):
        """Logo brought to the size of its box, with its light band (kept until the logo changes)."""
        key = (max_w, max_h)
        fit = self.fitted.get(key)
        if fit is None:
            k = min(max_w / img.width, max_h / img.height, 1.6)
            size = (max(1, int(img.width * k)), max(1, int(img.height * k)))
            small = img.resize(size, Image.LANCZOS)
            white = Image.new("RGBA", size, (255, 255, 255, 0))
            white.putalpha(small.getchannel("A"))
            band_w = max(8, size[1] // 2)
            band = Image.new("RGBA", (band_w * 3, size[1]), (255, 255, 255, 0))
            bd = ImageDraw.Draw(band)
            for i in range(band_w * 3):                   # bande de lumière en biais, bords doux
                a = int(150 * max(0.0, 1 - abs(i - band_w * 1.5) / (band_w * 0.9)))
                bd.line([(i + size[1] // 3, 0), (i - size[1] // 3, size[1])], fill=(255, 255, 255, a), width=2)
            fit = {"surf": self._surf(small), "mask": self._surf(white), "band": self._surf(band), "w": size[0], "h": size[1]}
            self.fitted[key] = fit
        return fit

    def shine(self, screen, fit, x, top, ph, alpha=1.0):
        """Light band across the logo (ph from 0 to 1)."""
        pg = self.pg
        bw = fit["band"].get_width()
        tmp = pg.Surface((fit["w"], fit["h"]), pg.SRCALPHA)
        tmp.blit(fit["band"], (int(-bw + (fit["w"] + bw) * ph), 0))
        tmp.blit(fit["mask"], (0, 0), special_flags=pg.BLEND_RGBA_MULT)
        if alpha < 0.99:
            tmp.set_alpha(int(255 * alpha))
        screen.blit(tmp, (x, top))

    def draw_logo(self, screen, img, cx, y, max_w, max_h, now, valign="top"):
        if img is None:
            return 0
        fit = self.fit_logo(img, max_w, max_h)
        x = int(cx - fit["w"] / 2)
        top = int(y - fit["h"] / 2) if valign == "middle" else int(y)
        self.logo_rect = (x, top, fit["w"], fit["h"])      # where the logo intro ends
        a = self.logo_alpha                                # 0 during the game's logo intro
        if a <= 0.01:
            return fit["h"]
        if a < 0.99:
            fit["surf"].set_alpha(int(255 * a))
            screen.blit(fit["surf"], (x, top))
            fit["surf"].set_alpha(255)
        else:
            screen.blit(fit["surf"], (x, top))
        ph = (now % 4.5) / 0.9                             # reflet toutes les 4,5 s
        if ph <= 1.0:
            self.shine(screen, fit, x, top, ph, a)
        return fit["h"]

    # ------------------------------------------------------------ dessin d'une image
    def render(self, screen, eng):
        now = self.clock()
        self.lights = getattr(eng, "lights", None)                # the LEDs of the cabinet (1.39) / les LED de la borne
        if eng.mode != "game":
            screen.fill((0, 0, 0))
            self.FPS = HDRenderer.FPS
            self.intro_t0 = None
            return
        lt = self._intro_time(eng, now)
        cross = 1.0 if lt is None else max(0.0, min(1.0, (lt - (self.intro_len - 0.45)) / 0.45))
        self.logo_alpha = 1.0 if lt is None else 0.0       # the intro's logo goes to the scene's logo at the end
        self.enter = cross
        self.logo_rect = None
        self.ach_top = self.ach_low = False
        self._render_scene(screen, eng, now)
        self.logo_alpha = self.enter = 1.0
        if lt is not None:
            self._draw_intro(screen, now, lt, cross)
        self._draw_achievement(screen, eng, now)

    ACH_SECONDS = 6.0

    def _achievement_title(self, title, room, z=1.0):
        """(size, lines) for the name of an achievement that has room pixels: one line as big as it fits, else two
        lines, the last one cut short when even that is not enough. z: the scale of the band.
        / (taille, lignes) pour le nom d'un succès : une ligne aussi grosse que possible, sinon deux lignes, la dernière
        coupée si même cela ne suffit pas."""
        def width(text, size):
            return self.font("black", self.S(size * z)).getlength(text)
        for size in (82, 72, 62, 54):
            if width(title, size) <= room:
                return size, [title]
        size, words = 44, title.split()
        cuts = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
        fits = [c for c in cuts if width(c[0], size) <= room]
        if not fits:                                               # one word wider than the band / un mot plus large que le bandeau
            a = title
            while a and width(a + "…", size) > room:
                a = a[:-1]
            return size, [a + "…"]
        a, b = min(fits, key=lambda c: max(width(c[0], size), width(c[1], size)))
        if width(b, size) > room:
            a, b = fits[-1]                                        # the first line as full as it goes / la première ligne pleine
            while b and width(b + "…", size) > room:
                b = b[:-1].rstrip()
            b += "…"
        return size, [a, b]

    @staticmethod
    def _cup(pg, target, cx, cy, c, color):
        """A cup, c pixels for one of its 54 units. / Une coupe."""
        pg.draw.polygon(target, color, [(cx - 22 * c, cy - 26 * c), (cx + 22 * c, cy - 26 * c), (cx + 16 * c, cy + 2 * c),
                                        (cx, cy + 12 * c), (cx - 16 * c, cy + 2 * c)])
        for side in (-1, 1):
            pg.draw.circle(target, color, (int(cx + side * 24 * c), int(cy - 14 * c)), max(2, int(10 * c)), width=max(2, int(4 * c)))
        pg.draw.rect(target, color, (cx - 4 * c, cy + 8 * c, 8 * c, 12 * c))
        pg.draw.rect(target, color, (cx - 16 * c, cy + 20 * c, 32 * c, 7 * c))

    def _draw_achievement(self, screen, eng, now):
        """An achievement unlocked on RetroAchievements (1.41), for six seconds over whatever scene is on. The cup
        strikes, a band opens from it across the whole marquee with the name of the achievement, its points and the
        count of the game's achievements, which gains a notch. The band takes the middle of the marquee, or its top
        when the scene keeps its middle for itself (a fight and its life bars, ach_top).
        / Un succès débloqué sur RetroAchievements, pendant six secondes par-dessus la scène en cours. La coupe frappe,
        un bandeau s'ouvre sur toute la largeur du fronton avec le nom du succès, ses points et le compteur des succès
        du jeu, qui gagne un cran. Le bandeau prend le milieu du fronton, ou le haut quand la scène garde son milieu
        (un combat et ses barres de vie)."""
        ev = getattr(eng, "achievement", None)
        if not isinstance(ev, dict):
            return
        if ev.get("serial") != self.ach_serial:
            self.ach_serial, self.ach_t0 = ev.get("serial"), now
        u, D = now - self.ach_t0, self.ACH_SECONDS
        if u < 0 or u > D:
            return

        def ease(p):
            return 1.0 - (1.0 - max(0.0, min(1.0, p))) ** 3

        def back(p):
            p = max(0.0, min(1.0, p)) - 1.0
            return p * p * (2.9 * p + 1.9) + 1.0

        pg, W, H = self.pg, self.W, self.H
        top = bool(self.ach_top)
        low = top and bool(self.ach_low)                           # a fight moved up: the bars are near the top
        z = 0.7 if top else 1.0

        def Z(v):
            return self.S(v * z)

        gold, cream, amber, ink = (255, 214, 120), (235, 225, 205), (255, 168, 48), (20, 16, 26)
        hb = Z(196)
        y0 = H - hb if low else 0 if top else (H - hb) // 2
        cx, cy, xr, tx0 = W // 2, y0 + hb // 2, W - self.S(48), Z(276)
        pts = int(ev.get("points") or 0)
        n, of = ev.get("n"), ev.get("of")
        counted = isinstance(n, int) and isinstance(of, int) and 0 < n <= of
        t_pts = self.text(tr("1 POINT", "1 POINT") if pts == 1 else f"{pts} POINTS", "black", Z(50), gold, glow=0)
        if self.ach_key != (self.ach_serial, top):                 # low or not, the same room for the name
            self.ach_key = (self.ach_serial, top)
            right = Z(420) if counted else t_pts["w"]
            self.ach_title = self._achievement_title(str(ev.get("title") or "").upper(), xr - right - Z(60) - tx0, z)
        opened = ease((u - 0.2) / 0.34) * (1.0 - ease((u - (D - 0.56)) / 0.3))
        med = back(u / 0.2) * (1.0 - ease((u - (D - 0.22)) / 0.2))
        ax = max(0.0, min(1.0, (u - 0.46) / 0.3)) * (1.0 - max(0.0, min(1.0, (u - (D - 0.7)) / 0.2)))
        if not top and opened > 0.01:                              # the scene dims behind the band / la scène s'assombrit
            if self.ach_veil is None or self.ach_veil.get_size() != (W, H):
                self.ach_veil = pg.Surface((W, H)).convert()
                self.ach_veil.fill((0, 0, 0))
            self.ach_veil.set_alpha(int(150 * opened))
            screen.blit(self.ach_veil, (0, 0))
        half = int((W / 2 + 2) * opened)
        if half > 0:                                               # the band opens from the cup / le bandeau s'ouvre depuis la coupe
            old = screen.get_clip()
            screen.set_clip(pg.Rect(cx - half, y0, 2 * half, hb).clip(old))
            edge = max(2, Z(6))
            screen.fill(ink, (0, y0, W, hb))
            if not top or low:
                screen.fill(gold, (0, y0, W, edge))
            if not low:
                screen.fill(gold, (0, y0 + hb - edge, W, edge))
            tx = tx0 + int(self.S(26) * (1.0 - ax))
            label, site, f = tr("SUCCÈS DÉBLOQUÉ", "ACHIEVEMENT UNLOCKED"), "RETROACHIEVEMENTS", self.font("black", Z(36))
            down = f.getbbox(site)[1] - f.getbbox(label)[1]        # the accents make the first word taller / les accents
            wl = self.put(screen, self.text(label, "black", Z(36), amber, glow=0), tx, y0 + Z(26), alpha=ax)
            if ax > 0.02:
                screen.fill(gold, (tx + wl + Z(18), y0 + Z(26) + down + Z(10), Z(8), Z(8)))
            self.put(screen, self.text(site, "black", Z(36), tuple(int(v * 0.72) for v in cream), glow=0),
                     tx + wl + Z(44), y0 + Z(26) + down, alpha=ax)
            size, lines = self.ach_title
            for i, text in enumerate(lines):
                mid = Z(124) if len(lines) == 1 else Z(102 + 50 * i)
                self.put(screen, self.text(text, "black", Z(size), cream, glow=0), tx, y0 + mid, "left", "middle", alpha=ax)
            if counted:
                got = u >= 1.15                                    # the game's count gains a notch / le compteur gagne un cran
                self.put(screen, t_pts, xr, y0 + Z(30), "right", alpha=ax)
                line = tr(f"{n if got else n - 1} SUR {of}", f"{n if got else n - 1} OF {of}")
                self.put(screen, self.text(line, "black", Z(40), cream, glow=0), xr, y0 + Z(98), "right", alpha=ax)
                if ax > 0.02:
                    bw, by, bh = Z(420), y0 + Z(162), Z(22)
                    bx = xr - bw
                    dim = tuple(int(v * 0.24) for v in cream)
                    pop = 1.0 + 1.6 * (1.0 - ease((u - 1.15) / 0.35)) if got else 1.0
                    if of <= 64:
                        step = bw / of
                        for i in range(of):
                            new = got and i == n - 1
                            col = (255, 255, 255) if new and u < 1.6 else gold if i < n - 1 or new else dim
                            hh = int(bh * pop) if new else bh
                            screen.fill(col, (int(bx + i * step), by - hh // 2, max(2, int(step) - max(1, Z(3))), hh))
                    else:                                          # too many for notches: a bar / trop pour des crans : une barre
                        screen.fill(dim, (bx, by - bh // 2, bw, bh))
                        screen.fill(gold, (bx, by - bh // 2, int(bw * (n - 1) / of), bh))
                        if got:
                            hh = int(bh * pop)
                            screen.fill((255, 255, 255) if u < 1.6 else gold,
                                        (bx + int(bw * (n - 1) / of), by - hh // 2, max(Z(6), int(bw / of)), hh))
            else:
                self.put(screen, t_pts, xr, y0 + Z(124), "right", "middle", alpha=ax)
            screen.set_clip(old)
        if u < 0.6:                                                # the strike / le choc
            k = u / 0.6
            r, wd = Z(60 + 420 * ease(k)), max(1, Z(10 * (1.0 - k) + 1))
            ring = pg.Surface((2 * r + 4, 2 * r + 4), pg.SRCALPHA)
            pg.draw.circle(ring, gold + (int(230 * (1.0 - k)),), (r + 2, r + 2), r, width=wd)
            screen.blit(ring, (cx - r - 2, cy - r - 2))
        if med > 0.01:
            mx = int(cx - (cx - Z(160)) * opened)
            r = max(2, int(Z(78) * med))
            pg.draw.circle(screen, (34, 26, 14), (mx, cy), r)
            pg.draw.circle(screen, gold, (mx, cy), r, width=max(2, int(Z(8) * med)))
            self._cup(pg, screen, mx, cy + Z(2) * med, self.S(1.9 * z) * med, gold)

    # ------------------------------------------------------------ logo du jeu au lancement
    def _intro_time(self, eng, now):
        """Seconds since the game started, while its logo intro is on, otherwise None."""
        serial = getattr(eng, "intro_serial", 0)
        if serial != self.intro_serial:
            self.intro_serial = serial
            self.intro_t0 = now
            try:
                self.intro_len = max(1.0, min(10.0, float((getattr(eng, "intro_cfg", None) or {}).get("seconds", 2.6))))
            except (TypeError, ValueError):
                self.intro_len = 2.6
        if self.intro_t0 is None:
            return None
        lt = now - self.intro_t0
        if lt < 0 or lt >= self.intro_len:
            self.intro_t0 = None
            return None
        return lt

    def _draw_intro(self, screen, now, lt, cross):
        """The logo comes in big on a dark screen, with a white flash and a light sweep, then takes its place."""
        pg, W, S = self.pg, self.W, self.S
        fade = min(1.0, lt / 1.6)
        dark = int(255 * (1 - fade) * 0.95)
        if dark > 0:
            if self.veil is None or self.veil.get_size() != screen.get_size():
                self.veil = pg.Surface(screen.get_size()).convert()
                self.veil.fill((0, 0, 0))
            self.veil.set_alpha(dark)
            screen.blit(self.veil, (0, 0))
        if 0.45 < lt < 1.2:                                          # white flash when it lands
            k = max(0.0, 1 - abs(lt - 0.6) / 0.6) * 0.35
            if self.flash_glow is None:                              # soft ellipse, blurred small then enlarged (quick)
                gw, gh = S(1040) + S(240), S(260) + S(240)
                q = 4
                m = Image.new("L", (max(4, gw // q), max(4, gh // q)), 0)
                ImageDraw.Draw(m).ellipse([S(120) / q, S(120) / q, (gw - S(120)) / q, (gh - S(120)) / q], fill=255)
                m = m.filter(ImageFilter.GaussianBlur(max(1, S(60) / q))).resize((gw, gh), Image.BILINEAR)
                self.flash_glow = self._surf(Image.merge("RGB", (m, m, m)))
            g = self.flash_glow.copy()
            v = int(255 * k)
            g.fill((v, v, v), special_flags=pg.BLEND_RGB_MULT)
            screen.blit(g, (int(W / 2 - g.get_width() / 2), int(S(190) - g.get_height() / 2)), special_flags=pg.BLEND_RGB_ADD)
        logo = self.logo
        if logo is None:
            return
        a = min(1.0, lt / 0.3)
        fit = self.fit_logo(logo, S(1000), S(220))
        sc = 0.55 + 0.45 * min(1.0, lt / 0.5) ** 0.5
        sc *= 1.0 + 0.04 * max(0.0, 1 - abs(lt - 0.55) / 0.25)
        w, h, cx, cy = fit["w"] * sc, fit["h"] * sc, W / 2, S(190)
        if cross > 0:                                                # glides to the scene's own logo
            dest = self.logo_rect
            if dest is None:
                a *= 1.0 - cross
            else:
                e = cross * cross * (3 - 2 * cross)
                dx, dy, dw, dh = dest
                cx, cy = cx + (dx + dw / 2 - cx) * e, cy + (dy + dh / 2 - cy) * e
                w, h = w + (dw - w) * e, h + (dh - h) * e
        if a <= 0.01:
            return
        size = (max(1, int(round(w))), max(1, int(round(h))))
        surf = fit["surf"]
        if size != (fit["w"], fit["h"]):
            surf = pg.transform.smoothscale(surf, size)
        x, top = int(cx - size[0] / 2), int(cy - size[1] / 2)
        surf.set_alpha(int(255 * a))
        screen.blit(surf, (x, top))
        surf.set_alpha(255)
        if surf is fit["surf"] and lt >= 0.8:                       # light sweeps across the logo
            ph = ((lt - 0.8) % 1.0) / 0.9
            if ph <= 1.0:
                self.shine(screen, fit, x, top, ph, a)

    def _render_scene(self, screen, eng, now):
        st = eng.state
        vals, meta = st.values, st.meta
        key = meta.get("game") or ""
        title = meta.get("title") or ""
        g = eng.library.get(key) or {}
        if key and key != self.scene_key:
            # another game: the scene of the last one, its backdrops and its effects are given back. They were kept
            # for good, and the memory grew with every game played, 1.5 GB after nine (1.40.2). The same game started
            # again finds its scene ready. / un autre jeu : la scène du précédent, ses décors et ses effets sont rendus
            if self.scene_key is not None:
                self.mslug = self.fight = self.game_scene = self.fight_cbar = None
            self.scene_key = key
        if self.themed and family(key):                       # Metal Slug : décor animé et effets
            if self.mslug is None:
                self.mslug = MetalSlugScene(self)
            self.FPS = MetalSlugScene.FPS
            self.mslug.render(screen, eng, now, self.logo_for(meta, title))
            return
        scene = (g.get("hd") or {}).get("scene") if isinstance(g.get("hd"), dict) else None
        if self.themed and scene in GAME_SCENES:              # Neo Geo games done one by one (1.17): a scene of their own
            if self.game_scene is None or self.game_scene[0] != scene:
                self.game_scene = (scene, GAME_SCENES[scene](self))
            self.FPS = GAME_SCENES[scene].FPS
            self.game_scene[1].render(screen, eng, now, self.logo_for(meta, title))
            return
        self.FPS = HDRenderer.FPS
        fight = (g.get("scene_from") or key) in ("neogeo_combat", "cps_combat", "cave_combat") or ("health" in vals and "health_p2" in vals)
        logo = self.logo_for(meta, title)
        if fight and self.themed:                             # combat : salle de tournoi, étincelles, combos, K.O.
            if self.fight is None:
                self.fight = FightFX(self)
            self.FPS = MetalSlugScene.FPS
            self.fight.update(vals, now, key, g, idle=self._nobody(vals), hist=getattr(st, "hist", None))
            if self.fight_plain:
                self._fight_plain(screen, eng, vals, logo, now)
                return
            target = self.fight.begin(screen, now)
            self.draw_fight(target, eng, vals, logo, now)
            self.fight.end(screen, target, now)
            return
        screen.blit(self.bg, (0, 0))
        if fight:
            self.draw_fight(screen, eng, vals, logo, now)
        else:
            self.draw_generic(screen, eng, vals, logo, now, key)
        self.pg.draw.rect(screen, LINE, (0, self.S(444), self.W, max(2, self.S(8))))

    @staticmethod
    def _nobody(vals):
        """Nobody plays (the game's demo runs): attract screen. / Personne ne joue : écran d'attente."""
        p1m, p2m = vals.get("p1_mode"), vals.get("p2_mode")
        return p1m is not None and p1m not in (1, 2) and p2m not in (1, 2)

    def _pulse(self, now, period=1.2):
        a = 0.55 + 0.45 * (0.5 + 0.5 * math.cos(now * 2 * math.pi / period))
        return round(a * 8) / 8                               # 8 niveaux : textes gardés en cache

    def _invite(self, vals, now):
        credits = _num(vals.get("credits"))
        word = "PRESS START" if credits and credits > 0 else "INSERT COIN"
        return word, tuple(int(c * self._pulse(now)) for c in AMBER)

    def _score(self, screen, eng, name, x, y, align, size, color=AMBER, outline=None):
        """A score, popping as it changes. color and outline (1.33): the fights write it in the player's colour with a
        black outline. / Un score, qui saute quand il change ; les combats l'écrivent à la couleur du joueur, cerné."""
        v = eng.state.values.get(name)
        if v is None:
            return
        pop = 0.0
        t = eng.state.changed_at.get(name)
        if t is not None:
            dt = eng.ctx.t - t
            if 0 <= dt < 0.25:
                pop = 1 - dt / 0.25
        if outline is not None:
            txt = self.text(str(v), "black", size, color, glow=0, outline=outline, stroke=max(2, self.S(4)))
        else:
            txt = self.text(str(v), "black", size, color)
        self.put(screen, txt, x, y, align, scale=1 + 0.2 * pop)

    # ------------------------------------------------------------ jeux de combat
    PLAIN_UP = 80                 # how far the fight moves up once the logo is small, the room left to the moves
    PLAIN_ZOOM = 1.39             # the panel of the moves, as big as the width of a side allows / aussi gros que possible

    def _fight_plain(self, screen, eng, vals, logo, now):
        """The fight screen without its stage (1.41). The screen is drawn on black. Where the game lists its desperation
        moves, the top row is drawn small (scores, logo) and the whole picture moved up, effects included, then the
        panels of moves are drawn bigger in the room gained, with PRESS START big on the side nobody plays. The other
        fighting games keep their screen as it is, on black.
        / L'écran de combat sans son décor. L'écran est dessiné sur noir. Là où le jeu liste ses coups désespérés, la
        rangée du haut est dessinée en petit et toute l'image remontée, effets compris, puis les panneaux de coups sont
        dessinés en plus gros dans la place gagnée, avec PRESS START en grand du côté sans joueur. Les autres jeux de
        combat gardent leur écran tel quel, sur noir."""
        pg = self.pg
        if self.plain_buf is None or self.plain_buf.get_size() != screen.get_size():
            self.plain_buf = pg.Surface(screen.get_size()).convert()
        body = self.plain_buf
        self.plain_jobs = []
        self.compact_sides, self.compact_on = [], False
        target = self.fight.begin(body, now)
        try:
            kind = self.draw_fight(target, eng, vals, logo, now, part="body")
        except Exception as e:
            if not self.fight_compact or os.environ.get("ARCADEDMD_STRICT") == "1":
                raise
            self.fight_compact = False                        # the screen of 1.41 tried instead / celui de la 1.41
            self.log(tr(f"écran de combat serré : {e!r} ({_where(e)}), écran de la 1.41 à la place",
                        f"tighter fight screen: {e!r} ({_where(e)}), the 1.41 screen instead"))
            self.plain_jobs, self.compact_sides = [], []
            target = self.fight.begin(body, now)
            kind = self.draw_fight(target, eng, vals, logo, now, part="body")
        if kind is None and self.fight_compact and self.compact_on:  # trial: the tighter screen, the effects over it
            try:
                screen.fill((0, 0, 0))
                self._fight_compact(screen, target, now)
                return
            except Exception as e:                            # never the whole screen lost for it: the fight screen
                if os.environ.get("ARCADEDMD_STRICT") == "1":  # of 1.41 until the program starts again, and the log
                    raise                                     # says where / jamais tout l'écran perdu pour ça : l'écran
                self.fight_compact = False                    # de la 1.41 jusqu'au prochain lancement
                self.log(tr(f"écran de combat serré : {e!r} ({_where(e)}), écran de la 1.41 à la place",
                            f"tighter fight screen: {e!r} ({_where(e)}), the 1.41 screen instead"))
                self.plain_buf.fill((0, 0, 0))                # the picture drawn again / l'image redessinée
                self.plain_jobs = []
                target = self.fight.begin(body, now)
                kind = self.draw_fight(target, eng, vals, logo, now, part="body")
        self.fight.end(body, target, now)
        screen.fill((0, 0, 0))
        if kind is not None:                                  # nobody plays, or no list of moves: as it is / tel quel
            screen.blit(body, (0, 0))
            return
        screen.blit(body, (0, -self.S(self.PLAIN_UP)))
        self._run_jobs(screen)

    def _run_jobs(self, screen):
        """The panels of moves, each on its own: one that fails is left out and the log says where, the rest of the
        screen stays. / Les panneaux de coups, chacun à part : celui qui plante est laissé de côté, le journal dit où."""
        for job in self.plain_jobs:
            try:
                job(screen)
            except Exception as e:
                if os.environ.get("ARCADEDMD_STRICT") == "1":
                    raise
                said = self.__dict__.setdefault("jobs_said", set())
                msg = f"{e!r} ({_where(e)})"
                if msg not in said:
                    said.add(msg)
                    self.log(tr(f"écran de combat : un panneau de coups laissé de côté, {msg}",
                                f"fight screen: a panel of moves left out, {msg}"))

    COMPACT_GAP = 128              # trial: the books reach this close to the middle / les carnets jusque-là du milieu
    COMPACT_EDGE = 12              # and this close to the sides / et jusque-là des bords
    COMPACT_FRAME = 266            # the top of their frame / le haut de leur cadre
    COMPACT_FOOT = 15              # and how far their bottom stays from the bottom of the screen / et leur bas du bas
    COMPACT_VEIL = 150             # how dark the screen goes under ROUND 1 and FIGHT ! (215 in 1.41) / le voile sous les mots
    COMPACT_BIG = 1.75             # and how much bigger those words are, in the middle of the whole screen
    COMPACT_TEAM = 22              # the team beside a name, the same size on both sides / l'équipe, même taille des deux côtés
    COMPACT_TEAM_END = 132         # and how close to the middle it may come / et jusqu'où elle va vers le milieu
    COMPACT_NAMES = 0.84           # the names under the bars, that much smaller / les noms sous les barres, réduits d'autant
    COMPACT_DM = 51                # the name of a DM on its bar: that much lower than the bars' move up, its top kept in

    def _fight_mark(self, mode):
        """Trial: the name of the game as big as the screen, very dark, to lay behind the fight screen. "line": on one
        line across the screen; "poster": on two lines that fill it; "outline": the same, the letters as outlines;
        "books": one line behind the books of moves; "number": the number of its title as tall as the screen, the rest
        small over it; "logo": the logo of the frontend itself, as wide as the screen. Kept until the game changes.
        / Essai : le nom du jeu grand comme l'écran, très sombre, à poser derrière l'écran de combat."""
        title = (self.logo_key[2] if self.logo_key else "") or ""
        key = ("mark", mode, title, self.fight_mark_level)
        hit = self.compact_kept.get(key)
        if hit is not None:
            return hit[0]
        S, W, H = self.S, self.W, self.H
        level = self.fight_mark_level or (40 if mode == "outline" else 27)
        ink = (level, level + 1, level + 8)                       # a little blue, as the panels / un peu bleu
        img = Image.new("RGB", (W, H), (0, 0, 0))
        d = ImageDraw.Draw(img)
        text = title.upper()
        words = text.split()

        def fit(t, room_w, room_h):
            size = S(600)
            while size > S(20):
                f = self.font("logo", size)
                l, tp, r, b = f.getbbox(t)
                if r - l <= room_w and b - tp <= room_h:
                    return f, (l, tp, r, b)
                size = int(size * 0.96)
            f = self.font("logo", S(20))
            return f, f.getbbox(t)

        def put(t, cx, cy, room_w, room_h, outline=False, shade=ink):
            f, (l, tp, r, b) = fit(t, room_w, room_h)
            xy = (cx - (l + r) // 2, cy - (tp + b) // 2)
            if outline:
                d.text(xy, t, font=f, fill=(0, 0, 0), stroke_width=max(2, S(3)), stroke_fill=shade)
            else:
                d.text(xy, t, font=f, fill=shade)
            return b - tp

        if mode == "logo" and self.logo is not None:
            lg = self.logo
            k = min((W - S(120)) / lg.width, (H - S(40)) / lg.height)
            lg = lg.resize((max(1, int(lg.width * k)), max(1, int(lg.height * k))), Image.LANCZOS)
            dark = Image.new("RGB", lg.size, (0, 0, 0))
            dark.paste(lg.convert("RGB"), (0, 0), lg.getchannel("A"))
            dark = dark.point(lambda v: v * (self.fight_mark_level or 34) // 255)
            img.paste(dark, ((W - lg.width) // 2, (H - lg.height) // 2))
        elif mode == "line" or not words:
            put(text or "ARCADE", W // 2, H // 2, W - S(70), H - S(60))
        elif mode == "books":
            put(text, W // 2, (S(self.COMPACT_FRAME) + H - S(self.COMPACT_FOOT)) // 2, W - S(70), S(150))
        elif mode == "number" and len(words) > 1 and any(c.isdigit() for c in words[-1]):
            put(words[-1], W // 2, H // 2 + S(6), W - S(70), H - S(50))   # the rest of the name is under the timer
        else:                                                     # two lines as even as the words allow
            best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:])))) \
                if len(words) > 1 else 0
            lines = [" ".join(words[:best]), " ".join(words[best:])] if best else [text]
            room_h = (H - S(30)) // len(lines) - S(14)
            for n, t in enumerate(lines):
                cy = H // 2 + int((n - (len(lines) - 1) / 2) * (room_h + S(22)))
                put(t, W // 2, cy, W - S(70), room_h, outline=(mode == "outline"))
        surf = self._surf(img)
        self.compact_kept[key] = (surf,)
        return surf

    def _fight_compact(self, screen, body, now):
        """Trial (ARCADEDMD_FIGHT_COMPACT=1), where a player has his book of moves. The top of the fight screen is laid
        out again from the picture drawn, closer together: the scores smaller and between the top and the bars, the bars
        as wide as before, the names a little smaller under them, the timer and the logo a little smaller in the middle.
        That leaves under the names a line for the buttons pressed. The credits and the wins, narrower, come down to the
        top of the books, which are wider.
        / Essai, là où un joueur a son carnet de coups. Le haut de l'écran de combat est reposé plus serré à partir de
        l'image dessinée : les scores plus petits entre le haut et les barres, les barres aussi larges qu'avant, les
        noms un peu plus petits dessous, le chrono et le logo un peu plus petits au milieu. Ça laisse sous les noms une
        ligne pour les touches appuyées. Les crédits et les victoires, plus étroits, descendent au haut des carnets,
        plus larges."""
        pg, S, W = self.pg, self.S, self.W
        cx = W // 2
        kept = self.compact_kept

        def sm(src, size, key):
            """src scaled to size, kept as long as src stays the same: most of the top row only changes now and then.
            / src à la taille voulue, gardé tant que src ne change pas : le haut de l'écran change peu."""
            data = pg.image.tobytes(src, "RGB")
            hit = kept.get(key)
            if hit is None or hit[0] != size or hit[1] != data:
                hit = kept[key] = (size, data, pg.transform.smoothscale(src, size))
            return hit[2]

        def lit_rows(surf, key):
            """The first and last rows with something lit, found by a mask (a pixel at a time took 15 ms a picture).
            / La première et la dernière ligne où quelque chose est allumé, par un masque (pixel par pixel : 15 ms)."""
            data, key = pg.image.tobytes(surf, "RGB"), ("lit", key)
            hit = kept.get(key)
            if hit is None or hit[0] != data:
                m = pg.mask.from_threshold(surf, (0, 0, 0, 255), (48, 48, 48, 255))
                m.invert()
                boxes = m.get_bounding_rects()
                hit = kept[key] = (data, (min(b.y for b in boxes), max(b.bottom for b in boxes) - 1) if boxes else None)
            return hit[1]

        def piece(x, y, w, h, k, to_x, to_y, anchor):
            """A part of the picture drawn, scaled by k and put down. / Une partie de l'image, à l'échelle k, posée."""
            src = body.subsurface((x, y, w, h))
            pw, ph = max(1, int(w * k)), max(1, int(h * k))
            px = to_x if anchor == "left" else to_x - pw if anchor == "right" else to_x - pw // 2
            screen.blit(sm(src, (pw, ph), ("piece", x, y)) if k != 1 else src, (int(px), int(to_y)))
            return ph

        side_w = cx - S(160)                                      # the sides, the bars reach this far / les côtés
        # the scores (and PRESS START), smaller, between the top and the bars / les scores, entre le haut et les barres
        logo_w = S(300)
        mark = self.fight_mark
        if not mark:
            piece(cx - logo_w, S(80), 2 * logo_w, S(58), 0.8, cx, S(4), "center")
        # the bars as they are, full width / les barres telles quelles, toute la largeur
        piece(0, S(150), side_w, S(86), 1.0, 0, S(52), "left")
        piece(W - side_w, S(150), side_w, S(86), 1.0, W, S(52), "right")
        for x, anchor, to in ((S(20), "left", S(30)), (cx + logo_w, "right", W - S(30))):
            score = body.subsurface((x, S(76), cx - logo_w - S(20), S(70)))   # each score, between the top and its bar
            ys = lit_rows(score, ("score", x))                                  # / chaque score, entre le haut et sa barre
            if ys:
                score = score.subsurface((0, ys[0], score.get_width(), ys[1] - ys[0] + 1))
                sw, sh = int(score.get_width() * 0.78), int(score.get_height() * 0.78)
                px = to if anchor == "left" else to - sw
                screen.blit(sm(score, (sw, sh), ("score", anchor)), (px, S(78) // 2 - sh // 2))
        # the names and teams, a little smaller, under the bars; the middle (timer, credits) left out
        # les noms et les équipes, un peu plus petits, sous les barres ; le milieu laissé de côté
        names = body.subsurface((0, S(256), W, S(86))).copy()
        pg.draw.rect(names, (0, 0, 0), (cx - S(110), 0, S(220), S(314) - S(256)))
        pg.draw.rect(names, (0, 0, 0), (cx - S(175), S(314) - S(256), S(350), S(86)))
        k = self.COMPACT_NAMES
        lw, nh = int(cx * k), int(names.get_height() * k)
        screen.blit(sm(names.subsurface((0, 0, cx, names.get_height())), (lw, nh), "name1"), (S(6), S(140)))
        screen.blit(sm(names.subsurface((cx, 0, W - cx, names.get_height())), (int((W - cx) * k), nh), "name2"),
                    (W - S(6) - int((W - cx) * k), S(140)))
        # the team beside each name, drawn here at the same size on both sides, as far as the timer
        # / l'équipe à côté de chaque nom, dessinée ici à la même taille des deux côtés, jusqu'au chrono
        ty = S(140) + int((S(318) - S(256)) * k)
        for side, (team, start) in self.compact_teams.items():
            if side == "p1":
                self.draw_team_line(screen, team, S(6) + int(start * k), cx - S(self.COMPACT_TEAM_END), ty, side,
                                    S(self.COMPACT_TEAM))
            else:
                self.draw_team_line(screen, team, W - S(6) - int(start * k), cx + S(self.COMPACT_TEAM_END), ty, side,
                                    S(self.COMPACT_TEAM))
        # the timer and the logo, a little smaller, in the middle / le chrono et le logo, un peu plus petits, au milieu
        if mark:                                                  # trial: no logo, the timer at its full size from the top
            screen.blit(body.subsurface((cx - S(104), S(136), S(208), S(166))), (cx - S(104), S(6)))
            if mark in ("caption", "number"):                     # the game's name small under it / le nom dessous
                name = (self.logo_key[2] if self.logo_key else "").upper()
                words = name.split()
                if mark == "number" and len(words) > 1 and any(c.isdigit() for c in words[-1]):
                    name = " ".join(words[:-1])                   # its number is behind the screen / son numéro est en fond
                size = self.fit_size(name, "black", S(15), S(250), S(9))
                tx = self.text(name, "black", size, (120, 132, 170), glow=0)
                screen.blit(tx["surf"], (cx - tx["w"] // 2 - tx["pad"], S(178) - tx["pad"]))
        else:
            top_mid = body.subsurface((cx - S(160), S(138), S(320), S(176)))
            piece_w = int(S(320) * 0.8)
            screen.blit(sm(top_mid, (piece_w, int(S(176) * 0.8)), "timer"), (cx - piece_w // 2, S(52)))
        # the credits, narrower, their top on the top of the books / plus étroits, leur haut sur celui des carnets
        kk = 0.72

        cred = body.subsurface((cx - S(170), S(314), S(340), S(70)))
        c0, c1 = lit_rows(cred, "credits") or (0, cred.get_height() - 1)
        cred = cred.subsurface((0, c0, cred.get_width(), c1 - c0 + 1))
        pw, ph = int(cred.get_width() * kk), int(cred.get_height() * kk)
        screen.blit(sm(cred, (pw, ph), "credits"), (cx - pw // 2, S(self.COMPACT_FRAME)))
        low = S(self.COMPACT_FRAME) + ph
        if self.compact_wins:                                     # the wins, half way between the credits and the bottom,
            bw, bh = S(350), S(124)                               # drawn whole on their own (their frame lost its top
            if self.wins_buf is None or self.wins_buf.get_size() != (bw, bh):   # line to the credits, 1.41 test 8)
                self.wins_buf = pg.Surface((bw, bh), 0, screen)   # / les victoires, dessinées entières à part
            self.wins_buf.fill((0, 0, 0))
            fw = self.fight
            draw_wins(self, self.wins_buf, fw.moves, fw.wins["p1"], fw.wins["p2"], bw // 2, bh // 2, now, fw.win_pop)
            ww, wh = int(bw * kk), int(bh * kk)
            screen.blit(sm(self.wins_buf, (ww, wh), "wins"), (cx - ww // 2, (low + self.H) // 2 - wh // 2))
        elif len(self.compact_sides) == 1 and not self.compact_both:   # alone: the stick and the buttons / seul : la manette
            s1 = self.compact_sides[0]
            self.plain_jobs.append(lambda scr, s1=s1, y=low: draw_pad(self, scr, self.fight.moves, s1, self.compact_game,
                                                                     self.compact_names.get(s1), cx - S(126), cx + S(126),
                                                                     y + S(8), self.H - S(self.COMPACT_FOOT), now))
        self.inputs_strip = True
        try:
            self._run_jobs(screen)
        finally:
            self.inputs_strip = False
        y = S(140) + nh + S(14)                                   # the buttons pressed, under each player's name
        for side in self.compact_sides:
            sd = self.fight.moves.sides.get(side)
            game = self.compact_game
            names_b = game.get("buttons") if isinstance(game.get("buttons"), dict) else {}
            xa, xb = (S(18), cx - S(140)) if side == "p1" else (cx + S(140), W - S(18))
            clip = screen.get_clip()
            screen.set_clip((xa - S(10), y - S(26), xb - xa + S(20), S(52)))   # the slide stays in its line
            draw_inputs(self, screen, self.fight.moves, sd, names_b, xa, xb, y, now, r=S(16))
            screen.set_clip(clip)
        if mark not in ("", "none", "caption"):
            # the game's name behind everything: laid over the picture where the picture is darker than it, so that
            # nothing drawn loses a pixel to it / le nom du jeu derrière tout : posé là où l'image est plus sombre que lui
            wm = self._fight_mark(mark)
            if wm is not None:
                screen.blit(wm, (0, 0), special_flags=pg.BLEND_RGB_MAX)
        # The effects, the banners and the name of a DM in front of the books, drawn straight onto the picture as on
        # the screen of 1.41: on a layer with a transparency of its own, every veil came out opaque and the bars
        # vanished under ROUND 1 and FIGHT ! (1.41 test 8). They are drawn where 1.41 draws them, the picture laid
        # lower by what the bars moved up (_over).
        # / Les effets, les bandeaux et le nom d'un DM devant les carnets, dessinés droit sur l'image comme dans la
        # 1.41 : sur un calque transparent, chaque voile sortait opaque et les barres disparaissaient sous ROUND 1.
        f = self.fight
        up = S(150) - S(52)                                       # the bars moved up by that / les barres remontées d'autant
        # a big word (ROUND n, FIGHT !): bigger, in the middle of the whole screen, the screen a little darker
        f.slam_veil = (up, self.H, self.COMPACT_VEIL, up + self.H // 2, self.COMPACT_BIG)
        try:
            if any(now < f.dm.end(d) + 0.5 for d in f.dm.on.values()):
                # the name of a DM: in the middle of the whole screen, then on its way to its bar, its top kept in
                # / le nom d'un DM : au milieu de tout l'écran, puis en route vers sa barre, le haut gardé à l'écran
                self._over(screen, up, lambda sheet: f.front(sheet, now, "under"))
                off = int(S(self.COMPACT_DM) * f.dm.lift(now))
                f.dm.bar_dy = off - up
                self._over(screen, off, lambda sheet: f.dm.draw(sheet, now))
                self._over(screen, up, lambda sheet: f.front(sheet, now, "over"))
            else:
                def both(sheet):
                    f.front(sheet, now, "under")
                    f.dm.draw(sheet, now)
                    f.front(sheet, now, "over")
                self._over(screen, up, both)
        finally:
            f.slam_veil, f.dm.bar_dy = None, 0
        f.fx.draw_flash(screen)                                   # the flash over the whole screen / le flash sur tout

    def _over(self, screen, off, draw):
        """draw(sheet) with the picture laid off px lower on a taller sheet, then brought back: what 1.41 draws over the
        fight lands where the tighter screen moved the bars, and what goes over the top of the screen is cut.
        / draw(feuille), l'image posée off px plus bas sur une feuille plus haute, puis ramenée."""
        if off <= 0:
            draw(screen)
            return
        pg, W, H = self.pg, self.W, self.H
        size = (W, H + self.S(160))
        sheet = self.fx_sheet
        if sheet is None or sheet.get_size() != size:
            sheet = self.fx_sheet = pg.Surface(size, 0, screen)
        sheet.fill((0, 0, 0), (0, 0, W, off))
        sheet.blit(screen, (0, off))
        draw(sheet)
        screen.blit(sheet, (0, 0), (0, off, W, H))

    def draw_fight(self, screen, eng, vals, logo, now, part=None):
        """part "body" (_fight_plain, the fights without their stage): the top row small, lower by what the picture is
        then moved up, and the panels of moves handed to plain_jobs. Returns "attract" when nobody plays and "flat"
        when the game has no list of desperation moves, its screen then drawn as it is. / part "body" : sans décor."""
        W, S = self.W, self.S
        p1m, p2m = vals.get("p1_mode"), vals.get("p2_mode")
        known = p1m is not None
        p1_in = p1m in (1, 2) or not known
        p2_in = p2m in (1, 2)
        if self.fight is not None:                            # the coins put in fall onto the credits during a fight
            if self.fight_cbar is None or self.fight_cbar.fx is not self.fight.fx:
                self.fight_cbar = CreditsBar(self, self.fight.fx)
            self.fight_cbar.watch(_num(vals.get("credits")), now, drop=not (known and not p1_in and not p2_in))
        if known and not p1_in and not p2_in:                 # personne ne joue : démo du jeu
            self.draw_logo(screen, logo, W / 2, S(190), S(1000), S(220), now, valign="middle")
            if self.coins_on:                                 # monnayeurs, pièces, crédits, boutons START
                if self.coins is None:
                    self.coins = CoinDoors(self)
                fx = self.fight.fx if self.fight is not None else None
                self.coins.draw(screen, vals, now, fx, (getattr(eng, "cfg", None) or {}).get("coin_symbol", "€"), self.enter,
                                coin_rates(eng))
                return "attract"
            word, col = self._invite(vals, now)
            credits = _num(vals.get("credits"))
            msg = tr(f"CRÉDITS {int(credits):02d}", f"CREDITS {int(credits):02d}") if credits else word
            self.put(screen, self.text(msg, "xbold", S(56), col if not credits else AMBER), W / 2, S(372), "center", "middle")
            return "attract"
        flat = part == "body" and not (self.fight is not None and isinstance(self._game(eng).get("moves"), dict))
        small = part == "body" and not flat                   # without the stage: the top row small / en petit
        up = self.PLAIN_UP if small else 0
        self.ach_top, self.ach_low = True, small              # the life bars hold the middle, or the top once moved up
        # en haut : score de chaque joueur, ou CHALLENGER et BEAT BY en match VS
        b1, b2 = _num(vals.get("beat")), _num(vals.get("beat_p2"))
        vs = p1m == 1 and p2m == 1 and b1 is not None and b2 is not None and (b1 > 0 or b2 > 0)
        for side, x, align in (("p1", S(30), "left"), ("p2", W - S(30), "right")):
            human = p1_in if side == "p1" else p2_in
            if vs:                                             # outlined too, over the stage (1.33) / cernés aussi
                b = b1 if side == "p1" else b2
                txt = f"BEAT BY {int(b):02d}" if b else "CHALLENGER"
                self.put(screen, self.text(txt, "black", S(46 if small else 54), RED if not b else AMBER, glow=0, outline=INK,
                                           stroke=max(2, S(4))), x, S(8 + up if small else 22), align)
            elif human:
                self._score(screen, eng, "score" if side == "p1" else "score_p2", x, S(2 + up if small else 14), align,
                            S(54 if small else 64), side_color(side), INK)
            elif not small:
                word, col = self._invite(vals, now)
                self.put(screen, self.text(word, "xbold", S(40), col, glow=0, outline=INK, stroke=max(2, S(3))), x, S(24), align)
        wide = not self.logo_file                       # titre écrit à la place du logo : plus de place en largeur
        if small:
            self.draw_logo(screen, logo, W / 2, S(2 + up), S(560 if wide else 420), S(54), now)
        else:
            self.draw_logo(screen, logo, W / 2, S(8), S(900 if wide else 640), S(124), now)
        # au milieu : barres de vie et chrono
        h1, h2 = _num(vals.get("health")), _num(vals.get("health_p2"))
        cx = W / 2
        bw = int(cx - S(160) - S(40))
        sel = _num(vals.get("select")) == 1
        if self.fight is not None and self.fight.sel_raw is not None:
            sel = self.fight.sel_on       # once it lasted a moment (1.32) / une fois qu'il a duré un instant
        if h1 is not None and h2 is not None:
            f1, f2 = h1 / 100.0, h2 / 100.0
            if sel:                       # the select screens: both bars empty, not the winner's last level (the photo,
                f1 = f2 = 0.0             # 1.33 test 7) / les écrans de sélection : les deux barres vides, sans traînée
                self.trails.clear()
            dm = getattr(self.fight, "dm", None) if self.fight is not None and not sel else None
            self.draw_bar(screen, S(40), S(176), bw, S(50), f1, self.trail("p1", f1, now), "left", dm.bar("p1", now) if dm else None)
            self.draw_bar(screen, int(cx + S(160)), S(176), bw, S(50), f2, self.trail("p2", f2, now), "right",
                          dm.bar("p2", now) if dm else None)
        screen.blit(self.badge, (int(cx - self.badge.get_width() / 2), S(140)))
        if h1 is not None and h2 is not None:
            self.draw_rounds(screen, vals, S(40) + bw, int(cx + S(160)), now, eng)
        ko = h1 is not None and h2 is not None and (h1 <= 0 or h2 <= 0)
        if ko and self.fight is not None:   # (a bar read empty is not always a fighter down, The King of Fighters 2003)
            ko = self.fight.down("p1", h1) or self.fight.down("p2", h2)
        t = _num(vals.get("time"))
        if h1 is not None and h2 is not None and h1 <= 0 and h2 <= 0 and not (self.fight is not None and now - self.fight.ko_t < 3.0):
            ko = False                    # both bars empty without a K.O.: the select screen / l'écran de sélection
            t = None                      # VS, not the timer of the last fight / VS, pas le chrono du combat d'avant
        if ko and self.fight is not None and self.fight.side_ko(now):
            ko = False                    # K.O. shows on the loser's side, the timer stopped here / K.O. du côté du perdant
        if t is not None and self.fight is not None and not self.fight.time_live(now):
            t = None                      # frozen, the last fight's (select screen): VS / figé, celui du combat d'avant
        if sel:                            # a select screen the game says (1.31.1): VS / un écran de sélection que dit le jeu
            t, ko = None, False
        if ko:
            ks = self.fight.ko_scale(now) if self.fight is not None else 1.0
            self.put(screen, self.text("KO", "black", S(120), (255, 48, 32)), cx, S(220), "center", "middle", scale=ks)
        elif t is not None and h1 is not None:
            low = t <= 10 and self.fight is not None                 # chrono sous 10 : rouge qui bat
            pulse = 0.5 + 0.5 * math.sin(now * 9) if low else 0.0
            self.put(screen, self.text(str(int(t)), "black", S(130), RED if low else AMBER), cx, S(220), "center", "middle",
                     scale=1 + 0.1 * pulse)
        else:
            self.put(screen, self.text("VS", "black", S(110), AMBER), cx, S(220), "center", "middle")
        # en bas : qui joue, le combattant en cours, les équipes des King of Fighters
        room = cx - S(120) - S(40)
        game = self._game(eng)
        moves = self.fight.moves if self.fight is not None and isinstance(game.get("moves"), dict) else None
        who = {}
        for side in ("p1", "p2"):                 # who is on each side, before anything is drawn / qui est de chaque côté
            human = p1_in if side == "p1" else p2_in
            name = vals.get(side + "_char")
            held = self.fight.held(side) if self.fight is not None else None
            if held is not None:                  # its next fighter waits for this one's K.O. / le suivant attend son K.O.
                name = held[0]
            team = self.team(eng, side)
            if self.fight is not None and self.fight.select and self.fight.sel_phase:
                name, team = self.select_pick(eng, side)   # the select screen: the picks made so far (1.33)
            if not self.real_team(eng, side):              # slots the game has not filled yet: nobody is known, no
                name, team = None, None                    # name and no team (1.40.2) / cases pas encore remplies
            # 1.32: under a human's name, the panel of the desperation moves, the team moved up beside the name, small
            # sous le nom d'un humain, le panneau des coups désespérés, l'équipe montée à côté du nom, en petit
            panel = moves is not None and human and self.fight.panel_on(side)
            # 1.38: the other fighting games, their special moves and supers ("specials") / les autres jeux de combat
            spec = (not panel and human and self.fight is not None and self.fight.panel_on(side) and isinstance(name, str)
                    and (any(fighter_rows(game, name)) or bool(hyper_rows(game, name, None))))
            # 1.41: without the stage, the book of the fighter's moves in place of that panel / le carnet de ses coups
            book = bool(small and self.fight_book and panel and moves.rows(game, name))
            who[side] = (human, name, team, panel, spec, book)
        self.compact_sides = [s for s in ("p1", "p2") if who[s][5]] if small else []
        # the top row tight from the select screen on, so that it does not change size when the books come (1.41 test 7)
        # / le haut serré dès l'écran de sélection, pour qu'il ne change pas de taille à l'arrivée des carnets
        self.compact_on = bool(small and self.fight_book)
        self.compact_game = game
        self.compact_names = {s: who[s][1] for s in ("p1", "p2")}
        self.compact_wins, self.compact_both = False, bool(p1_in and p2_in)
        self.compact_teams = {}
        if small and self.fight_pad and moves is not None:   # trial: the players' panels in the middle / au milieu
            players = [s for s in ("p1", "p2") if who[s][0] and who[s][3]]
            players = players if len(players) == 1 else []       # with two players the wins take the middle
            y0, y1 = S(304), self.H - S(6)
            for i, s in enumerate(players):
                xa = cx - S(172) + (S(172) * i if len(players) == 2 else 0)
                xb = xa + (S(172) if len(players) == 2 else S(344))
                job = (lambda scr, s=s, a=xa, b=xb, n=who[s][1], two=len(players) == 2:
                       draw_pad(self, scr, moves, s, game, n, a, b, y0, y1, now, small=two))
                self.plain_jobs.append(job)
        for side in ("p1", "p2"):
            human, name, team, panel, spec, book = who[side]
            other = who["p2" if side == "p1" else "p1"]
            beside = not human and other[5]       # the other player's desperation moves take this side / prennent ce côté
            tag = ("P1" if side == "p1" else "P2") if human else "CPU"
            panel = panel or spec
            tsize = S(76)
            tw = self.tag_text(tag, tsize)["w"]
            space = room - tw - S(40)
            tight = bool(self.fight_compact and self.compact_on)
            if (panel or beside) and team and tight:
                # the tighter screen draws the team itself, the same size on both sides (the CPU's came out smaller
                # than the player's, 1.41 test 9): the name leaves it that room, counted as in this picture
                # / l'écran serré dessine l'équipe lui-même, à la même taille des deux côtés : le nom lui laisse sa place
                k = self.COMPACT_NAMES
                reach = (cx - S(self.COMPACT_TEAM_END) - S(6)) / k
                space = min(space, int(reach - S(40) - tw - S(40) - S(30) - self._team_w(team, S(self.COMPACT_TEAM)) / k),
                            int(cx - S(186)) - S(40) - tw - S(40))   # and stays clear of the middle / et reste hors du milieu
            elif (panel or beside) and team:      # the name leaves the team its smallest size / le nom laisse la place
                space = min(space, int(cx - S(176)) - S(40) - tw - S(40) - S(30) - self._team_w(team, S(16)))
            nsize = self.fit_size(str(name), "black", S(76), space, S(30)) if name else tsize
            if side == "p1":
                self.put(screen, self.tag_text(tag, tsize), S(40), S(268))
                if name:
                    self.put(screen, self.name_text(str(name), nsize, side), S(40) + tw + S(40), S(268 + (76 - nsize / self.s) * 0.8))
            else:
                self.put(screen, self.tag_text(tag, tsize), W - S(40), S(268), "right")
                if name:
                    self.put(screen, self.name_text(str(name), nsize, side), W - S(40) - tw - S(40),
                             S(268 + (76 - nsize / self.s) * 0.8), "right")
            if panel:
                nw = self.name_text(str(name), nsize, side)["w"] if name else 0
                if team and tight:
                    self.compact_teams[side] = (team, S(40) + tw + S(40) + nw + S(30))
                elif team:
                    if side == "p1":
                        self.draw_team_line(screen, team, S(40) + tw + S(40) + nw + S(30), int(cx - S(176)), S(318), side)
                    else:
                        self.draw_team_line(screen, team, W - S(40) - tw - S(40) - nw - S(30), int(cx + S(176)), S(318), side)
                gap = S(self.COMPACT_GAP if self.fight_compact and book else 176)   # trial: the books wider
                edge = S(self.COMPACT_EDGE if self.fight_compact and book else 36)
                x0, x1 = (edge, int(cx - gap)) if side == "p1" else (int(cx + gap), W - edge)
                lost = sum(1 for _, st in team if st == "done") if team else _num(vals.get(f"_{side}_lost"))
                health = _num(vals.get("health" if side == "p1" else "health_p2"))
                if book:                          # every move of the fighter, the desperation moves on the side nobody plays
                    fx = (int(cx + gap), W - edge) if side == "p1" else (edge, int(cx - gap))
                    foot = self.H - S(self.COMPACT_FOOT if self.fight_compact else 5)
                    top = S(self.COMPACT_FRAME if self.fight_compact else 352 - self.PLAIN_UP)
                    free = (fx[0], fx[1], S(self.COMPACT_FRAME if self.fight_compact else 296), foot) if not other[0] else None
                    args = (moves, side, dict(vals), game, name, x0, x1, top, foot, now, lost, health)
                    head = ZoomedHD(self, 1.0, tall=True)
                    self.plain_jobs.append(lambda scr, a=args, b=head, f=free, c=side_color(side): draw_book(self, b, scr, *a, free=f, color=c))
                elif small and not spec:          # without the stage: drawn after, bigger, in the room gained
                    args = (moves, side, dict(vals), game, name, x0, x1, S(352 - self.PLAIN_UP), now, lost, health)
                    big = ZoomedHD(self, self.PLAIN_ZOOM, tall=True)
                    self.plain_jobs.append(lambda scr, a=args, b=big: draw_panel(b, scr, *a))
                elif spec:
                    draw_specials(self, screen, self.fight.moves, self.fight.specials, side, vals, game, name, x0, x1, S(352), now,
                                  self._level_top(eng, side), self.fight.stick if self.fight.stick.wanted(game) else None)
                else:
                    draw_panel(self, screen, moves, side, vals, game, name, x0, x1, S(352), now, lost, health)
            elif beside and team and tight:
                nw = self.name_text(str(name), nsize, side)["w"] if name else 0
                self.compact_teams[side] = (team, S(40) + tw + S(40) + nw + S(30))
            elif beside and team:                 # its team small beside its name, as a player's / comme celle d'un joueur
                nw = self.name_text(str(name), nsize, side)["w"] if name else 0
                if side == "p1":
                    self.draw_team_line(screen, team, S(40) + tw + S(40) + nw + S(30), int(cx - S(176)), S(318), side)
                else:
                    self.draw_team_line(screen, team, W - S(40) - tw - S(40) - nw - S(30), int(cx + S(176)), S(318), side)
            elif team:
                self.draw_team(screen, team, S(44) if side == "p1" else W - S(44), S(372), side, room)
            if small and not human:               # the side nobody plays calls for its player / appelle son joueur
                word, col = self._invite(vals, now)
                if beside:                        # small in the top row, the desperation moves are below / en petit, en haut
                    self.put(screen, self.text(word, "xbold", S(40), col, glow=0, outline=INK, stroke=max(2, S(3))),
                             S(30) if side == "p1" else W - S(30), S(8 + up), "left" if side == "p1" else "right")
                else:                             # big, under the other team / en grand, sous l'équipe adverse
                    xc = (S(36) + cx - S(176)) / 2 if side == "p1" else (cx + S(176) + W - S(36)) / 2
                    t = self.text(word, "xbold", S(92), col, glow=0.35)
                    self.plain_jobs.append(lambda scr, t=t, xc=xc: self.put(scr, t, xc, S(396), "center", "middle"))
            elif not panel and not team:          # the super gauge, where no panel and no team take its place
                self.draw_super(screen, vals, side, now, room, self._level_top(eng, side), game, name if human else None)
        credits = _num(vals.get("credits"))
        if credits is not None and self.fight_cbar is not None:  # as in Metal Slug: the coin (€), CRÉDITS 07 / comme Metal Slug
            self.fight_cbar.set_symbol((getattr(eng, "cfg", None) or {}).get("coin_symbol", "€"))
            if small:                                         # bigger, under the timer / plus gros, sous le chrono
                self.fight_cbar.draw(screen, credits, cx, S(350), now, 1.0)
            else:
                self.fight_cbar.draw(screen, credits, cx, S(338), now, 0.85)
        elif credits is not None:                             # big enough to read, on a dark pill / lisibles, sur une pastille
            t = self.text(tr(f"CRÉDITS {int(credits):02d}", f"CREDITS {int(credits):02d}"), "xbold", S(44), AMBER, 0.3)
            w, h = t["w"] + S(56), S(64)
            pill = self.credit_pills.get((w, h))
            if pill is None:
                pill = self.credit_pills[(w, h)] = self.pg.Surface((w, h), self.pg.SRCALPHA)
                self.pg.draw.rect(pill, (6, 8, 18, 225), pill.get_rect(), border_radius=h // 2)
                self.pg.draw.rect(pill, (120, 90, 40, 255), pill.get_rect(), max(1, S(3)), border_radius=h // 2)
            screen.blit(pill, (int(cx - w / 2), S(338) - h // 2))
            self.put(screen, t, cx, S(338), "center", "middle")
        f = self.fight
        if f is not None and f.vs_on() and _num(vals.get("_p1_lost")) is not None:
            # two humans in a game of teams: the matches each one won, under the credits (1.32, as in Puzzle Bobble)
            # deux humains dans un jeu d'équipes : les matchs gagnés par chacun, sous les crédits
            if self.fight_compact and self.compact_on:        # the tighter screen draws them itself, apart from the
                self.compact_wins = True                      # credits: the two frames share their edge here
            else:                                             # / l'écran serré les dessine lui-même, à part des crédits
                draw_wins(self, screen, f.moves, f.wins["p1"], f.wins["p2"], cx, S(424 if small else 414), now, f.win_pop)
        return "flat" if flat else None

    def name_text(self, name, size, side="p1"):
        """A fighter's name: player 1's in blue, player 2's in red as in the game, outlined in black (1.33). / Le nom
        d'un combattant : bleu pour le joueur 1, rouge pour le joueur 2 comme dans le jeu, contour noir."""
        return self.text(name, "black", size, side_color(side), glow=0, outline=INK, stroke=max(2, self.S(5)))

    def tag_text(self, tag, size):
        """P1, P2 or CPU beside the name: amber, outlined. / P1, P2 ou CPU à côté du nom : ambre, contour noir."""
        return self.text(tag, "black", size, AMBER, glow=0, outline=INK, stroke=max(2, self.S(5)))

    def team_text(self, name, size, state):
        """A team member: the one fighting in amber, the others light grey, the beaten ones duller, all outlined.
        / Un équipier : celui qui se bat en ambre, les autres gris clair, les battus plus ternes, tous à contour."""
        col = AMBER if state == "now" else (TEAM_DONE if state == "done" else TEAM_GREY)
        return self.text(name, "bold", size, col, glow=0, outline=INK, stroke=max(1, self.S(2)))

    def draw_rounds(self, screen, vals, x1, x2, now, eng=None):
        """The rounds won, gold stars under the inner end of each health bar (Street Fighter II, Alpha), the last one
        won glowing a moment. / Les rounds gagnés, étoiles dorées sous le bout intérieur de chaque barre."""
        S, pg = self.S, self.pg
        r, gap, y = S(15), S(10), S(250)
        f = self.fight
        game = self._game(eng) if eng is not None else {}
        hdo = game.get("hd") if isinstance(game.get("hd"), dict) else {}
        # a game of teams (King of Fighters) or of two fighters each (Marvel vs. Capcom) counts no round this way
        # un jeu d'équipes ou de deux combattants chacun ne compte pas de rounds ainsi
        team = (any(_num(vals.get(k)) is not None for k in ("_p1_lost", "_p2_lost")) or "_p1_chr2" in vals
                or hdo.get("stars") is False)
        for side, x0, d in (("p1", x1, -1), ("p2", x2, 1)):
            n = _num(vals.get("rounds" if side == "p1" else "rounds_p2"))
            if n is None and f is not None and not team and not f.rounds_game:
                n = f.stars.get(side, 0)          # a game that counts no round: the ones counted here (1.38) / comptés ici
            if n is None:
                continue
            n = max(0, int(n))
            k = self.fight.round_glow(side, now) if self.fight is not None else 0.0
            for i in range(max(2, min(n, 5))):
                cx = x0 + d * (r + i * (2 * r + gap))
                pts = [(cx + (r if j % 2 == 0 else r * 0.45) * math.sin(j * math.pi / 5),
                        y - (r if j % 2 == 0 else r * 0.45) * math.cos(j * math.pi / 5)) for j in range(10)]
                if i < n:
                    glow = k if i == n - 1 else 0.0
                    col = (255, int(208 + 47 * glow), int(64 + 150 * glow))
                    pg.draw.polygon(screen, col, pts)
                    pg.draw.polygon(screen, (120, 70, 10), pts, max(1, S(2)))
                else:
                    pg.draw.polygon(screen, (40, 32, 20), pts)
                    pg.draw.polygon(screen, (110, 90, 50), pts, max(1, S(2)))

    @staticmethod
    def _level_top(eng, side):
        """The top level of the super gauge in the game file ("max" of power_level), or None. / Le niveau le plus haut."""
        lib = getattr(eng, "library", None)
        g = lib.get((eng.state.meta or {}).get("game") or "") if lib is not None else None
        spec = (((g or {}).get("memory") or {}).get("values") or {}).get("power_level" if side == "p1" else "power_level_p2")
        return _num(spec.get("max")) if isinstance(spec, dict) else None

    def draw_super(self, screen, vals, side, now, room, top=None, game=None, name=None):
        """Super gauge of the Capcom fighting games (Alpha, Marvel, Street Fighter III...) under the fighter: it fills up,
        turns gold and says MAX when full. With a level (the Marvel games, X-Men), the bar of the current level and the
        level beside it (POWER 1, POWER 2), full with POWER MAX at the top level (top).
        / Jauge de super sous le combattant : elle se remplit, dorée et MAX quand pleine. Avec un niveau (les Marvel,
        X-Men), la barre du niveau en cours et le niveau à côté, comme le jeu, pleine au niveau le plus haut."""
        p = _num(vals.get("power" if side == "p1" else "power_p2"))
        if p is None:
            return
        S, pg, W = self.S, self.pg, self.W
        f = max(0.0, min(1.0, p / 100.0))
        lv = _num(vals.get("power_level" if side == "p1" else "power_level_p2"))
        if lv is not None and top and lv >= top:
            f = 1.0                                       # top level: the game keeps the bar full / niveau le plus haut
        timed = False
        if timer_name(game) and self.fight is not None:   # MAX: its timer in the bar (Samurai Shodown's POW, 1.38)
            gf, ready, _ = self.fight.specials.gauge(vals, side, game, top)
            if ready and gf is not None:                  # le MAX : son chrono dans la barre
                f, timed = gf, True
        word = power_label(game) if lv is None else ("POWER MAX" if top and lv >= top else f"POWER {int(lv)}")
        lab = self.text(word, "black", S(30), (120, 190, 255), glow=0)
        w, h = int(min(room - lab["w"] - S(60), S(520))), S(24)
        y = S(380)
        if side == "p1":
            lx, x = S(44), S(44) + lab["w"] + S(16)
        else:
            lx, x = W - S(44), W - S(44) - lab["w"] - S(16) - w
        self.put(screen, lab, lx, y + h / 2, "left" if side == "p1" else "right", "middle")
        pg.draw.rect(screen, (24, 28, 44), (x, y, w, h), border_radius=h // 2)
        full = f >= 0.999 or timed
        if f > 0:
            fw = max(h, int(w * f))
            fx = x if side == "p1" else x + w - fw
            if full:
                k = 0.5 + 0.5 * math.sin(now * 8)
                col = (255, int(190 + 50 * k), int(40 + 80 * k))
            else:
                col = (60, 150, 255)
            pg.draw.rect(screen, col, (fx, y, fw, h), border_radius=h // 2)
            pg.draw.rect(screen, (200, 230, 255) if not full else (255, 250, 220), (fx + h // 3, y + S(4), max(1, fw - 2 * (h // 3)), S(4)),
                         border_radius=S(2))
        pg.draw.rect(screen, (150, 170, 210), (x, y, w, h), max(1, S(2)), border_radius=h // 2)
        if full:
            self.put(screen, self.text("MAX", "black", S(26), MAX_INK, glow=0), x + w / 2, y + h / 2, "center", "middle")
        hyper = (game or {}).get("hyper") if isinstance(game, dict) else None
        frm = _num(hyper.get("from")) if isinstance(hyper, dict) else None
        if frm is not None and lv is not None:                    # a game whose supers take one level (Marvel vs. Capcom,
            if lv >= frm:                                         # 1.36): from that level on / dès ce niveau
                self.draw_hyper(screen, side, game, name, now, y + h + S(26), lv)
        elif full and (lv is None or not top or lv >= top):       # its super at the top level only / au niveau le plus haut
            self.draw_hyper(screen, side, game, name, now, y + h + S(26), lv)

    HYPER_TURN = 2.6                                              # each super shown this long in turn / chacun à son tour

    def draw_hyper(self, screen, side, game, name, now, y, level=None):
        """How to do the supers of the fighter under the gauge, as the desperation moves of The King of Fighters '98
        ("hyper" in the game file, 1.36): the name, the arrows and the buttons, one super after another when it has several,
        only those its level allows ("lv", 1 by default). / Comment faire les supers du combattant sous la jauge, l'un après
        l'autre, seulement ceux que son niveau permet."""
        hyper = (game or {}).get("hyper") if isinstance(game, dict) else None
        moves = hyper.get("moves") if isinstance(hyper, dict) else None
        if not isinstance(moves, dict) or not isinstance(name, str):
            return
        rows = [m for m in moves.get(name.upper()) or [] if isinstance(m, dict) and m.get("cmd")
                and (level is None or (_num(m.get("lv")) or 1) <= level)]
        if not rows:
            return
        from .hd_moves import MIRROR, arrow, parse_cmd
        S, W = self.S, self.W
        n = len(rows)
        i, ph = int(now // self.HYPER_TURN) % n, now % self.HYPER_TURN
        a = 1.0 if n == 1 else max(0.0, min(1.0, ph / 0.3, (self.HYPER_TURN - ph) / 0.3))
        m = rows[i]
        k = 0.5 + 0.5 * math.sin(now * 6)
        fm = self.fight.moves if self.fight is not None else None
        r = S(15)
        steps = parse_cmd(m["cmd"])
        if side == "p2":                                          # P2 on the right faces left / P2 regarde à gauche
            steps = [MIRROR[c] for c in steps]
        mv = self.text(str(m.get("name", "")), "stencil", S(26), (255, int(214 + 30 * k), 120), glow=0.4)
        btn = self.text(str(tr(*m["btn"]) if isinstance(m.get("btn"), list) else m.get("btn", "")), "xbold", S(22), CREAM, glow=0)
        wa = len(steps) * (2 * r + S(6))
        pr, pw = S(4), (n * S(14) + S(8) if n > 1 else 0)           # a dot per super, the one shown lit / un point par super
        total = mv["w"] + S(18) + wa + S(10) + btn["w"] + pw
        x = S(44) if side == "p1" else W - S(44) - total
        dy = (1 - a) * S(6)                                       # it rises a little as it comes / il monte en arrivant
        self.put(screen, mv, x, y + dy, "left", "middle", alpha=a)
        x += mv["w"] + S(18) + r
        for d in steps:
            arrow(self, screen, x, y + dy, r, d, (255, 214, 120), alpha=int(255 * a), moves=fm)
            x += 2 * r + S(6)
        x += self.put(screen, btn, x - r + S(4), y + dy, "left", "middle", alpha=a) - r + S(4)
        for j in range(n if n > 1 else 0):
            self.pg.draw.circle(screen, (255, 214, 120) if j == i else (90, 96, 120), (int(x + S(16) + j * S(14)), int(y)), pr)

    @staticmethod
    def _game(eng):
        """The game file of the game played, or {}. / Le fichier du jeu joué."""
        lib = getattr(eng, "library", None)
        g = lib.get((eng.state.meta or {}).get("game") or "") if lib is not None else None
        return g if isinstance(g, dict) else {}

    def _team_w(self, team, size):
        return sum(self.team_text(n, size, st)["w"] for n, st in team) + self.S(16) * (len(team) - 1)

    def draw_team_line(self, screen, team, start, end, y, side, size=None):
        """The team on the name's line, small (1.32): the one fighting in amber, the beaten ones struck. start is beside
        the name, end how far it may go, size the biggest it is drawn (24). / L'équipe sur la ligne du nom, en petit :
        celui qui se bat en ambre, les battus barrés."""
        S = self.S
        room = abs(end - start)
        size = size or S(24)
        while size > S(16) and self._team_w(team, size) > room:
            size -= 1
        self.team_size[side] = size                                 # for the checks / pour les contrôles
        items = team if side == "p1" else list(reversed(team))
        x = start
        for n, state in items:
            t = self.team_text(n, size, state)
            if side == "p1":
                self.put(screen, t, x, y, "left", "middle")
                x0, x1 = x, x + t["w"]
                x += t["w"] + S(16)
            else:
                self.put(screen, t, x, y, "right", "middle")
                x0, x1 = x - t["w"], x
                x -= t["w"] + S(16)
            if state == "done":                                     # beaten: struck / battu : barré
                self.pg.draw.line(screen, (220, 60, 40), (x0, y), (x1, y), max(2, S(3)))

    def real_team(self, eng, side):
        """False while the team slots of a side hold the same fighter twice ("distinct" in the game's file, 1.40.2): the
        game has not filled them yet, between START and its select screen. / Faux tant que les cases de l'équipe
        tiennent deux fois le même combattant : le jeu ne les a pas encore remplies."""
        spec = (eng.derived or {}).get(side + "_char")
        names = spec.get("names") if isinstance(spec, dict) else None
        if isinstance(names, dict) and names and set(names) <= {"en", "fr"}:
            names = names.get("en") or names.get("fr")
        return distinct(spec, names, eng.state.values)

    def select_pick(self, eng, side):
        """On the select screens, the fighters picked so far, read as the game writes them (the captures, 1.33 test
        6, FightFX._select_phase): the slots fill pick by pick, the last pick named; the three in, the team as picked;
        then the orders come one by one, "_lost" counting them, _ord0 first, the orders left being the last match's
        until then, the first to fight named. The CPU gets its team, then its order, at once. / Aux écrans de
        sélection, les combattants choisis jusque-là, lus comme le jeu les écrit. Returns (name, team), team as
        [(name, "now" | "next")]."""
        vals = eng.state.values
        names = ((eng.derived or {}).get(side + "_char") or {}).get("names")
        ph = (self.fight.sel_phase or {}).get(side)
        if not isinstance(names, dict) or ph is None or not self.real_team(eng, side):
            return None, None
        chars = [vals.get(f"_{side}_ch{i}") for i in range(3)]
        known = [c for c in chars if c is not None and names.get(str(c)) is not None]
        if ph == "chars" or len(known) < 3:                           # the picks so far / les choix jusque-là
            if not known:
                return None, None
            return names[str(known[-1])], [(names[str(c)], "now" if k == len(known) - 1 else "next") for k, c in enumerate(known)]
        chosen = []
        if ph in ("order", "done"):
            n = _num(vals.get(f"_{side}_lost")) if ph == "order" else 3
            for i in range(max(0, min(3, int(n))) if n is not None else 0):
                o = _num(vals.get(f"_{side}_ord{i}"))
                if o is None or not 0 <= int(o) < 3 or chars[int(o)] in chosen:
                    break
                chosen.append(chars[int(o)])
        if not chosen:                                                # the team as picked, the last one named
            return names[str(chars[-1])], [(names[str(c)], "now" if k == 2 else "next") for k, c in enumerate(chars)]
        rest = [c for c in chars if c not in chosen]
        return names[str(chosen[0])], ([(names[str(c)], "now" if k == 0 else "next") for k, c in enumerate(chosen)]
                                       + [(names[str(c)], "next") for c in rest])

    def team(self, eng, side):
        """Équipe King of Fighters dans l'ordre de passage : [(nom, état)], état « done », « now » ou « next »."""
        vals = eng.state.values
        names = ((eng.derived or {}).get(side + "_char") or {}).get("names")
        if not isinstance(names, dict) or not self.real_team(eng, side):
            return None
        hdd = self._game(eng).get("hd")
        if isinstance(hdd, dict) and hdd.get("tag_team") is True:
            # a match fought in one go (The King of Fighters 2003): the three as the game lists them, each one beaten or
            # not on its own ("_out"), the one in the ring ("_ring") changing at will / un match joué d'une traite : les
            # trois comme le jeu les liste, chacun battu ou non, celui qui est dans le ring changeant à volonté
            ring = _num(vals.get(f"_{side}_ring"))
            out = []
            for k in range(3):
                c = vals.get(f"_{side}_ch{k}")
                n = names.get(str(c)) if c is not None else None
                if n is None or ring is None:
                    return None
                out.append((n, "done" if _num(vals.get(f"_{side}_out{k}")) == 1 else ("now" if k == int(ring) else "next")))
            return out
        chars = [vals.get(f"_{side}_ch{i}") for i in range(4)]
        orders = [vals.get(f"_{side}_ord{i}") for i in range(3)]
        lost = _num(vals.get(f"_{side}_lost"))
        held = self.fight.held(side) if self.fight is not None else None
        if held is not None and held[1] is not None:  # the one beaten falls first / celui qui est battu tombe d'abord
            lost = held[1]
        if lost is None:
            return None
        if any(o is None for o in orders):
            # KOF 2002 writes the fighters themselves in fighting order ("_seq", 1.33 test 50) / KOF 2002 écrit les
            # combattants eux-mêmes dans l'ordre des combats
            seq = [vals.get(f"_{side}_seq{i}") for i in range(3)]
            if any(c is None for c in seq):
                return None
            # The King of Fighters 2001 lists up to four, a team fielding one to four fighters and the others as
            # strikers, their places at 0xFF / 2001 en liste jusqu'à quatre : un à quatre combattants, les autres strikers
            if f"_{side}_seq3" in vals:
                seq = [c for c in seq + [vals.get(f"_{side}_seq3")] if c is not None and c != 0xFF]
                if len(seq) < 2:
                    return None
            # the fighter on screen, read apart, must be one of them: The King of Fighters '94 writes 0 to 2 there while
            # the order is chosen, which would name three fighters of another team for a moment (1.41 test 11) / le
            # combattant à l'écran, lu à part, doit en être : '94 y écrit 0 à 2 pendant le choix de l'ordre
            spec = (eng.derived or {}).get(side + "_char")
            cur = vals.get(spec["value"]) if isinstance(spec, dict) and isinstance(spec.get("value"), str) else None
            if cur is not None and cur not in seq:
                return None
            chars, orders = seq, list(range(len(seq)))
        out = []
        for k, o in enumerate(orders):
            c = chars[int(o)] if 0 <= int(o) < len(chars) else None
            n = names.get(str(c)) if c is not None else None
            if n is None:
                return None
            out.append((n, "done" if k < lost else ("now" if k == lost else "next")))
        return out

    def draw_team(self, screen, team, x, y, side, room):
        size = self.S(30)
        gap = self.S(30)
        while size > self.S(16):
            total = sum(self.team_text(n, size, st)["w"] for n, st in team) + gap * (len(team) - 1)
            if total <= room:
                break
            size = int(size * 0.9)
        items = team if side == "p1" else list(reversed(team))
        cx = x
        for n, state in items:
            t = self.team_text(n, size, state)
            if side == "p1":
                self.put(screen, t, cx, y)
                left = cx
                cx += t["w"] + gap
            else:
                self.put(screen, t, cx, y, "right")
                left = cx - t["w"]
                cx -= t["w"] + gap
            if state == "done":
                ly = y + t["h"] // 2
                self.pg.draw.line(screen, (200, 60, 50), (left - 4, ly), (left + t["w"] + 4, ly), max(2, self.S(4)))

    # ------------------------------------------------------------ autres jeux
    def draw_generic(self, screen, eng, vals, logo, now, key):
        W, S = self.W, self.S
        self.draw_logo(screen, logo, W / 2, S(10), S(760), S(150), now)
        p2m = vals.get("p2_mode")
        p2_in = p2m in (1, 2) or (p2m is None and vals.get("score_p2") not in (None, 0))
        if vals.get("score") is not None:
            w = self.put(screen, self.text("P1", "black", S(64), RED), S(40), S(196))
            self._score(screen, eng, "score", S(40) + w + S(30), S(186), "left", S(96))
        if p2_in and vals.get("score_p2") is not None:
            w = self.put(screen, self.text("P2", "black", S(64), RED), W - S(40), S(196), "right")
            self._score(screen, eng, "score_p2", W - S(40) - w - S(30), S(186), "right", S(96))
        elif p2m is not None:
            word, col = self._invite(vals, now)
            self.put(screen, self.text(word, "xbold", S(44), col), W - S(40), S(210), "right")
        chips = []
        if key.startswith("mslug"):
            for wk, ak, label in (("weapon", "ammo", ("ARME", "WEAPON")), ("weapon_p2", "ammo_p2", ("ARME J2", "WEAPON P2"))):
                wv = vals.get(wk)
                if wv is None or (wk.endswith("_p2") and not p2_in):
                    continue
                name = tr(*MSLUG_WEAPONS.get(wv, ("ARME", "WEAPON")))
                ammo = vals.get(ak)
                chips.append((tr(*label), name + (f" {ammo}" if ammo and wv != 0 else "")))
        for k, label in CHIPS:
            v = vals.get(k)
            if v is None or (k.endswith("_p2") and not p2_in):       # rien du joueur 2 s'il ne joue pas
                continue
            chips.append((tr(*label), str(v)))
        chips = chips[:6]
        if not chips:
            return
        size = S(40)
        gap = S(60)

        def width(sz):
            return sum(self.text(lab, "bold", sz, CREAM, glow=0)["w"] + S(16) + self.text(val, "black", sz, AMBER)["w"]
                       for lab, val in chips) + gap * (len(chips) - 1)

        while size > S(20) and width(size) > W - S(80):
            size = int(size * 0.9)
        x = (W - width(size)) / 2
        y = S(348)
        for lab, val in chips:
            x += self.put(screen, self.text(lab, "bold", size, CREAM, glow=0), x, y, valign="middle") + S(16)
            x += self.put(screen, self.text(val, "black", size, AMBER), x, y, valign="middle") + gap
