"""Parsers for the R3F final-freeze (84a82071, binary 688d81b6) score tables in results/p12_refly/r3f. No raw logs are read.

pitch_400hz_s1 is INVALID in SCORES_R4_G2RATE.md (esc_status gap 102.5 ms); the re-flown cell of REFLY_PITCH400_S1.md replaces it."""
import os
import re

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # indi_flight/
D = os.environ.get("FIG_SCORES", os.path.join(ROOT, "results", "p12_refly", "r3f"))  # p17: results/p17_refly (absolute path)
RATE = os.path.join(D, "SCORES_R4_G2RATE.md")
ACCEL = os.path.join(D, "SCORES_R2_G2ACCEL.md")
G4 = os.path.join(D, "SCORES_R3_G4.md")
G5 = os.path.join(D, "SCORES_G5_R1.md")

# REFLY_PITCH400_S1.md key 1 (valid, PASS): (pm, gm, dm_ms). Replaces the invalid original cell.
RATE_REFLY = {("pitch", 400, 1): (51.14, 8.14, 40.75)}
ACCEL_REFLY = {}
G4_REFLY = {}
if os.path.basename(os.path.normpath(D)) == "p17_refly":
    RATE_REFLY = {}
    ACCEL_REFLY = {"y_amp1.0_s2": (True, 46.27, 8.18, 334.1)}  # SCORES_R2_G2ACCEL.md "Re-fly of y_amp1.0_s2"


def _rows(text):
    for ln in text.splitlines():
        if ln.startswith("|") and not re.match(r"^\|[-| ]+\|$", ln):
            yield [c.strip() for c in ln.strip().strip("|").split("|")]


def _read(p):
    with open(p) as f:
        return f.read()


def g2_rate(text=None, refly=True):
    """Key 1 cells: list of dict(loop, rate_hz, seed, gm, pm, dm_ms). INVALID rows (text or valid k1 False) skipped, then re-fly applied."""
    out = {}
    for r in _rows(_read(RATE) if text is None else text):
        m = re.match(r"^(roll|pitch|yaw)_(\d+)hz_s(\d)$", r[0])
        invalid = r[1] == "INVALID" or (len(r) > 7 and r[7].startswith("False"))
        if m and not invalid:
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
