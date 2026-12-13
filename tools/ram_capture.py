"""Makes a capture (.log) from a whole-memory recording (.ram), or adds to a capture the values it did not have.

A game recorded with "the whole memory of RetroArch" keeps every byte the game had, 0.25 s by 0.25 s. When the game's
file learns new addresses afterwards (the team of The King of Fighters '94, its desperation move flag), the game
already played can be replayed with them: this tool reads them in the memory recorded and writes them beside the
values the capture already had, each at the time it changed. Without a capture, the whole game is read from the memory
alone, the stick too, a quarter of a second apart.

    python tools/ram_capture.py runtime/captures/kof94-20261211-151534.ram --with runtime/captures/kof94-20261211-151534.log
    python tools/ram_capture.py runtime/captures/kof94-20261210-191823.ram -o kof94-solo.log

Fait une capture (.log) à partir d'un enregistrement de toute la mémoire (.ram), ou ajoute à une capture les valeurs
qu'elle n'avait pas. Quand le fichier d'un jeu apprend de nouvelles adresses après coup, la partie déjà jouée se rejoue
avec elles : l'outil les lit dans la mémoire enregistrée et les écrit à côté des valeurs que la capture avait déjà.
Sans capture, toute la partie est lue dans la mémoire seule, le stick aussi, un quart de seconde à la fois."""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import ram_diff  # noqa: E402
from dmd.capture import read_capture  # noqa: E402
from dmd.memvalues import decode, find_object, game_values, mark_ok, object_mark, object_specs, placed  # noqa: E402


CLOCKS = ("time", "frames", "timer")          # values that change at every reading, whatever happens / à chaque lecture


def from_memory(head, snaps, defs, names, shift=0.0, readings=(), specs=None, values=None):
    """[(t, name, value)] each time one of these values changes in the memory recorded. readings: [(t, True when a
    value other than a clock changed)] the times the capture read the memory itself. A change is then written at the
    capture's own reading within the quarter of a second its snapshot covers, the last one where something happened if
    there is one, else the last one: what the game changes together is read together, as on the cabinet.
    / Chaque changement, écrit à la lecture de la capture que couvre son instantané : ce que le jeu change ensemble est
    lu ensemble, comme sur la borne."""
    base, rows, last, before, where = head["base"], [], {}, None, {}
    fixed = dict(defs)
    held = [n for n, d in (values or {}).items() if isinstance(d, dict) and d.get("object")]
    for t, data in snaps:
        def getb(a, data=data):
            off = a - base
            return data[off] if 0 <= off < len(data) else None
        if specs:
            # the objects the game places anew at each match: found by their mark, their values read where they are,
            # and unknown while they are not there / les objets que le jeu replace à chaque match : trouvés par leur
            # marque, leurs valeurs lues là où ils sont, inconnues tant qu'ils n'y sont pas
            defs = dict(fixed, **{n: {} for n in held})
            known = {}                                            # the values an object is told apart by / qui le désignent
            for spec in specs.values():
                for _, _, eq in spec.get("where") or ():
                    if isinstance(eq, str) and eq not in known and (values or {}).get(eq, {}).get("addr"):
                        try:
                            known[eq] = decode(values[eq], getb, True)
                        except (TypeError, ValueError, IndexError):
                            pass
            for name, spec in specs.items():
                w = where.get(name)
                if w is not None and not mark_ok(spec, decode(placed({}, spec, w)[object_mark(spec)], getb, True)):
                    w = None
                if w is None:
                    w = find_object(spec, data, base, known)
                where[name] = w
                if w is not None:
                    defs.update({n: d for n, d in placed(values or {}, spec, w).items() if n != object_mark(spec)})
        at = max(0.0, t + shift)
        if before is not None:
            inside = [r for r in readings if before < r[0] <= at]
            if inside:
                at = ([r[0] for r in inside if r[1]] or [inside[-1][0]])[-1]
        before = max(0.0, t + shift)
        for name in names:
            try:
                v = decode(defs[name], getb, True) if defs.get(name) else None
            except (TypeError, ValueError, IndexError):
                v = None
            if v is not None and last.get(name, "") != v:
                last[name] = v
                rows.append((at, name, v))
    return rows


def readings_of(rows, defs):
    """[(t, something other than a clock changed)] the times a capture read the memory, its stick left aside.
    / Les instants où une capture a lu la mémoire, son stick mis à part."""
    seen = {}
    for t, name, _ in rows:
        d = defs.get(name)
        if not isinstance(d, dict) or d.get("fast"):
            continue
        seen[t] = seen.get(t, False) or not any(c in name for c in CLOCKS)
    return sorted(seen.items())


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ram")
    ap.add_argument("--with", dest="capture", help="the capture recorded with it / la capture enregistrée avec")
    ap.add_argument("-o", "--out", help="where to write / où écrire")
    a = ap.parse_args(argv)
    head, snaps = ram_diff.load(a.ram)
    key = head.get("game") or ""
    with open(os.path.join(ROOT, "games", f"{key}.json"), encoding="utf-8") as f:
        game = json.load(f)
    values = game_values(game, head.get("rom") or key)
    defs = {n: d for n, d in values.items() if isinstance(d, dict) and d.get("addr")}
    specs = object_specs(game)
    inside = sorted(n for n, d in values.items() if isinstance(d, dict) and d.get("object") in specs)
    if a.capture:
        chead, rows = read_capture(a.capture)
        have = set(chead.get("values") or []) | {n for _, n, _ in rows}
        names = sorted(n for n in list(defs) + inside if n not in have)
        # both clocks start with the game: the memory's seconds are brought to the capture's / les deux horloges
        shift = (head.get("epoch") or 0) - (chead.get("epoch") or head.get("epoch") or 0)
        added = from_memory(head, snaps, defs, names, shift, readings_of(rows, defs), specs, values)
        end = [r for r in rows if r[1] == "_end"]
        rows = sorted([r for r in rows if r[1] != "_end"] + added, key=lambda r: r[0]) + end
        chead = dict(chead, values=sorted(have | set(names)), from_memory=names)
        out = a.out or os.path.splitext(a.capture)[0] + "-full.log"
    else:
        names = sorted(list(defs) + inside)
        rows = from_memory(head, snaps, defs, names, specs=specs, values=values)
        chead = {"version": head.get("version"), "game": key, "system": head.get("rom") or key, "parent": None,
                 "title": game.get("title"), "date": head.get("date"), "values": names, "epoch": head.get("epoch"),
                 "from_memory": names}
        rows.append((snaps[-1][0] if snaps else 0.0, "_end", 1))
        out = a.out or os.path.splitext(a.ram)[0] + ".log"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("# " + json.dumps(chead, ensure_ascii=False) + "\n")
        for t, name, value in rows:
            f.write("%.3f %s %s\n" % (t, name, json.dumps(value, ensure_ascii=False)))
    print(f"{out}: {len(rows)} lines, {len(names)} value(s) read from the memory" + (f" ({', '.join(names)})" if a.capture else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
