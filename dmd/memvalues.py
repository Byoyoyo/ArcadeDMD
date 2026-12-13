"""Decodes RAM values (score, lives...) from raw bytes, the same way as the MAME plugin.
Definitions come from games/*.json, section memory.values; also computes "derived" values.

Décodage des valeurs RAM (score, vies...) à partir d'octets, comme le plugin MAME.

Les définitions sont celles de games/*.json, rubrique memory.values :
  {"addr": "0x100377", "type": "u8"}
  {"addr": "0xFFFE26", "type": "be", "bytes": 4, "mult": 10}
Types : u8, u16, u32, s8, s16, s32, be, le, bcd, bcd_le, digits, digits_le (s32 : un nombre signé de 32 bits, la vie du boss de
DoDonPachi qui passe sous zéro quand il tombe / a signed 32-bit number, DoDonPachi's boss life going below zero as it falls).
"zero_from": a raw value from which the value reads its "min" (a health bar gone below zero, 0xFF in a byte).
"valid": [lo, hi], the values the game can really have: another one is not read (RAM not set yet while the game boots,
Metal Slug's mission 183 before mission 1), the value keeps the last one read. / les valeurs possibles, une autre n'est pas lue.
"""


def parse_addr(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, str):
        s = v.strip()
        neg = s.startswith("-")                  # a negative offset from a pointer ("-0x11": 17 bytes before where it
        if neg:                                  # points, Puzzle Bobble 2's bubble colour) / un décalage négatif
            s = s[1:].strip()
        if s.startswith(("0x", "0X")):
            s = s[2:]
        elif s.startswith("$"):
            s = s[1:]
        if not s:
            return None
        try:
            return -int(s, 16) if neg else int(s, 16)
        except ValueError:
            return None
    return None


def value_size(d):
    t = (d.get("type") or "u8").lower()
    n = d.get("bytes")
    if t == "u16s":                               # several 16-bit words, "count" of them "stride" bytes apart (1.33)
        cnt, st = d.get("count"), d.get("stride")  # / plusieurs mots de 16 bits, "count" espacés de "stride" octets
        cnt = cnt if isinstance(cnt, int) and cnt > 0 else 1
        st = st if isinstance(st, int) and st >= 2 else 2
        return (cnt - 1) * st + 2
    if isinstance(n, int) and n > 0:
        return n
    if "32" in t:
        return 4
    if "16" in t:
        return 2
    return 1


OBJECT_MARK = "__object"      # the value that reads the mark of the object again, with its values / relit sa marque


def object_specs(game):
    """A game that keeps values in objects it places anew at each match, anywhere in a table of slots (The King of
    Fighters 2003: the object of its bars, named GAUGE, and one for each fighter, named FIGHTER): "objects" in "memory"
    names each one and gives its mark ("bytes" in hex, "at" that offset in the object, and "head", the bytes it starts
    with, when other objects carry the same mark) and the slots to look at ("from", "to", "step"). Where several
    objects carry the mark, "where" tells the one meant: a list of {"off", "mask", "eq"}, the byte at that offset of
    the object, under that mask, equal to a number or to a value read elsewhere, named; the object is then the only
    slot that fits, and unknown while none or several do. Its values carry "object", that name, and "off", their offset
    in it, and no "addr". {name: spec}, empty for the other games.
    / Un jeu qui range des valeurs dans des objets qu'il replace à chaque match, n'importe où dans une table de cases :
    "objects" nomme chacun, donne sa marque et les cases à regarder. Quand plusieurs objets portent la marque, "where"
    dit lequel : des octets de l'objet égaux à un nombre ou à une valeur lue ailleurs ; l'objet est alors la seule
    case qui convient, inconnu tant qu'aucune ou plusieurs conviennent."""
    mem = game.get("memory") if isinstance(game, dict) else None
    objs = mem.get("objects") if isinstance(mem, dict) else None
    out = {}
    for name, o in (objs.items() if isinstance(objs, dict) else ()):
        if not isinstance(o, dict):
            continue
        try:
            sig = bytes.fromhex(str(o.get("bytes") or ""))
            head = bytes.fromhex(str(o.get("head") or ""))
        except ValueError:
            continue
        at, lo, hi, step = (parse_addr(o.get(k)) for k in ("at", "from", "to", "step"))
        if len(sig) < 4 or None in (at, lo, hi, step) or step <= 0 or hi <= lo:
            continue
        where, good = [], isinstance(o.get("where", []), list)
        for c in (o.get("where") or []) if good else ():
            off = parse_addr(c.get("off")) if isinstance(c, dict) else None
            mask, eq = (c.get("mask", 0xFF), c.get("eq")) if isinstance(c, dict) else (None, None)
            if (off is None or isinstance(mask, bool) or not isinstance(mask, int) or isinstance(eq, bool)
                    or not isinstance(eq, (int, str))):
                good = False
                break
            where.append((off, mask, eq))
        if good:
            out[name] = {"name": name, "bytes": sig, "at": at, "from": lo, "to": hi, "step": step, "head": head,
                         "where": where}
    return out


def find_object(spec, mem, base, values=None):
    """Where the object is, in a copy of the memory that starts at base, or None: the first slot that carries its
    mark, or with "where" the only one that fits, the values read elsewhere given by name.
    / Où est l'objet, ou None : la première case qui porte sa marque, ou avec "where" la seule qui convient."""
    n, head, where = len(spec["bytes"]), spec.get("head") or b"", spec.get("where") or ()
    hits = []
    for a in range(spec["from"], spec["to"], spec["step"]):
        i = a + spec["at"] - base
        if not (i >= 0 and i + n <= len(mem) and bytes(mem[i:i + n]) == spec["bytes"]
                and bytes(mem[a - base:a - base + len(head)]) == head):
            continue
        if not where:
            return a
        for off, mask, eq in where:
            want = (values or {}).get(eq) if isinstance(eq, str) else eq
            j = a + off - base
            if (isinstance(want, bool) or not isinstance(want, (int, float)) or not 0 <= j < len(mem)
                    or (int(mem[j]) & mask) != want):
                break
        else:
            hits.append(a)
    return hits[0] if len(hits) == 1 else None


def object_mark(spec):
    """The name of the value that reads the mark of this object again. / Le nom de la valeur qui relit sa marque."""
    return OBJECT_MARK + ":" + spec["name"]


def placed(values, spec, where):
    """The values of the object as plain values once it is found at "where", and one more that reads the first four
    bytes of its mark again: the object gone, they are no longer read. / Les valeurs de l'objet une fois trouvé, plus
    celle qui relit sa marque."""
    out = {}
    for name, d in values.items():
        off = parse_addr(d.get("off")) if isinstance(d, dict) and d.get("object") == spec["name"] else None
        if off is not None:
            e = {k: v for k, v in d.items() if k not in ("object", "off")}
            e["addr"] = "0x%X" % (where + off)
            out[name] = e
    out[object_mark(spec)] = {"addr": "0x%X" % (where + spec["at"]), "type": "u32"}
    return out


def mark_ok(spec, v):
    """The mark read again is still the object's. / La marque relue est toujours celle de l'objet."""
    return v == int.from_bytes(spec["bytes"][:4], "big")


def value_span(d):
    """(premier, dernier) octet à lire d'office pour une valeur : son pointeur pour une valeur "ptr", sinon elle-même."""
    p = parse_addr(d.get("ptr"))
    if p is not None:
        return p, p + 3
    a = parse_addr(d.get("addr"))
    if a is None:
        return None
    return a, a + value_size(d) - 1


def target(d, getb, big_endian=True):
    """Adresse de la valeur. Avec "ptr", l'objet bouge en mémoire (Samurai Shodown...) : adresse lue à "ptr"
    (32 bits), plus "addr" qui est alors le décalage dans l'objet. "ptr_range" écarte un pointeur pas encore prêt."""
    off = parse_addr(d.get("addr"))
    if off is None:
        return None
    p = parse_addr(d.get("ptr"))
    if p is None:
        return off
    raw = [getb(p + i) for i in range(4)]
    if any(b is None for b in raw):
        return None
    base = int.from_bytes(bytes(raw), "big" if big_endian else "little") & 0xFFFFFF
    rng = d.get("ptr_range")
    if isinstance(rng, list) and len(rng) == 2:
        lo, hi = parse_addr(rng[0]), parse_addr(rng[1])
        if lo is not None and hi is not None and not lo <= base <= hi:
            return None
    return base + off


def decode(d, getb, big_endian=True):
    """Valeur décodée, getb(adresse) renvoyant un octet (ou None si illisible)."""
    addr = target(d, getb, big_endian)
    if addr is None:
        return None
    t = (d.get("type") or "u8").lower()
    n = value_size(d)
    raw = [getb(addr + i) for i in range(n)]
    if any(b is None for b in raw):
        return None
    if t in ("u16", "u32", "s16", "s32"):
        v = int.from_bytes(bytes(raw), "big" if big_endian else "little")
        if t == "s16" and v >= 0x8000:
            v -= 0x10000
        elif t == "s32" and v >= 0x80000000:
            v -= 0x100000000
    elif t == "u8":
        v = raw[0]
    elif t == "s8":
        v = raw[0] - 0x100 if raw[0] >= 0x80 else raw[0]
    elif t == "hex":                              # a probe: the bytes as they are, to find a value in a capture (1.33)
        return "".join(f"{b:02x}" for b in raw)   # / une sonde : les octets tels quels, pour trouver une valeur
    elif t == "u16s":                             # the lives of a whole array of enemies, one word each (Metal Slug 4)
        cnt, st = d.get("count"), d.get("stride")  # / les vies de toute une table d'ennemis, un mot chacune
        cnt = cnt if isinstance(cnt, int) and cnt > 0 else 1
        st = st if isinstance(st, int) and st >= 2 else 2
        order = "big" if big_endian else "little"
        return [int.from_bytes(bytes(raw[k * st:k * st + 2]), order) for k in range(cnt)]
    elif t in ("be", "le"):
        v = int.from_bytes(bytes(raw), "big" if t == "be" else "little")
    elif t in ("bcd", "bcd_le"):
        seq = raw if t == "bcd" else raw[::-1]
        v = 0
        for b in seq:
            hi, lo = b >> 4, b & 15
            v = v * 100 + (hi if hi <= 9 else 0) * 10 + (lo if lo <= 9 else 0)
    elif t in ("digits", "digits_le"):
        off = parse_addr(d.get("digit_offset")) or 0
        seq = raw if t == "digits" else raw[::-1]
        v = 0
        for b in seq:
            dg = b - off
            v = v * 10 + (dg if 0 <= dg <= 9 else 0)
    else:
        return None
    mask = parse_addr(d.get("mask"))
    if mask is not None:
        v &= mask
    shift = d.get("shift")
    if isinstance(shift, int) and shift > 0:
        v >>= shift
    zero = parse_addr(d.get("zero_from"))
    if zero is not None and v >= zero:
        # a bar gone below zero (K.O. in Street Fighter II) reads 0xFF..., far above full: empty, not full
        # une barre passée sous zéro (K.O.) se lit 0xFF..., bien au-dessus du plein : vide, pas pleine
        return d.get("min", 0)
    mult = d.get("mult", 1)
    add = d.get("add", 0)
    v = v * mult + add
    digits = d.get("round")
    if isinstance(digits, int) and not isinstance(digits, bool):
        v = round(v, digits)                    # a percentage of a full bar / un pourcentage de barre pleine
    ok = d.get("valid")
    if isinstance(ok, list) and len(ok) == 2:   # a value the game cannot have: not read / une valeur impossible : pas lue
        vlo, vhi = ok
        if (isinstance(vlo, (int, float)) and v < vlo) or (isinstance(vhi, (int, float)) and v > vhi):
            return None
    lo, hi = d.get("min"), d.get("max")
    if isinstance(lo, (int, float)) and v < lo:
        v = lo
    if isinstance(hi, (int, float)) and v > hi:
        v = hi
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return v


def game_values(game, system="", parent=""):
    """Adresses d'un jeu : celles du fichier, plus celles propres au romset dans un modèle ("per_game")."""
    g = game or {}
    vals = dict(((g.get("memory") or {}).get("values")) or {})
    pg = g.get("per_game")
    if isinstance(pg, dict):
        co = g.get("clone_of") if isinstance(g.get("clone_of"), dict) else {}
        extra = pg.get(system or "") or pg.get(co.get(system or "", "")) or pg.get(parent or "")
        if isinstance(extra, dict):
            vals.update(extra)
    return vals


# --------------------------------------------------------------------------
# valeurs calculées à partir d'autres ("derived" dans games/*.json)
# --------------------------------------------------------------------------
# Exemple, le personnage en train de se battre dans King of Fighters '98 :
#   "p1_char": {"pick": ["_p1_ch0", "_p1_ch1", "_p1_ch2"],
#               "at": {"pick": ["_p1_ord0", "_p1_ord1", "_p1_ord2"], "at": "_p1_lost"},
#               "names": {"0": "KYO", "10": "RALF", ...}}
# pick : l'élément de la liste désigné par "at" (un nom de valeur, un nombre ou un autre calcul)
# find : la position dans la liste de la valeur égale à "eq"
# sum : les nombres ajoutés (le score de DoDonPachi, ses dizaines et le nombre de continues en dernier chiffre)
# names : nombre lu -> texte affiché (sans correspondance, la valeur reste vide)
#         {"en": [...], "fr": [...]} : les noms dans chaque langue (club de golf, terrain, arme...)

# what each "rise" expression has seen, by the expression itself / ce que chaque expression "rise" a vu
_SEEN = {}


def forget_seen():
    """A new game: the "rise" expressions start again from nothing. / Une nouvelle partie : tout est oublié."""
    _SEEN.clear()


def _resolve(expr, values, depth=0):
    if depth > 8:
        return None
    if isinstance(expr, bool):
        return None
    if isinstance(expr, (int, float)):
        return expr
    if isinstance(expr, str):
        return values.get(expr)
    if not isinstance(expr, dict):
        return None
    if "value" in expr:                       # une valeur lue telle quelle (le plus souvent avec "names")
        return _resolve(expr.get("value"), values, depth + 1)
    if "sum" in expr:                         # several numbers added (DoDonPachi: its score, then the continues as last digit)
        parts = [_resolve(x, values, depth + 1) for x in expr.get("sum") or []]   # des nombres ajoutés
        if not parts or any(isinstance(p, bool) or not isinstance(p, (int, float)) for p in parts):
            return None
        total = sum(parts)
        return int(total) if isinstance(total, float) and total.is_integer() else total
    if "pick" in expr:
        lst = expr.get("pick")
        idx = _resolve(expr.get("at"), values, depth + 1)
        if not isinstance(lst, list) or isinstance(idx, bool) or not isinstance(idx, int) or not 0 <= idx < len(lst):
            return None
        return _resolve(lst[idx], values, depth + 1)
    if "join" in expr:                        # several values together, "a,b" (a character given by a row and a column)
        parts = [_resolve(x, values, depth + 1) for x in expr.get("join") or []]
        if not parts or any(p is None or isinstance(p, bool) for p in parts):
            return None
        return ",".join(str(int(p)) if isinstance(p, float) and p.is_integer() else str(p) for p in parts)
    if "team" in expr:
        # a team of fighters who take turns (Marvel vs. Capcom): [[on screen, health, what to give], ...]. The one on
        # screen and still standing, else the first one still standing, else the first one.
        # une équipe qui se relaie : celui à l'écran et encore debout, sinon le premier encore debout, sinon le premier
        team = [m for m in expr.get("team") or [] if isinstance(m, list) and len(m) == 3]
        if not team:
            return None
        alive = [m for m in team if (_resolve(m[1], values, depth + 1) or 0) > 0]
        on = [m for m in alive if _resolve(m[0], values, depth + 1) == 1]
        pick = on[0] if on else (alive[0] if alive else team[0])
        return _resolve(pick[2], values, depth + 1)
    if "ge" in expr:                          # 1 when the first is at least the second, else 0 (DoDonPachi: the boss comes
        pair = expr.get("ge")                 # where its stage stops scrolling) / 1 quand le premier atteint le second
        if not isinstance(pair, list) or len(pair) != 2:
            return None
        a, b = (_resolve(x, values, depth + 1) for x in pair)
        if any(isinstance(x, bool) or not isinstance(x, (int, float)) for x in (a, b)):
            return None
        return 1 if a >= b else 0
    if "eq" in expr and "find" not in expr:
        # 1 when both are equal, else 0 (DoDonPachi: the routine of its WARNING) / 1 quand les deux sont égaux, sinon 0
        pair = expr.get("eq")
        if not isinstance(pair, list) or len(pair) != 2:
            return None
        a, b = (_resolve(x, values, depth + 1) for x in pair)
        if any(isinstance(x, bool) or not isinstance(x, (int, float)) for x in (a, b)):
            return None
        return 1 if a == b else 0
    if "between" in expr:
        # 1 when the first lies between the two others, bounds included, else 0 (Metal Slug 5: MISSION COMPLETE while its
        # fade counter runs from 157, the boss down) / 1 quand le premier est entre les deux autres, bornes comprises
        trio = expr.get("between")
        if not isinstance(trio, list) or len(trio) != 3:
            return None
        a, lo, hi = (_resolve(x, values, depth + 1) for x in trio)
        if any(isinstance(x, bool) or not isinstance(x, (int, float)) for x in (a, lo, hi)):
            return None
        return 1 if lo <= a <= hi else 0
    if "all" in expr:
        # 1 when every one of them is 1, else 0 (the first Metal Slug: its mission is complete when its end word says so
        # and its boss is down, not at a game over) / 1 quand toutes valent 1, sinon 0
        parts = [_resolve(x, values, depth + 1) for x in expr.get("all") or []]
        if not parts or any(isinstance(p, bool) or not isinstance(p, (int, float)) for p in parts):
            return None
        return 1 if all(p == 1 for p in parts) else 0
    if "first" in expr:
        # the first of them that is known (DoDonPachi: its boss from the WARNING, else from where its stage stops)
        # la première qui est connue
        for x in expr.get("first") or []:
            v = _resolve(x, values, depth + 1)
            if v is not None and not isinstance(v, bool):
                return v
        return None
    if "rise" in expr:
        # 1 while "rise" is 1, once "from" has been 1 since the last "reset" (DoDonPachi: the boss once the stage was seen
        # scrolling toward it in a game going on, not a distance left over from the stage or the game before). The only
        # expression that remembers, from one reading to the next. / 1 tant que "rise" vaut 1, une fois "from" vu à 1
        # depuis le dernier "reset" ; la seule expression qui se souvient d'une lecture à l'autre.
        st = _SEEN.get(id(expr))
        if st is None or st[0] is not expr:
            st = _SEEN[id(expr)] = [expr, False]
        if _resolve(expr.get("reset"), values, depth + 1) == 1:
            st[1] = False
        if _resolve(expr.get("from"), values, depth + 1) == 1:
            st[1] = True
        up = _resolve(expr.get("rise"), values, depth + 1)
        if up is None or isinstance(up, bool):
            return None
        return 1 if st[1] and up == 1 else 0
    if "find" in expr:
        lst = expr.get("find")
        target = _resolve(expr.get("eq"), values, depth + 1)
        if not isinstance(lst, list) or target is None:
            return None
        for i, name in enumerate(lst):
            if _resolve(name, values, depth + 1) == target:
                return i
        return None
    return None


def resolve_value(expr, values):
    """The value of one expression of a game file ("derived", "tag"), or None. / La valeur d'une expression."""
    return _resolve(expr, values)


def distinct(spec, names, values):
    """False when the values listed in "distinct" hold the same known name twice (1.40.2). A game of teams never fields
    the same fighter twice: slots that hold one twice are slots the game has not filled yet (zeroes between START and
    the select screen of the King of Fighters, "KYO KYO KYO" on the marquee), and nothing is known then. Nothing is
    known either while none of them holds a name (the select screen before the first pick). / Faux quand
    les valeurs listées dans "distinct" tiennent deux fois le même nom : des cases que le jeu n'a pas encore remplies."""
    keys = spec.get("distinct") if isinstance(spec, dict) else None
    if not isinstance(keys, list) or not isinstance(names, dict):
        return True
    held = [str(values.get(k)) for k in keys if isinstance(k, str) and values.get(k) is not None]
    held = [h for h in held if names.get(h) is not None]
    return bool(held) and len(set(held)) == len(held)     # and none filled at all is nobody either / aucune remplie non plus


def derive(specs, values):
    """{nom: valeur calculée ou None} pour les définitions "derived" d'un jeu."""
    out = {}
    if not isinstance(specs, dict):
        return out
    for name, spec in specs.items():
        if not isinstance(spec, dict):
            continue
        v = _resolve(spec, values)
        names = spec.get("names")
        if isinstance(names, dict) and names and set(names) <= {"en", "fr"}:   # names in both languages
            from .i18n import lang
            names = names.get(lang()) or names.get("en") or names.get("fr")
        if isinstance(names, dict) and not distinct(spec, names, values):
            v = None                                  # slots not filled yet: nobody known / personne de connu (1.40.2)
        if isinstance(names, dict) and v is not None:
            v = names.get(str(v))
        elif isinstance(names, list) and v is not None:
            v = names[v] if isinstance(v, int) and 0 <= v < len(names) else None
        out[name] = v
    return out
