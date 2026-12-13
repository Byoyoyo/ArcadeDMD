"""Pictures of the wiki and of the README (wiki/images), made with the real code of ArcadeDMD.

Two kinds. The films are stretches of games recorded on a cabinet (tests/captures), played again on the HD marquee and
saved as GIFs of 960 x 230, with the coin screen of a fighting game beside them. The pictures of the games
(wiki/images/games) show the demo of each game on the HD marquee and, under it, on the 128 x 32 LED panel. In English,
like the other pictures, from the tracked files of the repository only, so that nobody's own sprites get into a
published picture.

Images du wiki et du README faites avec le vrai code d'ArcadeDMD. Deux sortes. Les films sont des passages de parties
enregistrées sur une borne (tests/captures), rejoués sur le marquee HD et gardés en GIF de 960 x 230, avec l'écran des
pièces d'un jeu de combat. Les images des jeux (wiki/images/games) montrent la démo de chaque jeu sur le marquee HD
et, dessous, sur la dalle LED 128 x 32. En anglais, comme les autres images, à partir des seuls fichiers suivis du
dépôt, pour que les sprites personnels de quelqu'un n'arrivent pas dans une image publiée.

usage: python tools/wiki_images.py [--out folder] [name ...]      (the films and the coin screen by default; a game's
       key for its picture, key@seconds for another moment of its demo; "fights" for the pictures of every fighting
       game, "games" for every picture; wiki/images unless --out says otherwise; needs pygame and Pillow, and ffmpeg
       for the films)
"""
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["ARCADEDMD_LANG"] = "en"
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
for name in ("ARCADEDMD_FIGHT_BOOK", "ARCADEDMD_FIGHT_STAGE", "ARCADEDMD_FIGHT_COMPACT", "ARCADEDMD_FIGHT_LEADER",
             "ARCADEDMD_FIGHT_BIGDM", "ARCADEDMD_FIGHT_PAD"):         # the settings as a new install has them
    os.environ.pop(name, None)
TMP = tempfile.mkdtemp(prefix="arcadedmd_wiki_")
KIT = os.path.join(TMP, "kit")
tracked = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True)
if tracked.returncode == 0 and tracked.stdout:
    for rel in tracked.stdout.decode("utf-8").split("\0"):
        if rel and not rel.startswith(("wiki/", "docs/", "tests/")) and os.path.isfile(os.path.join(ROOT, rel)):
            os.makedirs(os.path.dirname(os.path.join(KIT, rel)), exist_ok=True)
            shutil.copy2(os.path.join(ROOT, rel), os.path.join(KIT, rel))
else:                                                 # not a clone: the folder as it is / pas un clone : le dossier tel quel
    shutil.copytree(ROOT, KIT, ignore=shutil.ignore_patterns(".git", "runtime", "__pycache__", "learned", "obs", "dist", "artwork",
                                                             "appris", "wiki", "docs", "tests"))
_Random, _seeds = random.Random, [0]


class Seeded(_Random):
    """The same picture at every run: the random draws of the scenes always start the same.
    / La même image à chaque lancement : les tirages au hasard des scènes partent toujours pareil."""

    def __init__(self, x=None):
        if x is None:
            _seeds[0] += 1
            x = 1000 + _seeds[0]
        super().__init__(x)


random.Random = Seeded
random.seed(7)
sys.path.insert(0, KIT)
import pygame  # noqa: E402
from PIL import Image  # noqa: E402
from dmd import app  # noqa: E402
from dmd.capture import read_capture  # noqa: E402
from dmd.i18n import set_language  # noqa: E402
from dmd.memvalues import derive, resolve_value  # noqa: E402
from dmd.outputs import LedRenderer, PreviewOutput  # noqa: E402

set_language("en")
ARGS = sys.argv[1:]
OUT = os.path.join(ROOT, "wiki", "images")
if ARGS[:1] == ["--out"]:
    OUT, ARGS = os.path.abspath(ARGS[1]), ARGS[2:]
CAPTURES = os.path.join(ROOT, "tests", "captures")
W, H = 1920, 460
LOG = app.Logger(None, echo=False)
CFG = dict(app.load_config(KIT, LOG), retroarch={"enabled": False}, textfiles={"enabled": False})

# the films: game, recorded game, from and to (seconds of the recording), seconds between two pictures, and whether
# the scene counts things along the game that the film shows (the tally of a Metal Slug mission)
FILMS = {
    "kof98_round_start": ("kof98", "kof98-20261109-174328", 22.6, 28.6, 0.05),
    "kof98_desperation_move": ("kof98", "kof98-20261109-174328", 120.4, 126.9, 0.05),
    "kof98_team_eliminated": ("kof98", "kof98-20261109-174328", 201.6, 208.6, 0.05),
    "kof97_player2_dm": ("kof97", "kof97-20261109-131539", 285.6, 296.0, 0.07),
    "kof94_desperation_move": ("kof94", "kof94-20261211-151534", 97.4, 105.4, 0.07),
    "kof95_desperation_move": ("kof95", "kof95-20261211-155017", 88.4, 97.0, 0.07),
    "kof96_super_desperation_move": ("kof96", "kof96-20261211-230637", 82.4, 90.8, 0.07),
    "kof99_super_desperation_move": ("kof99", "kof99-20261211-235602", 156.4, 165.4, 0.07),
    "kof2000_counter_mode": ("kof2000", "kof2000-20261213-111813", 126.6, 135.0, 0.07),
    "kof2001_four_fighters": ("kof2001", "kof2001-20261212-114323", 245.4, 254.4, 0.07),
    "kof2002_desperation_move": ("kof2002", "kof2002-20261212-115020", 58.6, 66.2, 0.07),
    "kof2003_leader_super": ("kof2003", "kof2003-20261213-192512", 81.6, 90.4, 0.07),
    "metal_slug_3_boss": ("mslug3", "mslug3-20261107-004854", 283.0, 292.6, 0.07, True),
    "metal_slug_3_mission_complete": ("mslug3", "mslug3-20261107-004854", 387.6, 403.6, 0.1, True),
}
# the pictures of the games: the second of the demo shown, for the games where the usual one shows too little
SHOWN = 45.0
AT = {key: 30.0 for key in ("mslug", "mslug2", "mslug3", "mslug4", "mslug5", "mslugx")}
AT.update({"kof94": 26.0, "kof2001": 26.0,       # before the demo's first K.O.: these two name the fighter in the ring apart
           "kof96": 52.0})                         # past FIGHT !, which veils the screen at the usual second


def hd_output():
    out = PreviewOutput({"enabled": True, "x": 0, "y": 0, "width": W, "height": H, "mode": "always", "style": "hd",
                         "logos": False}, lambda m: None)
    clock = [0.0]
    out.hd_view.clock = lambda: clock[0]
    return out, clock


def shot(out):
    assert out.hd_view is not None and out.hd_off is None, "the HD screen gave up"
    return Image.frombytes("RGB", (W, H), pygame.image.tostring(out.screen, "RGB"))


def save_gif(frames, path, every):
    """A GIF with one palette for the whole film (ffmpeg), or Pillow's when ffmpeg is not there.
    / Un GIF avec une palette pour tout le film (ffmpeg), ou celui de Pillow sans ffmpeg."""
    w, h = frames[0].size
    if shutil.which("ffmpeg"):
        cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r",
               f"{1 / every:.4f}", "-i", "-", "-filter_complex",
               "split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
               "-loop", "0", path]
        subprocess.run(cmd, input=b"".join(f.tobytes() for f in frames), check=True)
    else:
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=int(every * 1000), loop=0, optimize=True)
    print(path, len(frames), "pictures", os.path.getsize(path) // 1024, "KB")


def film(name):
    """A stretch of a recorded game on the HD marquee. Before it the values are followed reading by reading without
    drawing. Where the scene counts things along the game (the tally of a Metal Slug mission), it is made at the
    start and kept up to date, so that everything is right when the film starts.
    / Un passage d'une partie enregistrée sur le marquee HD. Avant lui les valeurs sont suivies lecture par lecture
    sans dessiner. Là où la scène compte des choses au fil de la partie (le bilan d'une mission de Metal Slug), elle
    est créée au début et tenue à jour."""
    game, capture, t0, t1, every = FILMS[name][:5]
    tally = len(FILMS[name]) > 5 and FILMS[name][5]
    out, clock = hd_output()
    eng = app.Engine(KIT, CFG, [out], LOG, demo_game=game)
    eng.sim = None
    eng.demo_until = None
    _, rows = read_capture(os.path.join(CAPTURES, capture + ".log"))
    g = eng.library.get(game) or {}
    tag = g.get("tag") if isinstance(g.get("tag"), dict) else {}
    lead = t0 - 6.0                                       # the screen drawn a little before, its effects under way
    times = sorted({round(r[0], 3) for r in rows if r[0] < lead} | {round(k * 0.1, 3) for k in range(int(lead * 10))})
    times += [round(lead + k * 0.01, 3) for k in range(int((t1 - lead) * 100) + 2)]
    i, frames, nxt, drawn, due = 0, [], t0, not tally, 0.0
    for t in times:
        clock[0] = t
        while i < len(rows) and rows[i][0] <= t + 1e-9:
            at, key, value = rows[i]
            i += 1
            if key != "_end":
                eng.state.update(key, value, t, at=at)   # the stick keeps the time it was read / garde son heure de lecture
        for k, spec in tag.items():
            v = resolve_value(spec, eng.state.values)
            if v is not None and eng.state.values.get(k) != v:
                eng.state.update(k, v, t, quiet=True)
        if eng.derived:
            for k, v in derive(eng.derived, eng.state.values).items():
                if eng.state.values.get(k) != v:
                    eng.state.update(k, v, t, quiet=True)
        frame = eng.step(t)
        scene = getattr(out.hd_view, "mslug", None)
        # a fight is drawn from its start, ten times a second: the side each fighter faces is learnt as a round starts
        # / un combat est dessiné depuis son début : le sens de chaque combattant s'apprend au début d'un round
        early = not tally and t >= due - 1e-9
        if t >= lead or not drawn or early:               # once at the start for a tally: the scene is made at its first picture
            due = t + 0.1
            out.hd_next = 0.0
            out.send(frame)
            drawn = True
            if t >= nxt - 1e-9 and t <= t1 + 1e-9:
                frames.append(shot(out).resize((W // 2, H // 2), Image.LANCZOS))
                nxt += every
        elif scene is not None:
            scene.update(eng, t)
    out.close()
    save_gif(frames, os.path.join(OUT, name + ".gif"), every)


def coin_screen():
    """The coin screen of a fighting game with nobody playing: two coins dropped, the credits, then PRESS START. The
    values are made up here, as a cabinet waiting for its players gives them.
    / L'écran des pièces d'un jeu de combat quand personne ne joue : deux pièces, les crédits, puis PRESS START."""
    out, clock = hd_output()
    eng = app.Engine(KIT, CFG, [out], LOG, demo_game="kof98")
    eng.sim = None
    eng.demo_until = None
    for k in ("health", "health_p2", "time"):
        eng.state.values.pop(k, None)
    v = {"p1_mode": 0, "p2_mode": 0, "credits": 0, "score": 0, "backdrop": 5, "stage": 0,
         "_p1_lost": 0, "_p1_ch0": 0, "_p1_ch1": 1, "_p1_ch2": 2, "_p1_ord0": 0, "_p1_ord1": 1, "_p1_ord2": 2,
         "_p2_lost": 0, "_p2_ch0": 21, "_p2_ch1": 22, "_p2_ch2": 23, "_p2_ord0": 0, "_p2_ord1": 1, "_p2_ord2": 2}
    events, every, frames, nxt = [(3.4, {"credits": 1}), (4.9, {"credits": 2})], 0.05, [], 2.6
    for i in range(int(9.2 * 100)):
        t = i / 100
        clock[0] = t
        while events and events[0][0] <= t:
            v.update(events.pop(0)[1])
        for k, val in v.items():
            eng.state.update(k, val, t)
        if eng.derived:
            for k, val in derive(eng.derived, eng.state.values).items():
                eng.state.update(k, val, t, quiet=True)
        frame = eng.step(t)
        out.hd_next = 0.0
        out.send(frame)
        if t >= nxt - 1e-9:
            frames.append(shot(out).resize((W // 2, H // 2), Image.LANCZOS))
            nxt += every
    out.close()
    save_gif(frames, os.path.join(OUT, "coin_screen_hd.gif"), every)


def games(only=None):
    out = []
    for path in sorted(os.listdir(os.path.join(ROOT, "wiki", "images", "games"))):
        key = os.path.splitext(path)[0]
        with open(os.path.join(KIT, "games", key + ".json"), encoding="utf-8") as f:
            g = json.load(f)
        fight = (isinstance(g.get("specials"), dict) or isinstance(g.get("moves"), dict)
                 or str(g.get("scene_from") or "").endswith("_combat"))
        if only is None or fight:
            out.append(key)
    return out


def picture(key, at=None):
    """The demo of a game at one moment: the HD marquee and, under it, the LED panel.
    / La démo d'un jeu à un moment : le marquee HD et, dessous, la dalle LED."""
    at = AT.get(key, SHOWN) if at is None else at
    out, clock = hd_output()
    eng = app.Engine(KIT, CFG, [out], LOG, demo_game=key)
    eng.demo_until = None
    led, frame, t = LedRenderer(5), None, 0.0
    while t <= at + 1e-9:
        clock[0] = t
        frame = eng.step(t)
        out.hd_next = 0.0
        out.send(frame)
        t = round(t + 0.04, 4)
    hd = shot(out).resize((W // 2, H // 2), Image.LANCZOS)
    out.close()
    panel = led.render(frame).convert("RGB")
    sheet = Image.new("RGB", (hd.width, hd.height + 10 + panel.height + 6), (14, 13, 18))
    sheet.paste(hd, (0, 0))
    sheet.paste(panel, ((hd.width - panel.width) // 2, hd.height + 10))
    path = os.path.join(OUT, "games", key + ".jpg")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path, quality=86)
    print(path, os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    pygame.init()
    os.makedirs(OUT, exist_ok=True)
    for name in ARGS or list(FILMS) + ["coin_screen_hd"]:
        if name in FILMS:
            film(name)
        elif name == "coin_screen_hd":
            coin_screen()
        elif name in ("fights", "games"):
            for key in games("fights" if name == "fights" else None):
                picture(key)
        else:
            picture(*name.split("@")[:1], *(float(x) for x in name.split("@")[1:2]))
    shutil.rmtree(TMP, ignore_errors=True)
