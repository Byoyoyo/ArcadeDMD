"""The book of moves of the fighters (1.41) and what stands beside it, checked. Every fighter of the games that list their desperation
moves has special moves to show, and they hold in the panel: alone, with two players, and once the desperation moves
have come forward, with arrows and letters a player can read. A recorded game of The King of Fighters '98 and one of
'97 with two players are then played on the HD screen: the book is drawn, the desperation moves come forward when one
can come out, and the setting of the window turns the book off. In the other fighting games the super gauge is never
drawn over the panel of the moves. Run by the check of every pull request.

Le carnet de coups des combattants et ce qui l'entoure, contrôlés. Chaque combattant des jeux qui listent leurs coups
désespérés a des coups spéciaux à montrer, et ils tiennent dans le panneau : seul, à deux joueurs, et quand les coups
désespérés sont passés devant, avec des flèches et des lettres lisibles. Une partie enregistrée de The King of
Fighters '98 et une de '97 à deux joueurs sont ensuite jouées sur l'écran HD : le carnet est dessiné, les coups
désespérés passent devant quand l'un d'eux peut sortir, et le réglage de la fenêtre coupe le carnet. Dans les autres
jeux de combat la jauge de super n'est jamais dessinée sur le panneau des coups.

usage: python tools/book_check.py
"""
import glob
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ["ARCADEDMD_LANG"] = "fr"
os.environ.pop("ARCADEDMD_FIGHT_BOOK", None)          # the settings decide here / ici les réglages décident
os.environ.pop("ARCADEDMD_FIGHT_STAGE", None)

from dmd import app, gui_setup, hd_book  # noqa: E402
from dmd.capture import read_capture  # noqa: E402
from dmd.hd_specials import fighter_rows  # noqa: E402
from dmd.memvalues import derive, resolve_value  # noqa: E402
from dmd.outputs import PreviewOutput  # noqa: E402

W, H = 1920, 470
CAPTURES = os.path.join(ROOT, "tests", "captures")
# the panel of a player as hd.draw_fight gives it to hd_book.draw_book: its width, and the height left for the cards
PANEL, HEIGHT = 748, 163


def games():
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "games", "*.json"))):
        with open(path, encoding="utf-8") as f:
            g = json.load(f)
        if isinstance(g.get("moves"), dict):
            out.append((os.path.basename(path)[:-5], g))
    return out


def check_layout():
    import pygame
    from dmd.hd import HDRenderer
    pygame.init()
    pygame.display.set_mode((1, 1))
    hd = HDRenderer(pygame, (W, H), ROOT, {"logos": False}, lambda *a: None, logos=None)
    S, seen, wider = hd.S, 0, {}
    found = games()
    assert len(found) >= 3, "the games that list their desperation moves"

    def held(where, cards, room, least_r, least_size, whole):
        ch, stacked, per, places = hd_book._layout(hd, cards, room, HEIGHT)
        assert len(places) == len(cards) and per * ch <= HEIGHT + 1, where
        for (_, _, groups, slots, title), (c, k, left, cw, text, size, r, sp) in zip(cards, places):
            assert r >= S(least_r) and size >= S(least_size), f"{where}: {title} too small to read ({r}, {size})"
            assert left + cw <= room + 1 and k < per, where
            cmd, wide = hd_book._width(slots, len(groups), r, sp), hd_book._wide(hd, text, size)
            assert (max(cmd, wide) if stacked else cmd + S(10) + wide) <= cw - S(6), f"{where}: {title} out of its card"
            assert text == title or (not whole and len(text) >= 13), f"{where}: {title} cut down to {text}"

    for key, g in found:
        fighters = [n for n, v in g["moves"].items() if isinstance(v, list)]
        assert fighters, key
        for name in fighters:
            cards = hd_book._deck(fighter_rows(g, name)[0], False)
            assert cards, f"{key} {name}: no special move to show"
            # eight cards with names of more than 24 letters (Bao's PSYCHO BALL ATTACK: AIR FRONT, Jhun's stances, '99
            # and 2000) are written whole and a little smaller / des noms très longs sont écrits entiers, un peu plus petits
            long = max(len(c[4]) for c in cards) > 24
            held(f"{key} {name}, alone", cards, S(PANEL - 16), 11, 13 if long else 15, True)
            span = S(PANEL - 24)
            held(f"{key} {name}, two players", cards, span - S(hd_book.BESIDE), 9, 12, False)
            wd = hd_book.forward_width(hd, cards, span, HEIGHT)
            wider[(key, name)] = wd
            if wd > S(hd_book.BESIDE):                            # his desperation moves widen: his special moves still read
                held(f"{key} {name}, desperation moves forward", cards, span - wd, 9, 12, False)
            seen += 1
    # forward, each row keeps its name clear of its arrows and its arrows clear of the row under them, within the
    # height: bigger arrows touched the frame of their card, and the last card ran down to the frame of the panel
    # (1.41 test 16) / devant, chaque ligne garde son nom à l'écart de ses flèches et ses flèches de la ligne du dessous
    for room, tall in ((157, 158), (157, 170), (163, 175)):
        for n in range(1, 5):
            ch, nf, r, yn, yc = hd_book._card_size(hd, n, S(room), S(tall), 1.0)
            where = f"{n} desperation moves forward in {tall} px"
            assert n * ch <= S(tall) + 0.5 and yn - nf / 2 >= 0, f"{where}: out of the height"
            assert yn + nf / 2 <= yc - r + S(1) and yc + r + S(3) <= ch, f"{where}: a name or the next row against the arrows ({ch}, {nf}, {r}, {yn}, {yc})"
            assert r >= S(9) and nf >= S(12), f"{where}: too small to read ({r}, {nf})"
            small = hd_book._card_size(hd, n, S(room), S(tall), 0.0)
            assert r >= small[2] and ch >= small[0] and (n > 3 or r > small[2]), f"{where}: bigger than when none can come out ({r}, {small[2]})"
    most = sum(1 for wd in wider.values() if wd >= S(hd_book.FORWARD[0]))
    assert most * 2 > seen, f"the desperation moves come forward at their widest for most fighters ({most} of {seen})"
    assert wider[("kof98", "ROBERT")] == S(350) and wider[("kof97", "KIM")] >= S(350), "the fighters of the recorded games"
    pygame.quit()
    return seen, most


def play(game, capture, start, stops, cfg=None):
    """Replays a recorded game on the HD screen and gives what the book holds at the seconds asked.
    / Rejoue une partie enregistrée sur l'écran HD et donne ce que le carnet contient aux secondes demandées."""
    clock, said = [0.0], []
    log = app.Logger(None, echo=False)
    conf = dict(app.load_config(ROOT, log), retroarch={"enabled": False}, textfiles={"enabled": False})
    out = PreviewOutput(dict({"enabled": True, "x": 0, "y": 0, "width": W, "height": H, "mode": "always", "style": "hd",
                              "logos": False}, **(cfg or {})), said.append)
    out.hd_view.clock = lambda: clock[0]
    eng = app.Engine(ROOT, conf, [out], log, demo_game=game)
    eng.sim = None
    eng.demo_until = None
    _, rows = read_capture(os.path.join(CAPTURES, capture))
    g = eng.library.get(game) or {}
    tag = g.get("tag") if isinstance(g.get("tag"), dict) else {}
    i, t, got, stops = 0, 0.0, [], sorted(stops)
    while stops:
        clock[0] = t
        while i < len(rows) and rows[i][0] <= t + 1e-9:
            at, name, value = rows[i]
            i += 1
            if name != "_end":
                eng.state.update(name, value, t, at=at)     # the stick keeps the time it was read
        for k, spec in tag.items():
            v = resolve_value(spec, eng.state.values)
            if v is not None and eng.state.values.get(k) != v:
                eng.state.update(k, v, t, quiet=True)
        if eng.derived:
            for k, v in derive(eng.derived, eng.state.values).items():
                if eng.state.values.get(k) != v:
                    eng.state.update(k, v, t, quiet=True)
        frame = eng.step(t)
        if t >= start:                                            # the screen drawn from there on / l'écran dessiné à partir de là
            out.hd_next = 0.0
            out.send(frame)
            assert out.hd_view is not None and out.hd_off is None, f"{game}: the HD screen gave up at {t:.1f} s ({said[-1:]})"
        if t >= stops[0] - 1e-9:
            hd = out.hd_view
            got.append(({s: round(v[0], 2) for s, v in hd.book_k.items()}, len(hd.book_lay), out.screen.copy(),
                        dict(hd.team_size)))
            stops.pop(0)
        t += 0.08 if t >= start - 2 else 0.25
    out.close()
    return got


def lit(surface, x0, x1, y0, y1):
    """Whether something is drawn in a part of the screen. / Si quelque chose est dessiné dans une partie de l'écran."""
    return any(sum(surface.get_at((x, y))[:3]) > 90 for x in range(x0, x1, 7) for y in range(y0, y1, 5))


def check_screen():
    # a player alone: his special moves under his name, his desperation moves on the side nobody plays
    quiet, stock = play("kof98", "kof98-20261109-165045.log", 26.0, (36.0, 44.0))
    assert quiet[1] >= 1 and quiet[0] == {"p1": 0.0}, f"alone, no stock: the book drawn, the desperation moves pale ({quiet[:2]})"
    assert stock[0]["p1"] > 0.9, f"a stock: the desperation moves come forward ({stock[0]})"
    assert lit(quiet[2], 1160, 1860, 320, 455) and lit(quiet[2], 60, 760, 300, 455), "both halves hold the book"
    assert lit(quiet[2], 1500, 1890, 4, 44), "PRESS START small in the top row, above the desperation moves"
    # two players: a book each, the desperation moves of the one who can do one come forward
    both, one = play("kof97", "kof97-20261109-131539.log", 276.0, (282.0, 289.0))
    assert both[0] == {"p1": 0.0, "p2": 0.0} and both[1] >= 2, f"two players: a book each ({both[:2]})"
    assert one[0]["p2"] > 0.9 and one[0]["p1"] < 0.1, f"only the player who can do one sees his come forward ({one[0]})"
    # forward they are bigger and stop above the bottom margin of the panel, whose frame they ran down to
    fwd, = play("kof97", "kof97-20261212-182332.log", 149.0, (151.6,))
    assert fwd[0]["p1"] > 0.9, f"a stock: the desperation moves of player 1 forward ({fwd[0]})"
    assert lit(fwd[2], 420, 820, 300, 440) and not lit(fwd[2], 420, 820, 446, 451), "forward, nothing drawn in the bottom margin of the panel"
    # "fight_book": false gives the panel of the desperation moves alone back, PRESS START big on the side nobody plays
    off, = play("kof98", "kof98-20261109-165045.log", 34.0, (36.0,), {"fight_book": False})
    assert off[0] == {} and off[1] == 0, f"turned off: no book ({off[:2]})"
    assert lit(off[2], 1160, 1860, 340, 450) and not lit(off[2], 1500, 1890, 4, 44), "PRESS START big, none in the top row"


def check_over():
    """What the tighter fight screen draws over itself. Under FIGHT ! the health bars stay seen, darker: on a layer
    with a transparency of its own the veil came out opaque and they vanished (1.41 test 8). And the frame of the
    wins keeps its top line, which the credits took with them.
    / Ce que l'écran serré dessine par-dessus lui-même : sous FIGHT ! les barres de vie restent visibles, plus
    sombres, et le cadre des victoires garde son trait du haut, que les crédits emportaient."""
    fight, later = play("kof98", "kof98-20261109-174328.log", 20.0, (28.6, 60.0))   # drawn from 20 s: the logo in place
    rows = [y for y in range(0, H, 2)                             # the rows the letters cross / les lignes des lettres
            if sum(1 for x in range(500, 1420, 4) if sum(fight[2].get_at((x, y))[:3]) > 500) > 60]
    assert len(rows) > 50, f"FIGHT ! is on the screen 28.6 s into the recorded game, big ({len(rows) * 2} px high)"
    mid = (rows[0] + rows[-1]) / 2
    assert abs(mid - H / 2) < 30, f"FIGHT ! in the middle of the whole screen (its middle at {mid:.0f} of {H})"
    bar = [tuple(fight[2].get_at((x, 100))[:3]) for x in range(200, 600, 40)]
    assert all(30 < c[1] < 150 for c in bar), f"the health bar seen through the veil under FIGHT !, darker ({bar[:2]})"
    sizes = later[3]
    assert sizes.get("p1") and sizes.get("p1") == sizes.get("p2"), f"the two teams beside the names, the same size ({sizes})"
    duo, = play("kof97", "kof97-20261109-131539.log", 297.0, (299.0,))
    lines = [y for y in range(330, H) if sum(1 for x in range(830, 1090, 2) if sum(duo[2].get_at((x, y))[:3]) > 150) > 90]
    edges = [y for k, y in enumerate(lines) if k == 0 or y - lines[k - 1] > 1]
    assert len(edges) == 2, f"two players: the frame of the wins whole under the credits, its top line and its bottom one ({edges})"


def check_gauge():
    """In the other fighting games a side shows the super gauge or the panel of its moves, which has its own gauge,
    never one over the other. The demo of Art of Fighting is played: the player has his panel, the other side its gauge.
    / Dans les autres jeux de combat un côté montre la jauge de super ou le panneau de ses coups, qui a sa propre jauge,
    jamais l'un sur l'autre."""
    import dmd.hd as hd
    clock, drawn = [0.0], {"panel": set(), "gauge": set()}
    real_panel, real_gauge = hd.draw_specials, hd.HDRenderer.draw_super

    def panel(view, screen, moves, specials, side, *args, **kw):
        drawn["panel"].add((clock[0], side))
        return real_panel(view, screen, moves, specials, side, *args, **kw)

    def gauge(self, screen, vals, side, *args, **kw):
        if vals.get("power" if side == "p1" else "power_p2") is not None:
            drawn["gauge"].add((clock[0], side))
        return real_gauge(self, screen, vals, side, *args, **kw)

    hd.draw_specials, hd.HDRenderer.draw_super = panel, gauge
    try:
        log = app.Logger(None, echo=False)
        conf = dict(app.load_config(ROOT, log), retroarch={"enabled": False}, textfiles={"enabled": False})
        for stage in (False, True):
            said = []
            out = PreviewOutput({"enabled": True, "x": 0, "y": 0, "width": W, "height": H, "mode": "always", "style": "hd",
                                 "logos": False, "fight_stage": stage}, said.append)
            out.hd_view.clock = lambda: clock[0]
            eng = app.Engine(ROOT, conf, [out], log, demo_game="aof")
            eng.demo_until = None
            drawn["panel"].clear()
            drawn["gauge"].clear()
            t = 0.0
            while t <= 24.0:
                clock[0] = t
                frame = eng.step(t)
                if t >= 12.0:
                    out.hd_next = 0.0
                    out.send(frame)
                    assert out.hd_view is not None and out.hd_off is None, f"aof: the HD screen gave up at {t:.1f} s ({said[-1:]})"
                t = round(t + 0.08, 4)
            out.close()
            where = "with the stage" if stage else "on black"
            assert {s for _, s in drawn["panel"]} == {"p1"}, f"{where}: the player has the panel of his moves ({drawn['panel']})"
            assert {s for _, s in drawn["gauge"]} == {"p2"}, f"{where}: the gauge on the other side only ({sorted(drawn['gauge'])[:4]})"
    finally:
        hd.draw_specials, hd.HDRenderer.draw_super = real_panel, real_gauge


def check_stocks():
    """A gauge that holds its stocks (The King of Fighters '99 and 2000): the stocks are its whole parts, the bar what is
    left over, full at three where the badge says MAX. A desperation move is told from the game's flag, named by the
    number the game gives it where a recording taught it, whatever the stick read; the stronger one with a stock and the
    life flashing red ('99) or with three stocks at once (2000). / Une jauge qui contient ses stocks : les stocks sont
    ses parts entières, la barre le reste. Un coup désespéré est dit d'après le drapeau du jeu, nommé par le numéro que
    le jeu lui donne là où il est connu ; le plus fort avec un stock et la vie rouge ('99) ou trois stocks d'un coup (2000)."""
    from dmd.hd_moves import Moves, badge, stock_gauge

    class Quiet:
        def log(self, *a):
            pass

    def game(key):
        with open(os.path.join(ROOT, "games", key + ".json"), encoding="utf-8") as f:
            return json.load(f)

    both = {"p1": True, "p2": True}
    g = game("kof99")
    assert stock_gauge(g) == 48, "kof99: a stock for each 0x30 of its gauge"
    m = Moves(Quiet())
    vals = {"p1_char": "ROBERT", "p2_char": "KIM", "_pow": 0x39, "_pow_p2": 0x90, "_dm": 2, "_dm_p2": 0, "health": 60,
            "health_p2": 60, "_p1_act": 0, "_p2_act": 0}
    m.update(vals, {}, 1.0, "k", g, both)
    assert m.gauge(vals, "") == (9, 1), f"kof99: 0x39 is a stock and 9 ({m.gauge(vals, '')})"
    assert m.gauge(vals, "_p2") == (48, 3), f"kof99: 0x90 is three stocks, the bar full ({m.gauge(vals, '_p2')})"
    assert badge(3, 3, False, False, False)[0] == "MAX" and badge(1, 3, False, False, False)[0] == "1 STOCK"
    assert badge(1, 3, False, False, True)[0] in ("STOCK + VIE ROUGE", "STOCK + RED LIFE"), "kof99: a stock and the red life on the badge"
    assert m.available("p1", vals, 60) and not m.available("p1", dict(vals, _pow=0x2F), 5), "kof99: a move needs a stock"
    vals.update(_pow=0x09, _dm=3, _p1_act=176)                    # the flag, a stock gone, the number of his Ryuuko Ranbu
    m.update(vals, {}, 1.2, "k", g, both)
    r = m.sides["p1"].result
    assert r is not None and r[2] == "DM !" and r[1] == 0, f"kof99: DM ! on the row the game names ({r})"
    vals.update(_dm=2, _p1_act=0)
    m.update(vals, {}, 4.0, "k", g, both)
    vals.update(_pow_p2=0x60, _dm_p2=3, _p2_act=177, health_p2=10)   # Kim's Hou'ou Kyaku with the life flashing red
    m.update(vals, {}, 4.2, "k", g, both)
    r = m.sides["p2"].result
    assert r is not None and r[2] == "SDM !" and r[1] == 0, f"kof99: SDM ! with a stock and the red life ({r})"
    g = game("kof2000")
    m = Moves(Quiet())
    vals = {"p1_char": "KIM", "p2_char": "ROBERT", "_pow": 0x90, "_pow_p2": 0x30, "_dm": 0, "_dm_p2": 0, "health": 10,
            "health_p2": 60, "_p1_act": 0, "_p2_act": 0}
    m.update(vals, {}, 1.0, "k", g, both)
    vals.update(_pow_p2=0, _dm_p2=1, _p2_act=176)
    m.update(vals, {}, 1.2, "k", g, both)
    r = m.sides["p2"].result
    assert r is not None and r[2] == "DM !" and r[1] == 0, f"kof2000: DM ! with a stock ({r})"
    vals.update(_pow=0x60, _dm=1, _p1_act=177)                    # a stock of three, the life low: no stronger one there
    m.update(vals, {}, 1.4, "k", g, both)
    r = m.sides["p1"].result
    assert r is not None and r[2] == "DM !", f"kof2000: the red life makes no stronger move ({r})"
    vals.update(_dm=0, _p1_act=0, _pow=0x90)
    m.update(vals, {}, 5.0, "k", g, both)
    vals.update(_pow=0, _dm=1, _p1_act=177)                       # three stocks at once / trois stocks d'un coup
    m.update(vals, {}, 5.2, "k", g, both)
    r = m.sides["p1"].result
    assert r is not None and r[2] == "SDM !", f"kof2000: SDM ! with three stocks at once ({r})"
    # its two modes: started with three stocks, by the number the game gives their start; the gauge is then their timer,
    # no stock is counted on it, and the desperation moves come out at will in Counter Mode, none in Armor Mode; a move
    # told by the game's flag is one whatever the buttons / ses deux modes : la jauge est leur chrono, aucun stock
    # n'y est compté, les coups désespérés sortent à volonté en Counter Mode, aucun en Armor Mode
    m = Moves(Quiet())
    vals = {"p1_char": "ROBERT", "p2_char": "KIM", "_pow": 0x90, "_pow_p2": 0x90, "_dm": 0, "_dm_p2": 0, "health": 60,
            "health_p2": 60, "_p1_act": 0, "_p2_act": 0}
    m.update(vals, {}, 1.0, "k", g, both)
    vals.update(_pow=0x8F, _p1_act=77, _pow_p2=0x8E, _p2_act=78)
    m.update(vals, {}, 1.2, "k", g, both)
    s1, s2 = m.sides["p1"], m.sides["p2"]
    assert s1.gmode and s1.gmode[0] == "COUNTER MODE" and s2.gmode and s2.gmode[0] == "ARMOR MODE", "kof2000: its modes"
    assert m.gauge(vals, "") == (0x8F, 0) and m.gauge(vals, "_p2") == (0x8E, 0), "kof2000: a mode's gauge is its timer"
    assert m.available("p1", vals, 60) and not m.available("p2", vals, 60), "kof2000: moves in Counter Mode only"
    vals.update(_pow=0x60, _p1_act=0, _pow_p2=0x5F, _p2_act=0)    # two thirds left: no stock gone, no move told
    m.update(vals, {}, 6.0, "k", g, both)
    assert s1.gmode and s1.result is None and m.gauge(vals, "") == (0x60, 0), "kof2000: the timer is no stock spent"
    s1.abc_t = 6.1                                                # three buttons down, then the game's flag
    vals.update(_pow=0x5E, _dm=3, _p1_act=248)
    m.update(vals, {}, 6.2, "k", g, both)
    r = s1.result
    assert r is not None and r[2] == "DM !" and r[1] == 0, f"kof2000: DM ! in Counter Mode, on the row the game names ({r})"
    vals.update(_pow=0, _dm=2, _p1_act=0, _pow_p2=0)
    m.update(vals, {}, 12.0, "k", g, both)
    assert s1.gmode is None and s2.gmode is None and m.gauge(vals, "") == (0, 0), "kof2000: over when the gauge is empty"
    vals.update(_pow=0x20, _p1_act=77)                            # its number without three stocks starts nothing
    m.update(vals, {}, 13.0, "k", g, both)
    assert s1.gmode is None, "kof2000: no mode without every stock"
    # 2001: a team of four fields one to four fighters; one stock, and one more for each striker, on a gauge that is
    # shorter with each; the game's flag alone tells a desperation move, a stock going to a striker's call too
    # / 2001 : une équipe de quatre aligne un à quatre combattants ; un stock, et un de plus par striker
    from dmd.hd_fight import FightFX
    from dmd.hd_moves import full_pow_of, stock_plus
    g = game("kof2001")
    four = {"_p1_seq0": 21, "_p1_seq1": 18, "_p1_seq2": 36, "_p1_seq3": 8}
    assert FightFX.team_size(four, "p1") == 4, "kof2001: a team that fields its four fighters"
    assert FightFX.team_size(dict(four, _p1_seq2=255, _p1_seq3=255), "p1") == 2, "kof2001: two fighters, two strikers"
    assert FightFX.team_size({"_p1_seq0": 21, "_p1_seq1": 18, "_p1_seq2": 36}, "p1") == 3, "three fighters elsewhere"
    assert stock_plus(g, {"_ratio": 3}, "") == 3 and stock_plus(g, {"_ratio_p2": 1}, "_p2") == 1, "kof2001: its strikers"
    assert [full_pow_of(g, {"_ratio": k}, "") for k in range(4)] == [80, 60, 48, 40], "kof2001: its gauge by its strikers"
    m = Moves(Quiet())
    vals = {"p1_char": "ROBERT", "p2_char": "RAMON", "_pow": 0, "_pow_p2": 0, "_stock": 2, "_stock_p2": 1, "_dm": 2,
            "_dm_p2": 2, "health": 60, "health_p2": 60, "_p1_act": 0, "_p2_act": 0, "_ratio": 1, "_ratio_p2": 0}
    m.update(vals, {}, 1.0, "k", g, both)
    vals.update(_stock_p2=0)                                      # a stock gone with no flag: a striker called
    m.update(vals, {}, 1.2, "k", g, both)
    assert m.sides["p2"].result is None, f"kof2001: a stock gone without the game's flag tells nothing ({m.sides['p2'].result})"
    vals.update(_stock=1, _dm=3, _p1_act=176)
    m.update(vals, {}, 2.0, "k", g, both)
    r = m.sides["p1"].result
    assert r is not None and r[2] == "DM !" and r[1] == 0, f"kof2001: DM ! with a stock, on the row the game names ({r})"
    vals.update(_dm=2, _p1_act=0, _stock=2)
    m.update(vals, {}, 6.0, "k", g, both)
    vals.update(_stock=0, _dm=3, _p1_act=168)                     # two stocks at once / deux stocks d'un coup
    m.update(vals, {}, 6.2, "k", g, both)
    r = m.sides["p1"].result
    assert r is not None and r[2] == "SDM !" and r[1] == 1, f"kof2001: SDM ! with two stocks at once ({r})"


def check_leader():
    """The move of a team's leader (The King of Fighters 2003, a Leader Super): listed under his desperation moves
    while he is in the ring, lit once the stocks it takes are there, absent for his teammates, and told when those
    stocks go at once. On a recorded game the book of a player alone holds it for the leader and not for his teammate;
    then every fighter of the game is drawn as the leader, alone and beside another player, with the stocks and
    without: no name cut, the arrows still read.
    / Le coup du chef d'équipe (Leader Super) : listé sous ses coups désespérés tant qu'il est dans le ring, allumé
    quand ses stocks sont là, absent pour ses équipiers, annoncé quand ces stocks partent d'un coup. Puis chaque
    combattant du jeu est dessiné en chef, seul et à deux : aucun nom coupé, des flèches encore lisibles."""
    from dmd.hd_moves import LEADER_KEY, Moves, leader_words

    class Quiet:
        def log(self, *a):
            pass

    with open(os.path.join(ROOT, "games", "kof2003.json"), encoding="utf-8") as f:
        g = json.load(f)
    both = {"p1": True, "p2": True}
    words = leader_words()
    assert len(words) == 3 and all(isinstance(w, str) and w for w in words), "the words of a leader's move, in the language in use"
    start = {"p1_char": "ROBERT", "p2_char": "JOE", "_pow": 0, "_pow_p2": 0, "_stock": 3, "_stock_p2": 3, "health": 60,
             "health_p2": 60, "_p1_leader": 1, "_p2_leader": 0}
    m, vals = Moves(Quiet()), dict(start)
    m.update(vals, {}, 1.0, "k", g, both)
    rows = m.rows(g, "ROBERT")
    assert m.leader_need == 2 and len(rows) == 2, f"kof2003: a leader's move takes two stocks, apart from his two others ({rows})"
    assert m.leads("p1", vals) and not m.leads("p2", vals), "kof2003: the leader is the fighter the game marks so"
    assert len(m.leader_lines("p1", vals, g, "ROBERT")) == 2 and m.leader_lines("p2", vals, g, "JOE") == [], "his alone"
    assert m.leader_ready("p1", vals) and not m.leader_ready("p1", dict(vals, _stock=1)), "kof2003: lit with its two stocks"
    vals.update(_stock=1, _stock_p2=1)                            # two stocks at once, from the leader and from another
    m.update(vals, {}, 1.2, "k", g, both)
    r, other = m.sides["p1"].result, m.sides["p2"].result
    assert r is not None and r[2] == LEADER_KEY and r[1] == len(rows), f"kof2003: two stocks at once tell the leader's move ({r})"
    assert other is None or other[2] != LEADER_KEY, f"kof2003: not from a fighter who is not the leader ({other})"
    m, vals = Moves(Quiet()), dict(start)
    m.update(vals, {}, 1.0, "k", g, both)
    vals.update(_stock=2)                                         # one stock: a desperation move, as before
    m.update(vals, {}, 1.2, "k", g, both)
    r = m.sides["p1"].result
    assert r is None or r[2] != LEADER_KEY, f"kof2003: one stock gone is no leader's move ({r})"

    # a move that is its buttons one after the other (Duolon's came out so on the cabinet), a direction among them
    # (Yamazaki): no + between them / un coup qui est une suite de boutons, une direction parmi eux
    line, = hd_book._leader_lines(m, "p1", m.rows(g, "DUOLON"), m.leader_rows(g, "DUOLON"), True, 2.0)
    assert line[7]["seq"] and line[5] == [["A"], ["C"], ["B"], ["D"]] and line[1] == [], f"kof2003 Duolon: four buttons in a row ({line[5]})"
    line, = hd_book._leader_lines(m, "p1", m.rows(g, "YAMAZAKI"), m.leader_rows(g, "YAMAZAKI"), True, 2.0)
    assert line[7]["seq"] and [type(t[0]) for t in line[5]] == [str, str, int, str, str], f"kof2003 Yamazaki: a direction among them ({line[5]})"
    line = hd_book._leader_lines(m, "p1", m.rows(g, "KIM"), m.leader_rows(g, "KIM"), True, 2.0)[0]
    assert not line[7]["seq"] and line[5] == [["B"], ["D"]] and len(line[1]) == 5, f"kof2003 Kim: a motion, then two buttons together ({line[5]})"

    # a recorded game, a player alone: Robert leads with three stocks, then with one; Joe, his teammate, has none
    seen = []
    real_plate, real_name, real_fit = hd_book._plate_dm, hd_book._name, hd_book._fit

    def plate(hd, screen, moves, lines, *a, **k):
        seen.append([(ln[7] or {}).get("ready") for ln in lines])
        return real_plate(hd, screen, moves, lines, *a, **k)

    hd_book._plate_dm = plate
    try:
        for stop, want, what in ((30.2, [None, None, True, True], "the leader with his stocks: his two moves, lit"),
                                 (45.0, [None, None, False, False], "the leader with one stock: his two moves, pale"),
                                 (70.0, [None, None], "his teammate: the desperation moves alone")):
            del seen[:]
            play("kof2003", "kof2003-20261213-110302.log", stop - 3.0, (stop,))
            assert seen and seen[-1] == want, f"kof2003 at {stop} s, {what} ({seen[-1:]})"
    finally:
        hd_book._plate_dm = real_plate

    # every fighter as the leader in the ring, on the screen of two recorded games / chaque combattant en chef
    fighters = [n for n, v in g["moves"].items() if isinstance(v, list) and any(mv.get("leader") for mv in v)]
    assert len(fighters) >= 30, f"kof2003: the fighters who have a leader's move ({len(fighters)})"
    drawn = 0
    for capture, until, sides in (("kof2003-20261213-110302.log", 30.2, ("p1",)), ("kof2003-20261212-175423.log", 53.0, ("p1", "p2"))):
        clock, said, notes = [0.0], [], []
        log = app.Logger(None, echo=False)
        conf = dict(app.load_config(ROOT, log), retroarch={"enabled": False}, textfiles={"enabled": False})
        out = PreviewOutput({"enabled": True, "x": 0, "y": 0, "width": W, "height": H, "mode": "always", "style": "hd",
                             "logos": False}, said.append)
        out.hd_view.clock = lambda: clock[0]
        eng = app.Engine(ROOT, conf, [out], log, demo_game="kof2003")
        eng.sim = None
        eng.demo_until = None
        _, rows = read_capture(os.path.join(CAPTURES, capture))
        i, t = 0, 0.0
        while t < until:
            clock[0] = t
            while i < len(rows) and rows[i][0] <= t + 1e-9:
                at, name, value = rows[i]
                i += 1
                if name != "_end":
                    eng.state.update(name, value, t, at=at)
            if eng.derived:
                for k, v in derive(eng.derived, eng.state.values).items():
                    if eng.state.values.get(k) != v:
                        eng.state.update(k, v, t, quiet=True)
            frame = eng.step(t)
            if t >= until - 2:
                out.hd_next = 0.0
                out.send(frame)
            t += 0.08 if t >= until - 4 else 0.25
        moves, ready, on = out.hd_view.fight.moves, [True], [False]
        moves.leads = lambda side, vals: side in sides
        moves.leader_ready = lambda side, vals: ready[0]

        def name_(hd, text, *a, **k):
            cut = real_name(hd, text, *a, **k)
            if on[0]:
                notes.append(("name", text, cut[0], cut[1]))
            return cut

        def fit(hd, *a, **k):
            r = real_fit(hd, *a, **k)
            if on[0]:
                notes.append(("r", r[0]))
            return r

        def cards(hd, *a, **k):
            on[0] = True
            try:
                return real_cards(hd, *a, **k)
            finally:
                on[0] = False

        def plate2(hd, *a, **k):
            on[0] = True
            try:
                return real_plate(hd, *a, **k)
            finally:
                on[0] = False

        real_cards = hd_book._cards
        hd_book._name, hd_book._fit, hd_book._cards, hd_book._plate_dm = name_, fit, cards, plate2
        try:
            for name in fighters:
                for ready[0] in (True, False):
                    del notes[:]
                    for _ in range(6):                            # the cards settle in a third of a second
                        clock[0] = t
                        for side in sides:
                            eng.state.update(side + "_char", name, t, quiet=True)
                        out.hd_next = 0.0
                        out.send(eng.step(t))
                        assert out.hd_view is not None and out.hd_off is None, f"kof2003 {name}, leader: the HD screen gave up ({said[-1:]})"
                        t += 0.08
                    last = {}
                    for n in notes:
                        if n[0] == "name":
                            last[n[1]] = n[2:]
                    cut = [k for k, v in last.items() if v[0] != k]
                    assert last and not cut, f"kof2003 {name}, leader, {len(sides)} player(s): a name cut ({cut})"
                    small = min(n[1] for n in notes if n[0] == "r")
                    assert small >= out.hd_view.S(9) and min(v[1] for v in last.values()) >= out.hd_view.S(12), \
                        f"kof2003 {name}, leader, {len(sides)} player(s): too small to read ({small})"
                    drawn += 1
        finally:
            hd_book._name, hd_book._fit, hd_book._cards, hd_book._plate_dm = real_name, real_fit, real_cards, real_plate
            out.close()
    return len(fighters), drawn


def check_pad():
    """The stick panel of a player alone, over every answer of the game: DM !, RATÉ, and a desperation move whose whole
    motion was done that the game took nothing for, with neither word nor colour (it took the HD screen down in
    1.41 test 5). / La manette sur chaque réponse du jeu, dont un coup désespéré complet sans mot ni couleur."""
    import pygame
    from dmd import hd_pad
    from dmd.hd import HDRenderer
    from dmd.hd_moves import Moves
    pygame.init()
    pygame.display.set_mode((1, 1))
    hd = HDRenderer(pygame, (W, H), ROOT, {"logos": False}, lambda *a: None, logos=None)
    for key, g in games():
        moves = Moves(hd)
        sd = moves.sides["p1"]
        for name in [n for n, v in g["moves"].items() if isinstance(v, list)][:3]:
            for res in ((1.0, 0, None, None, [], False), (1.0, 0, "RATÉ", (255, 70, 60), [], False),
                        (1.0, 0, "DM !", (255, 214, 120), [], False)):
                sd.result = res
                title, col = hd_pad.doing(moves, sd, g, name, 1.5, "p1")
                assert title and col is not None, f"{key} {name}: {res[2]} named with a colour"
                hd_pad.draw_pad(hd, pygame.Surface((W, H)), moves, "p1", g, name, 834, 1086, 330, 455, 1.5)
    pygame.quit()


def check_window():
    with tempfile.TemporaryDirectory() as tmp:
        routes = gui_setup.Setup(tmp, lambda *_: None).routes()
        get, save = routes[("GET", "/api/screens")], routes[("POST", "/api/screens")]
        assert get({})["preview"]["fight_book"] is not False, "on until told otherwise"
        assert save({"preview": {"fight_book": False}})["ok"] is True
        with open(os.path.join(tmp, "config.json"), encoding="utf-8") as f:
            assert json.load(f)["outputs"]["preview"]["fight_book"] is False, "saved in config.json"
        assert get({})["preview"]["fight_book"] is False, "read back by the window"
        assert save({"preview": {"fight_book": True}})["ok"] is True and get({})["preview"]["fight_book"] is True, "and on again"
        # the tighter fight screen that comes with the book: on until told otherwise, saved and read back the same way
        assert get({})["preview"]["fight_compact"] is not False, "the tighter screen on until told otherwise"
        assert save({"preview": {"fight_compact": False}})["ok"] is True and get({})["preview"]["fight_compact"] is False
        with open(os.path.join(tmp, "config.json"), encoding="utf-8") as f:
            saved = json.load(f)["outputs"]["preview"]
        assert saved["fight_compact"] is False and saved["fight_book"] is True, "saved in config.json, the book left as it was"


def main():
    n, most = check_layout()
    print(f"ok  layout ({n} fighters, the desperation moves at their widest for {most})")
    check_screen()
    print("ok  screen")
    check_over()
    print("ok  over")
    check_gauge()
    print("ok  gauge")
    check_stocks()
    print("ok  stocks")
    n, drawn = check_leader()
    print(f"ok  leader ({n} fighters with a leader's move, {drawn} books drawn)")
    check_pad()
    print("ok  pad")
    check_window()
    print("ok  window")
    return 0


if __name__ == "__main__":
    sys.exit(main())
