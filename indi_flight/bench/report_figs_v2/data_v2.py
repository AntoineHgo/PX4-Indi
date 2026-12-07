"""Parsers for committed P6 result tables (markdown). No raw logs are read."""
import re

from style import read

RATE = "results/p6_refly2/SCORES_RATE.md"     # G2.RATE, rows after "| cell | key 1 ..."
ACCEL = "results/p6_refly2/SCORES_ACCEL.md"   # G2.ACCEL xy and z cells
G3 = "results/p6_g3_b150/SCORES_P6_G3.md"     # B150 and PID60 tables
G4 = "results/p6_refly2/SCORES_G4.md"         # G4 per-cell table


def _rows(text):
    for ln in text.splitlines():
        if ln.startswith("|") and not re.match(r"^\|[-| ]+\|$", ln):
            yield [c.strip() for c in ln.strip().strip("|").split("|")]


def g2_rate():
    """Key 1 cells: list of dict(loop, rate_hz, seed, gm, pm, dm_ms)."""
    out = []
    for r in _rows(read(RATE)):
        m = re.match(r"^(roll|pitch|yaw)_(\d+)hz_s(\d)$", r[0])
        if m:
            gm, pm, dm = (float(x) for x in r[1].split("/"))
            out.append(dict(loop=m.group(1), rate_hz=int(m.group(2)), seed=int(m.group(3)),
                            gm=gm, pm=pm, dm_ms=dm))
    return out


def g2_accel():
    """Accel-input cells: dict(loop 'xy' or 'z', cell, valid, gm (plateau/min), pm, dm_ms)."""
    out = []
    for r in _rows(read(ACCEL)):
        m = re.match(r"^([xyz]) amp(\d\.\d) s(\d)$", r[0])
        if m:
            gm = min(float(x) for x in r[2].split("/"))
            out.append(dict(loop="z" if m.group(1) == "z" else "xy", cell=r[0],
                            valid=(r[1] == "yes"), gm=gm, pm=float(r[3]), dm_ms=float(r[4])))
    return out


def g3_tables():
    """Returns {'indi': {item: (pass, fail, nr)}, 'pid': {item: (pass, fail, nr)}} (combined P/F)."""
    lines = read(G3).splitlines()
    res = {"indi": {}, "pid": {}}
    sect = None
    for ln in lines:
        if ln.startswith("## INDI B150"):
            sect = "indi"
        elif ln.startswith("## PID60"):
            sect = "pid"
        elif ln.startswith("## "):
            sect = None
        if sect is None or not ln.startswith("|"):
            continue
        r = [c.strip() for c in ln.strip().strip("|").split("|")]
        m = re.match(r"^(\d)(\s|$)", r[0])
        if not m:
            continue
        item = int(m.group(1))
        if sect == "indi":      # item | key1 | key2 | NR | combined P/F | failing draws
            p, f = (int(x) for x in r[4].split("/"))
            res["indi"][item] = (p, f, int(r[3]))
        else:                   # item | key1 | key2 | combined F | failing draws (60 draws)
            f = int(r[3])
            res["pid"][item] = (60 - f, f, 0)
    return res


def g4_cells():
    """Per-cell: dict(profile 'hover'/'cruise', noise, seed, r20, r4, c20, clip)."""
    out = []
    for r in _rows(read(G4)):
        m = re.match(r"^(hover|cruise)_(quiet|typical|harsh)_s(\d)$", r[0])
        if m:
            out.append(dict(kind=m.group(1), noise=m.group(2), seed=int(m.group(3)),
                            r20=float(r[2]), r4=float(r[3]), c20=float(r[4]), clip=float(r[6])))
    return out


# G4 limits table, SCORES_G4.md "## Limits used" (hover R20 / R4 / C20 ; cruise R20 / C20), in % and 0-1.
G4_LIMITS = {
    "hover": {"quiet": (1.0, 3.0, 0.004), "typical": (1.5, 4.0, 0.006), "harsh": (3.0, 6.0, 0.012)},
    "cruise": {"quiet": (1.5, None, 0.006), "typical": (2.25, None, 0.009), "harsh": (4.5, None, 0.018)},
}
