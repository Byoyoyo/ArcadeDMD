"""The book of moves of a fighter, in the fights without their stage (1.41).

Where the game lists its desperation moves (The King of Fighters '97, '98, 2002), the panel under a player's name lists
every move of his fighter: the special moves, each a card with its name over its command, and the desperation moves
beside them. A special move lights up arrow after arrow as the stick does it. The desperation moves are pale until one
can come out, then they come forward: wider and bigger with two players, and bigger still when the player is alone,
where they take the side nobody plays. "fight_book": false in the settings of the marquee gives the panel of the
desperation moves alone back.

Le carnet de coups d'un combattant, dans les combats sans décor. Là où le jeu liste ses coups désespérés, le panneau
sous le nom d'un joueur liste tous les coups de son combattant : les coups spéciaux, chacun une carte avec son nom
au-dessus de sa commande, et les coups désespérés à côté. Un coup spécial s'allume flèche après flèche quand le stick
le fait. Les coups désespérés sont pâles tant qu'aucun ne peut sortir, puis ils passent devant : plus larges et plus
gros à deux joueurs, et plus gros encore quand le joueur est seul, où ils prennent le côté sans joueur. "fight_book" à
false dans les réglages du marquee rend le panneau des seuls coups désespérés.
"""
import math
import os

from .hd_moves import (BTN_COL, CLASS, CREAM, GOLD, GREY, LEADER, LEADER_KEY, MIRROR, MISS, _plate, arrow, button,
                       draw_panel, leader_words)
from .hd_specials import HOLD_COL, WHEN, _buttons, fighter_rows
from .hd_stick import progress, steps_of
from .i18n import tr

PALE = (176, 138, 82)             # a desperation move that cannot come out now / un coup désespéré pas possible
LEAD_PALE = (92, 118, 160)        # the leader's move while its stocks are not there / le coup du chef, stocks absents
LEAD_NAME = (206, 228, 255)       # its name once it can come out / son nom quand il peut sortir
BESIDE = 252                      # with two players, the width of the desperation moves beside the special moves,
FORWARD = (350, 326, 302, 276)    # and the widths they may take once one can come out / et celles qu'ils peuvent prendre
# beside another player the desperation moves that can come out get bigger still, over the whole height of the panel and
# wider, without a frame of their own (bigger arrows touched it), and the special moves smaller meanwhile;
# ARCADEDMD_FIGHT_BIGDM=0 gives the cards of before back / à deux joueurs les coups désespérés possibles grossissent
# encore, sur toute la hauteur du panneau et plus larges, sans cadre à eux, les coups spéciaux plus petits pendant ce temps
BIG = os.environ.get("ARCADEDMD_FIGHT_BIGDM", "1") != "0"
FORWARD_BIG = (450, 425, 400, 375, 350, 326, 302, 276)


def _lerp(a, b, k):
    return a + (b - a) * k


def _width(slots, pluses, r, sp):
    return slots * (2 * r + sp) + pluses * (r * 1.6 + sp)


def _command(hd, screen, moves, x, y, r, sp, steps, groups, names, lit=0, states=None, held=(), bright=True, pulse=1.0,
             plus=True, seq=False):
    """A command on one line: its arrows, then its buttons. Returns where it ends. plus: False leaves out the + before
    the first buttons, for a move without a motion. seq: the buttons are pressed one after the other, a chevron
    between them, and a number among them is a direction of the stick. / Une commande sur une ligne. plus : False
    retire le + devant les premiers boutons, pour un coup sans geste. seq : les boutons se pressent l'un après l'autre,
    un chevron entre eux, et un nombre parmi eux est une direction du stick."""
    pg = hd.pg
    for j, d in enumerate(steps):
        st = states[j] if states is not None and j < len(states) else ("ok" if j < lit else "dim")
        col = {"ok": GOLD, "miss": MISS}.get(st, HOLD_COL if j in held else (200, 205, 225))
        arrow(hd, screen, x + r, y, r, d, col, alpha=255 if st in ("ok", "miss") else 235 if bright else 150, moves=moves)
        if st == "miss":
            dd = r * 0.75
            pg.draw.line(screen, MISS, (x + r - dd, y - dd), (x + r + dd, y + dd), max(2, hd.S(3)))
            pg.draw.line(screen, MISS, (x + r - dd, y + dd), (x + r + dd, y - dd), max(2, hd.S(3)))
        x += 2 * r + sp
    for gi, group in enumerate(groups):
        if seq and gi:                                            # then / puis
            d, wd = r * 0.42, max(2, hd.S(3))
            pg.draw.lines(screen, CREAM if bright else GREY, False,
                          [(x + r * 0.8 - d * 0.6, y - d), (x + r * 0.8 + d * 0.6, y), (x + r * 0.8 - d * 0.6, y + d)], wd)
            x += r * 1.6 + sp
        elif not seq and (plus or gi):
            hd.put(screen, hd.text("+", "black", max(hd.S(10), int(r * 1.4)), CREAM if bright else GREY, glow=0), x + r * 0.8, y,
                   "center", "middle")
            x += r * 1.6 + sp
        for b in group:
            if b in BTN_COL:
                button(hd, screen, x + r, y, int(r * pulse), b, names, alpha=255 if bright else 150, moves=moves)
                x += 2 * r + sp
            elif seq and isinstance(b, int):                      # a direction among the buttons / une direction parmi eux
                arrow(hd, screen, x + r, y, r, b, (200, 205, 225), alpha=235 if bright else 150, moves=moves)
                x += 2 * r + sp
    return x


def _fit(hd, slots, pluses, room, r, least):
    """The biggest arrows that hold in the room, closer together when they must. / Les plus grosses flèches qui tiennent."""
    sp = hd.S(4)
    while r > least and _width(slots, pluses, r, sp) > room:
        r -= 1
    if _width(slots, pluses, r, sp) > room:
        sp = max(1, hd.S(2))
        while r > hd.S(6) and _width(slots, pluses, r, sp) > room:
            r -= 1
    return r, sp


def _wide(hd, text, size):
    """The width of a name at a size, kept. / La largeur d'un nom à une taille, gardée."""
    key = (text, size)
    w = hd.book_w.get(key)
    if w is None:
        if len(hd.book_w) > 4000:
            hd.book_w.clear()
        l, _, r, _ = hd.font("xbold", size).getbbox(text) if text else (0, 0, 0, 0)
        w = hd.book_w[key] = r - l
    return w


def _name(hd, text, size, room, least):
    """A name that holds in its room: smaller down to the least size a player still reads, then cut short.
    / Un nom qui tient dans sa place : plus petit jusqu'à la plus petite taille lisible, puis coupé."""
    while size > least and _wide(hd, text, size) > room:
        size -= 1
    if _wide(hd, text, size) > room:
        cut = text
        while len(cut) > 3 and _wide(hd, cut.rstrip() + "…", size) > room:
            cut = cut[:-1]
        text = cut.rstrip() + "…"
    return text, size


def _columns(hd, cards, room, height):
    """How the special moves are laid out: in one, two or three columns, the name over its command or, when the cards
    are many and their names long, the name and its command on one line. The layout kept is the one that leaves the
    arrows and the letters the biggest. A column is as wide as its longest card asks, and the room is shared when they
    ask for more than there is. A name is cut short only when keeping it whole would leave arrows too small to read.
    Returns (card height, name on its own line, rows per column, [(column, row, left, width, name, size, radius, gap)]).
    / Comment les coups spéciaux sont posés : sur une, deux ou trois colonnes, le nom au-dessus de sa commande ou, quand
    les cartes sont nombreuses et leurs noms longs, le nom et sa commande sur une ligne. La mise en page gardée est
    celle qui laisse les plus grosses flèches et les plus grosses lettres. Un nom n'est coupé que si le garder entier
    laisserait des flèches trop petites pour être lues."""
    S, n, best = hd.S, len(cards), None
    gap, small = S(4), S(11)
    for stacked in (True, False):
        for cols in (1, 2, 3):
            per = int(math.ceil(n / cols))
            if cols > 1 and per * (cols - 1) >= n:                # a column would stay empty / une colonne resterait vide
                continue
            if stacked:
                ch = min(S(56), height / per)
                nf, r0 = max(S(11), min(S(21), int(ch * 0.38))), min(S(17), int(ch * 0.30))
            else:
                ch = min(S(40), height / per)
                nf, r0 = max(S(11), min(S(20), int(ch * 0.62))), min(S(15), int(ch * 0.42))
            cmd = [_width(slots, len(groups), r0, gap) for _, _, groups, slots, _ in cards]
            name = [_wide(hd, title, nf) for *_, title in cards]
            ask = [max(w, c) if stacked else w + S(10) + c for w, c in zip(name, cmd)]
            need = [max(ask[c * per:(c + 1) * per]) + S(18) for c in range(cols)]
            wide = [w * room / sum(need) for w in need] if sum(need) > room else [w + (room - sum(need)) / cols for w in need]
            # stacked, each card fits its own arrows; on one line the arrows are the same for all, the size that scores best
            for r1 in ((r0,) if stacked else range(r0, S(8), -1)):
                out, lost, cuts, holds = [], 0, 0, True
                for i, (_, _, groups, slots, title) in enumerate(cards):
                    c, k = divmod(i, per)
                    cw = int(wide[c])
                    if stacked:
                        r, sp = _fit(hd, slots, len(groups), cw - S(16), r0, S(8))
                        left = cw - S(16)
                        holds = holds and _width(slots, len(groups), r, sp) <= left
                    else:
                        r, sp = r1, gap
                        left = cw - S(16) - S(10) - _width(slots, len(groups), r, sp)
                    text, size = _name(hd, title, nf, max(1, left), S(12))
                    if text != title:
                        cuts += 1
                        lost += len(title) - len(text) + 1
                        holds = holds and len(text) >= min(len(title), 13) and _wide(hd, text, size) <= left
                    out.append((c, k, sum(wide[:c]), cw, text, size, r, sp))
                rmin = min(o[6] for o in out)
                score = 1.5 * rmin + min(o[5] for o in out) - 4 * max(0, small - rmin) - (1.5 + 0.25 * lost if cuts else 0)
                if not holds:                                     # something would leave its card / sortirait de sa carte
                    score -= 100
                if best is None or score > best[0] + 0.01:
                    best = (score, ch, stacked, per, out)
    return best[1:]


def _deck(rows, mirrored):
    """A card for each special move: (row, steps, groups of buttons, arrows and buttons to draw, name).
    / Une carte par coup spécial."""
    cards = []
    for row in rows:
        steps = steps_of(row)
        if mirrored:
            steps = [MIRROR[d] for d in steps]
        groups = _buttons(row.get("btn", ""))
        cards.append((row, steps, groups, len(steps) + sum(len(g) for g in groups), str(row.get("name", ""))))
    return cards


def _layout(hd, cards, room, height):
    """_columns, kept for the fighter and the room. / _columns, gardé pour le combattant et la place."""
    key = (tuple(c[4] for c in cards), tuple(c[3] for c in cards), int(room), int(height))
    lay = hd.book_lay.get(key)
    if lay is None:
        if len(hd.book_lay) > 400:
            hd.book_lay.clear()
        lay = hd.book_lay[key] = _columns(hd, cards, int(room), height)
    return lay


def forward_width(hd, cards, span, height):
    """With two players, how wide the desperation moves get when they come forward: as wide as they can while the
    special moves beside them keep arrows a player reads. A fighter with many moves keeps them as they are, and his
    desperation moves only light up. span: the panel less its margins.
    / À deux joueurs, la largeur des coups désespérés quand ils passent devant : aussi larges que possible tant que
    les coups spéciaux à côté gardent des flèches lisibles. Un combattant aux coups nombreux les garde tels quels, et
    ses coups désespérés ne font que s'allumer."""
    S = hd.S
    widths = FORWARD_BIG if BIG else FORWARD
    if not cards:
        return S(widths[0])
    base = _layout(hd, cards, span - S(BESIDE), height)[3]
    least = min(S(11), min(p[6] for p in base))
    cut = sum(1 for c, p in zip(cards, base) if p[4] != c[4])
    for wd in widths:
        lay = _layout(hd, cards, span - S(wd), height)[3]
        if wd > FORWARD[0]:                                       # the trial, wider still: the special moves a little
            # smaller, no smaller than a player reads at a glance, and no name cut that was whole / l'essai, plus large
            # encore : les coups spéciaux un peu plus petits, pas plus que ce qui se lit d'un coup d'œil, aucun nom coupé
            if (min(p[6] for p in lay) < min(S(10), least) or min(p[5] for p in lay) < min(S(13), min(p[5] for p in base))
                    or sum(1 for c, p in zip(cards, lay) if p[4] != c[4]) > cut):
                continue
            return S(wd)
        if min(p[6] for p in lay) >= least:
            return S(wd)
    return S(BESIDE)


def _card_size(hd, n, room, tall, k):
    """The cards of n desperation moves, k of the way forward: (the height of a card, the size of its name, its biggest
    arrows, how far down the card its name sits, how far its command). room: the height they have beside the special
    moves; tall: the one their rows may take once forward (the trial), where a name keeps clear of its arrows and the
    arrows of the row under them.
    / Les cartes de n coups désespérés, à k du chemin vers l'avant. room : la hauteur à côté des coups spéciaux ;
    tall : celle que leurs lignes peuvent prendre une fois devant (l'essai), où un nom reste à l'écart de ses flèches
    et les flèches de la ligne du dessous."""
    S = hd.S
    small, tight = min(S(62), room / n), n >= 4
    if not BIG:
        nf = int(_lerp(S(15), S(19), k))                          # the leader's moves under the others: smaller, so
        if tight:                                                 # that a name stays clear of its command / plus petit
            nf = min(nf, int(small * 0.34))
        return (small, nf, min(int(_lerp(S(11), S(17), k)), int(small * (0.23 if tight else 0.27))), small * 0.28,
                small * (0.72 if tight else 0.70))
    nf0 = min(S(15), int(small * 0.34)) if tight else S(15)
    r0 = min(S(11), int(small * (0.23 if tight else 0.27)))
    ch1 = min(S(84), tall / n)
    nf1 = max(S(12), min(S(22) if n <= 2 else S(18) if n == 3 else S(15), int(ch1 * 0.29)))
    r1 = min(S(20), int((ch1 - nf1 - S(8)) / 2))
    yn1, yc1 = S(1) + nf1 / 2, nf1 + S(2) + (ch1 - nf1 - S(2) - S(5)) / 2
    return (_lerp(small, ch1, k), int(_lerp(nf0, nf1, k)), int(_lerp(r0, r1, k)), _lerp(small * 0.28, yn1, k),
            _lerp(small * (0.72 if tight else 0.70), yc1, k))


def _cards_need(hd, moves, lines, room, tall):
    """The width the cards of these desperation moves ask once forward: no wider, the special moves keep the rest.
    / La largeur que demandent les cartes une fois devant : pas plus, les coups spéciaux gardent le reste."""
    S = hd.S
    _, nf, r, _, _ = _card_size(hd, len(lines), room, tall, 1.0)
    need = S(BESIDE)
    for nm, steps, _, _, _, groups, _, lead in lines:
        pill = _pill_w(hd, moves.leader_need, S(13)) + S(12) if lead else 0
        need = max(need, _width(len(steps) + sum(len(g) for g in groups), len(groups), r, S(4)) + S(22),
                   min(S(360), _wide(hd, nm, nf) + pill) + S(22))
    return int(need)


def _specials(hd, screen, moves, sd, cards, lay, names, xa, top, bottom, now):
    """The special moves, a card each. / Les coups spéciaux, une carte chacun."""
    S = hd.S
    ch, stacked, per, places = lay
    top += max(0, (bottom - top - per * ch) / 2)                  # fewer rows than the room: in its middle / au milieu
    for (row, steps, groups, slots, _), (c, k, left, cw, title, size, r, sp) in zip(cards, places):
        x, y = xa + left + S(6), top + k * ch
        held = set(row.get("hold") or [])
        lit = 0 if held or len(steps) < 2 else progress(steps, sd.dirs, now)
        ready = lit >= len(steps) > 1
        pulse = 1.0 + 0.12 * math.sin(now * 16) if ready else 1.0
        name = hd.text(title, "xbold", size, GOLD if lit >= 2 else CREAM, glow=0)
        if not stacked:                                           # the name, then its command at the end of the line
            hd.put(screen, name, x, y + ch * 0.5, "left", "middle")
            _command(hd, screen, moves, xa + left + cw - S(10) - _width(slots, len(groups), r, sp), y + ch * 0.5, r, sp, steps,
                     groups, names, lit=lit, held=held, pulse=pulse)
            continue
        hd.put(screen, name, x, y + ch * 0.24, "left", "middle")
        end = _command(hd, screen, moves, x, y + ch * 0.70, r, sp, steps, groups, names, lit=lit, held=held, pulse=pulse)
        when = WHEN.get(row.get("when"))
        if when:                                                  # in the air, close: after its buttons / après ses boutons
            wt = hd.text(tr(*when), "xbold", max(S(9), int(size * 0.66)), GREY, glow=0)
            if end + S(8) + wt["w"] <= xa + left + cw - S(4):
                hd.put(screen, wt, end + S(8), y + ch * 0.70, "left", "middle")


def _states(moves, side, rows, avail, now, holds=()):
    out = []
    for k, (nm, cmd, btn) in enumerate(rows):
        states, tag, tcol, mir = moves.row_states(side, k, len(cmd), now)
        if not avail:                                             # none can come out now: nothing lit / rien d'allumé
            states, tag = ["dim"] * len(cmd), None
        steps = [MIRROR[c] for c in cmd] if mir else list(cmd)
        if "+" in btn or "/" in btn:                              # B+C: both at once, a + between them / les deux ensemble
            groups = [g for g in ([b for b in grp if b in BTN_COL] for grp in _buttons(btn)) if g]
        else:
            groups = [[b for b in CLASS.get(btn, btn) if b in BTN_COL]]
        out.append((nm, steps, states, tag, tcol, groups, holds[k] if k < len(holds) else (), None))
    return out


def _leader_lines(moves, side, rows, lead, ready, now):
    """The leader's moves as lines after the desperation moves, each with its own state: lit once its stocks are
    there. / Les coups du chef, des lignes après les coups désespérés, chacune avec son état."""
    out = []
    for j, (nm, cmd, btn, when) in enumerate(lead):
        states, tag, tcol, mir = moves.row_states(side, len(rows) + j, len(cmd), now)
        if tag == LEADER_KEY:                                     # in the words of the language / dans les mots de la langue
            tag = leader_words()[2]
        if not ready and tag is None:
            states = ["dim"] * len(cmd)
        steps = [MIRROR[c] for c in cmd] if mir else list(cmd)
        seq = "," in btn                                          # A,C,B,D: one press after the other, a digit there a
        if seq:                                                   # direction / l'un après l'autre, un chiffre une direction
            keys = [t.strip() for t in btn.split(",")]
            groups = [[(MIRROR[int(t)] if mir else int(t)) if t.isdigit() else t]
                      for t in keys if t in BTN_COL or (len(t) == 1 and t in "12346789")]
        else:
            groups = [g for g in ([b for b in grp if b in BTN_COL] for grp in _buttons(btn)) if g]
        out.append((nm, steps, states, tag, tcol, groups, (), {"ready": ready or tag is not None, "when": when, "seq": seq}))
    return out


def _pill_w(hd, need, size, word=True):
    """The width of the pill of a leader's move. / La largeur de la pastille d'un coup de chef."""
    S = hd.S
    w = hd.text(leader_words()[0], "black", size, LEADER, glow=0)["w"] if word else -S(4)
    return int(w + S(16) + need * (max(4, int(size * 0.62)) + S(4)))


def _pill(hd, screen, moves, x, y, ready, need, size, word=True):
    """LEADER and a square for each stock the move takes, blue once they are there. Returns its width. word: False
    leaves the squares alone, beside a name that takes the line.
    / LEADER et un carré par stock que le coup prend, bleu quand ils sont là. Renvoie sa largeur. word : False ne
    garde que les carrés, à côté d'un nom qui prend la ligne."""
    S = hd.S
    col = LEADER if ready else LEAD_PALE
    t = hd.text(leader_words()[0], "black", size, (10, 14, 28) if ready else col, glow=0) if word else {"w": -S(4)}
    q = max(4, int(size * 0.62))
    w, h = int(t["w"] + S(16) + need * (q + S(4))), int(size * 1.5)
    fill = (*col, 255) if ready else (10, 14, 28, 200)
    screen.blit(_plate(moves, hd, w, h, col, h // 2, fill=fill), (int(x), int(y - h / 2)))
    if word:
        hd.put(screen, t, x + S(8), y, "left", "middle")
    for i in range(need):
        qx = int(x + S(12) + t["w"] + i * (q + S(4)))
        rect = (qx, int(y - q / 2), q, q)
        if ready:
            hd.pg.draw.rect(screen, (10, 14, 28), rect)
        else:
            hd.pg.draw.rect(screen, col, rect, max(1, S(2)))
    return w


def _cards(hd, screen, moves, lines, avail, maxed, names, xa, xb, top, bottom, now, k, grow=None):
    """The desperation moves beside the special moves, each a card. grow: (top, bottom) they reach once forward (the
    trial). / Les coups désespérés à côté, chacun une carte. grow : (haut, bas) qu'ils atteignent une fois devant."""
    S, n = hd.S, len(lines)
    tall = grow[1] - grow[0] if grow else bottom - top
    ch, nf, rmax, yn, yc = _card_size(hd, n, bottom - top, tall, k)
    if grow:                                                      # the trial: forward they are bigger and have no frame,
        full = min(S(84), tall / n)                               # in the middle of the height when they are few
        top = _lerp(top, grow[0] + max(0, (tall - n * full) / 2), k)   # / plus gros et sans cadre, au milieu quand peu
    for i, (nm, steps, states, tag, tcol, groups, held, lead) in enumerate(lines):
        x, y = xa + S(8), top + i * ch
        lit = tag is not None or any(st == "ok" for st in states)
        can = lead["ready"] if lead else avail                    # the leader's move has its own stocks to wait for
        if can and not grow:                                      # one can come out: the card comes forward / passe devant
            beat = 0.5 + 0.5 * math.sin(now * 5.0 + i)
            plate = _plate(moves, hd, int(xb - xa), int(ch - S(4)), LEADER if lead else GOLD, S(10),
                           fill=(120, 178, 255, 30) if lead else (255, 214, 120, 26))
            plate.set_alpha(int(150 + 90 * beat * (1.0 if lead else k)))
            screen.blit(plate, (int(xa), int(y + S(2))))
        if lead:
            col = (LEADER if lit else LEAD_NAME) if can else LEAD_PALE
        else:                                                     # without a frame, gold says it can come out
            col = (GOLD if maxed or lit or grow else CREAM) if avail else PALE
        pill = _pill_w(hd, moves.leader_need, S(13)) + S(12) if lead and not tag else 0
        troom = S(18) if not tag else S(70)                       # the word at the end of a leader's row is a longer one
        if tag and lead:                                          # / le mot au bout de la ligne d'un chef est plus long
            troom = max(troom, int(hd.text(tag, "black", S(18), tcol, glow=0.4)["w"]) + S(24))
        full, word = nm, True
        nm, size = _name(hd, full, nf, int(xb - xa) - troom - pill, S(12))
        if pill and nm != full:                                   # a long name: the pill keeps its squares and drops its
            word, pill = False, _pill_w(hd, moves.leader_need, S(13), word=False) + S(12)   # word / garde ses carrés seuls
            nm, size = _name(hd, full, nf, int(xb - xa) - S(18) - pill, S(12))
        w = hd.put(screen, hd.text(nm, "xbold", size, col, glow=0.3 if can else 0), x, y + yn, "left", "middle")
        if tag:
            hd.put(screen, hd.text(tag, "black", S(18), tcol, glow=0.4), x + w + S(10), y + yn, "left", "middle")
        elif lead:
            _pill(hd, screen, moves, x + w + S(10), y + yn, can, moves.leader_need, S(13), word=word)
        slots = len(steps) + sum(len(g) for g in groups)
        r, sp = _fit(hd, slots, len(groups), xb - xa - S(18), rmax, S(7))
        xe = _command(hd, screen, moves, x, y + yc, r, sp, steps, groups, names, states=states,
                      held=held, bright=can, plus=bool(steps), seq=bool(lead and lead.get("seq")))
        when = WHEN.get(lead.get("when")) if lead else None
        if when:                                                  # where he must be, as for a special move / où il doit être
            t = hd.text(tr(*when), "black", S(11), GREY, glow=0)
            if xe + S(6) + t["w"] <= xb - S(6):
                hd.put(screen, t, xe + S(6), y + yc, "left", "middle")


def _plate_dm(hd, screen, moves, lines, avail, maxed, names, who, color, x0, x1, y0, y1, now, k):
    """A player alone: his desperation moves on the side nobody plays, bigger when one can come out.
    / Un joueur seul : ses coups désespérés du côté sans joueur, plus gros quand l'un d'eux peut sortir."""
    S, n = hd.S, len(lines)
    edge = GOLD if avail else (120, 90, 40)
    screen.blit(_plate(moves, hd, int(x1 - x0), int(y1 - y0), edge, S(18)), (int(x0), int(y0)))
    word = (tr(f"COUP DÉSESPÉRÉ DE {who}", f"DESPERATION MOVE OF {who}") if n == 1
            else tr(f"COUPS DÉSESPÉRÉS DE {who}", f"DESPERATION MOVES OF {who}"))
    t = hd.text(word, "black", S(18), (10, 14, 28), glow=0)
    bw, bh = int(t["w"] + S(22)), S(26)
    screen.blit(_plate(moves, hd, bw, bh, color, bh // 2, fill=(*color, 255)), (int(x0 + S(14)), int(y0 - bh / 2)))
    hd.put(screen, t, x0 + S(14) + bw / 2, y0, "center", "middle")
    top, bottom = y0 + S(18), y1 - S(6)
    ch = (bottom - top) / n
    nf = int(_lerp(S(16), S(30), k))
    # the names take the room of the longest, no more, so a long command keeps big arrows
    # les noms prennent la place du plus long, pas plus, pour qu'une longue commande garde de grosses flèches
    nroom = min(S(280), max(_wide(hd, nm, nf) for nm, *_ in lines) + S(4))
    tagw, fits = S(86), []
    if any(ln[7] for ln in lines):                                # a leader's pill, or the word that takes its place
        tagw = max(S(104), _pill_w(hd, moves.leader_need, S(15)) + S(14),
                   int(hd.text(leader_words()[2], "black", S(24), LEADER, glow=0.4)["w"]) + S(14))
    for nm, steps, states, tag, tcol, groups, _, _ in lines:
        slots = len(steps) + sum(len(g) for g in groups)
        r, sp = _fit(hd, slots, len(groups), x1 - x0 - nroom - S(44) - tagw, min(int(_lerp(S(11), S(20), k)), int(ch * 0.42)), S(8))
        fits.append((r, sp, _width(slots, len(groups), r, sp)))
    xn = x0 + S(16) + nroom + max(0, (x1 - x0 - S(44) - nroom - tagw - max(f[2] for f in fits)) / 2)   # in the middle of the plate
    for i, (nm, steps, states, tag, tcol, groups, held, lead) in enumerate(lines):
        y = top + (i + 0.5) * ch
        lit = tag is not None or any(st == "ok" for st in states)
        can = lead["ready"] if lead else avail                    # the leader's move has its own stocks to wait for
        if lead:
            col = (LEADER if lit else LEAD_NAME) if can else LEAD_PALE
        else:
            col = (GOLD if maxed or lit else CREAM) if avail else PALE
        nm, size = _name(hd, nm, nf if can or not lead else int(_lerp(S(16), S(30), 0.0)), nroom, S(12))
        hd.put(screen, hd.text(nm, "xbold", size, col, glow=0.35 if can else 0), xn, y, "right", "middle")
        r, sp, _ = fits[i]
        x = _command(hd, screen, moves, xn + S(12), y, r, sp, steps, groups, names, states=states, held=held, bright=can,
                     plus=bool(steps), seq=bool(lead and lead.get("seq")))
        if tag:
            hd.put(screen, hd.text(tag, "black", S(24), tcol, glow=0.4), x + S(8), y, "left", "middle")
        elif lead:
            pw = _pill(hd, screen, moves, x + S(10), y, can, moves.leader_need, S(15))
            when = WHEN.get(lead.get("when"))
            if when:                                              # where he must be, as for a special move / où il doit être
                t = hd.text(tr(*when), "black", S(13), GREY if can else LEAD_PALE, glow=0)
                if x + S(18) + pw + t["w"] <= x1 - S(10):
                    hd.put(screen, t, x + S(18) + pw, y, "left", "middle")


def draw_book(hd, header, screen, moves, side, vals, game, name, x0, x1, y0, y1, now, lost, health, free=None, color=CREAM):
    """The panel of a player with every move of his fighter. header: the marquee as draw_panel must see it to draw
    the badge, the gauge and the inputs alone, on the top edge. free: (x0, x1, y0, y1) the room on the side nobody
    plays, or None with two players. / Le panneau d'un joueur avec tous les coups de son combattant."""
    S = hd.S
    book = {"h": y1 - y0}
    header.book = book
    draw_panel(header, screen, moves, side, vals, game, name, x0, x1, y0, now, lost, health)
    if "rows" not in book:                                        # no move known for this fighter: the panel as it was
        return
    rows, avail, maxed, names, sd = book["rows"], book["avail"], book["maxed"], book["names"], book["sd"]
    ease = hd.book_k.setdefault(side, [0.0, now])                 # the desperation moves come forward in a third of a second
    ease[0] += ((1.0 if avail else 0.0) - ease[0]) * min(1.0, max(0.0, now - ease[1]) * 9.0)
    ease[1] = now
    k = ease[0]
    lines = _states(moves, side, rows, avail, now, moves.holds(game, name))
    lead = moves.leader_lines(side, vals, game, name)             # trial: the move of the team's leader / le coup du chef
    if lead:
        lines += _leader_lines(moves, side, rows, lead, moves.leader_ready(side, vals), now)
    mirrored = moves.mirror(side)
    cards = _deck(fighter_rows(game, name)[0], mirrored)
    # as much room under the last card as between the badge and the first: the cards of the desperation moves ran down
    # to the frame of the panel / autant de place sous la dernière carte qu'entre la pastille et la première : les
    # cartes des coups désespérés descendaient jusqu'au cadre du panneau
    top, bottom = y0 + S(21), y1 - S(11)
    if free is None:
        span = x1 - x0 - S(24)
        wide = forward_width(hd, cards, span, bottom - top)
        grow = None
        if BIG:                                                   # forward they take the height of the panel, up to its
            allowed = wide                                        # top edge where the gauge leaves it free, and no more
            for up in (y0 + S(9), top):                           # width than their cards ask / toute la hauteur du
                grow = (up, y1 - S(10))                           # panneau, jusqu'à son bord là où la jauge le laisse libre
                wide = max(S(BESIDE), min(allowed, _cards_need(hd, moves, lines, bottom - top, grow[1] - grow[0])))
                if up == top or x1 - S(8) - wide >= book.get("edge_end", x1) + S(8):
                    break
        wd = _lerp(S(BESIDE), wide, k)
        _cards(hd, screen, moves, lines, avail, maxed, names, x1 - S(8) - wd, x1 - S(8), top, bottom, now, k, grow)
        if cards:                                                 # laid out for where the desperation moves are going
            room = span - (wide if k > 0.02 else S(BESIDE))
            _specials(hd, screen, moves, sd, cards, _layout(hd, cards, room, bottom - top), names, x0 + S(8), top, bottom, now)
    else:
        if cards:
            _specials(hd, screen, moves, sd, cards, _layout(hd, cards, x1 - x0 - S(16), bottom - top), names, x0 + S(8), top,
                      bottom, now)
        _plate_dm(hd, screen, moves, lines, avail, maxed, names, str(name).upper(), color, free[0], free[1], free[2], free[3], now, k)
