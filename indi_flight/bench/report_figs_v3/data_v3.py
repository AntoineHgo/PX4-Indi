"""Parsers for the final-freeze (ba446c3a) score tables in results/p98_refly/g2g4_refly. No raw logs are read.

Re-flown cells (REFLY_HOLES_S472.md, quiet-host flights S472b/S472c) replace the rows of the score files."""
import os
import re

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # indi_flight/
D = os.path.join(ROOT, "results", "p98_refly", "g2g4_refly")
RATE = os.path.join(D, "SCORES_R4_G2RATE.md")
ACCEL = os.path.join(D, "SCORES_R2_G2ACCEL.md")
G4 = os.path.join(D, "SCORES_R3_G4.md")

# Key 1 values from REFLY_HOLES_S472.md (S472b: roll_800 s1, pitch_800 s2; S472c: roll_400 s1): (pm, gm, dm_ms).
RATE_REFLY = {("roll", 800, 1): (45.59, 10.86, 23.9),
              ("pitch", 800, 2): (45.68, 10.86, 24.0),
              ("roll", 400, 1): (45.84, 9.14, 26.7)}
# Accel x_amp2.0_s1 re-fly (S472): valid, PM 48.40, GM 8.19 (plateau; classic 8.77), DM 369.1 ms.
ACCEL_REFLY = {"x_amp2.0_s1": (True, 48.40, 8.19, 369.1)}
# G4 hover_quiet_s2 (S472b, key 1 r3/..._s472b.key1_metrics.json; R20, R4 in %): absent from SCORES_R3_G4.md.
G4_REFLY = {("hover", "quiet", 2): dict(r20=0.0027466, r4=0.0084989, c20=2.530e-5, clip=0.0)}


def _rows(text):
    for ln in text.splitlines():
        if ln.startswith("|") and not re.match(r"^\|[-| ]+\|$", ln):
            yield [c.strip() for c in ln.strip().strip("|").split("|")]


def _read(p):
    with open(p) as f:
        return f.read()


def g2_rate(text=None, refly=True):
    """Key 1 cells: list of dict(loop, rate_hz, seed, gm, pm, dm_ms). INVALID rows skipped, then re-fly applied."""
    out = {}
    for r in _rows(_read(RATE) if text is None else text):
        m = re.match(r"^(roll|pitch|yaw)_(\d+)hz_s(\d)$", r[0])
        if m and r[1] != "INVALID":
            k = (m.group(1), int(m.group(2)), int(m.group(3)))
            out[k] = (float(r[1]), float(r[2]), float(r[3]))
    if refly:
        out.update(RATE_REFLY)
    return [dict(loop=k[0], rate_hz=k[1], seed=k[2], pm=v[0], gm=v[1], dm_ms=v[2]) for k, v in out.items()]


def g2_accel(text=None, refly=True):
    """Accel cells: dict(loop 'xy'/'z', cell, valid, gm (min classic/plateau), pm, dm_ms)."""
    out = {}
    for r in _rows(_read(ACCEL) if text is None else text):
        m = re.match(r"^([xyz])_amp(\d\.\d)_s(\d)$", r[0])
        if m:
            out[r[0]] = (r[1] == "True", float(r[2]), float(r[3].split()[0]), float(r[4]))
    if refly:
        out.update(ACCEL_REFLY)
    return [dict(loop="z" if k[0] == "z" else "xy", cell=k, valid=v[0], pm=v[1], gm=v[2], dm_ms=v[3])
            for k, v in out.items()]


def g4_cells(text=None, refly=True):
    """Per-cell key 1: dict(kind, noise, seed, r20, r4, c20, clip)."""
    out = {}
    for r in _rows(_read(G4) if text is None else text):
        m = re.match(r"^indi_g4_(hover|cruise)_(quiet|typical|harsh)_s(\d)$", r[0])
        if m and r[1].count("/") >= 2 and len(r) > 5:
            out[(m.group(1), m.group(2), int(m.group(3)))] = dict(
                r20=float(r[2]), r4=float(r[3]), c20=float(r[4]), clip=float(r[5]))
    if refly:
        out.update(G4_REFLY)
    return [dict(kind=k[0], noise=k[1], seed=k[2], **v) for k, v in out.items()]


# G4 limits (hover R20 % / R4 % / C20; cruise R20 % / - / C20), as SCORES_R3_G4.md.
G4_LIMITS = {
    "hover": {"quiet": (1.0, 3.0, 0.004), "typical": (1.5, 4.0, 0.006), "harsh": (3.0, 6.0, 0.012)},
    "cruise": {"quiet": (1.5, None, 0.006), "typical": (2.25, None, 0.009), "harsh": (4.5, None, 0.018)},
}
