#!/usr/bin/env python3
"""G7(c): firmware default INDI parameters vs the validated parameter file.

Reads every MC_INDI_* default from the module yaml files, the validated params file and the reference
airframe (param set-default lines), prints the table and the mismatches, exits 1 if a class (i) mismatch exists.
Classes: i gain/default to align, ii physical per-airframe, iii enable switch / bench-only. An unclassified
mismatch counts as class (i).
--flown-ulg F: every MC_INDI_* initial parameter of a flown log must equal the shipped value (airframe
set-default, else yaml default); a difference is a class (ii) "flown != shipped" mismatch and exits 1, except
names in --allow NAME[,NAME] (deliberate probe overrides, printed). Needs pyulog; on a host without it run
via indi_flight/bench/run_wt_control.sh.
Usage: python3 -I g7_defaults_diff.py [--repo-root D] [--yaml F ...] [--params F] [--airframe F]
                                      [--flown-ulg F [--allow N,N]]
"""
import argparse
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FW_REPO = "/tmp/indi_pr_control"   # firmware worktree (pr/indi-control); override with --repo-root
YAMLS = ["src/modules/mc_indi_control/mc_indi_control_params.yaml"]
PARAMS = "indi_flight/results/g5_freeze_s157/params.params"
AIRFRAME = "ROMFS/px4fmu_common/init.d-posix/airframes/4040_gz_quad5in"

# class of a parameter when it mismatches (see DEFAULTS_DIFF.md for the reasoning)
CLASS = {
    "MC_INDI_EN": "iii",                                      # enable switch
    "MC_INDI_W_MAX": "ii", "MC_INDI_ACT_TC": "ii",            # physical, per airframe
}


def yaml_defaults(path):
    """{name: default} from a PX4 params yaml; PyYAML if present, else a minimal line parser."""
    try:
        import yaml
        with open(path) as f:
            doc = yaml.safe_load(f)
        out = {}
        for grp in doc.get("parameters", []):
            for name, d in grp.get("definitions", {}).items():
                out[name] = d.get("default")
        return out
    except ImportError:
        out, cur = {}, None
        for line in open(path):
            m = re.match(r"^    ([A-Z][A-Z0-9_]*):\s*$", line)
            if m:
                cur = m.group(1)
                continue
            m = re.match(r"^      default:\s*(\S+)", line)
            if m and cur:
                out[cur] = m.group(1)
                cur = None
        return out


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def same(a, b):
    na, nb = num(a), num(b)
    return (na == nb) if na is not None and nb is not None else str(a) == str(b)


def read_params(path):
    out = {}
    for line in open(path):
        line = line.split("#", 1)[0].split()
        if len(line) >= 2:
            out[line[0]] = line[1]
    return out


def airframe_defaults(path):
    out = {}
    for line in open(path):
        m = re.match(r"\s*param\s+set-default\s+(MC_INDI_\w+)\s+(\S+)", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def compute(yamls, params, airframe):
    fw = {}
    for y in yamls:
        fw.update({k: v for k, v in yaml_defaults(y).items() if k.startswith("MC_INDI_")})
    val = read_params(params)
    af = airframe_defaults(airframe) if airframe and os.path.exists(airframe) else {}
    rows = []
    for k in sorted(fw):
        v = val.get(k)
        eff = af.get(k, fw[k])
        ok = v is None or same(fw[k], v)
        ok_eff = v is None or same(eff, v)
        rows.append({"name": k, "fw": fw[k], "val": v, "eq": ok, "af": af.get(k), "eq_eff": ok_eff,
                     "cls": None if ok else CLASS.get(k, "i")})
    extra = sorted(k for k in val if k.startswith("MC_INDI_") and k not in fw)
    return rows, extra


def shipped_values(yamls, airframe):
    fw = {}
    for y in yamls:
        fw.update({k: v for k, v in yaml_defaults(y).items() if k.startswith("MC_INDI_")})
    af = airframe_defaults(airframe) if airframe and os.path.exists(airframe) else {}
    fw.update(af)
    return fw


def ulg_initial_params(path):
    from pyulog import ULog
    return dict(ULog(path).initial_parameters)


def flown_check(shipped, flown, allow=()):
    """list of (name, shipped, flown, allowed) for every MC_INDI_* flown param that differs from shipped."""
    out = []
    for k in sorted(n for n in flown if n.startswith("MC_INDI_")):
        sv = shipped.get(k)
        nv, nf = num(sv), num(flown[k])
        close = nv is not None and nf is not None and abs(nv - nf) <= 1e-6 * max(1.0, abs(nv))  # float32 in logs
        if sv is None or not (close or same(sv, flown[k])):
            out.append((k, sv, flown[k], k in allow))
    return out


def report_flown(shipped, flown, allow):
    diffs = flown_check(shipped, flown, allow)
    n = sum(1 for d in diffs if not d[3])
    print("\nflown vs shipped (class ii: flown != shipped), %d MC_INDI_* params in log" %
          sum(1 for k in flown if k.startswith("MC_INDI_")))
    print("| param | shipped | flown | status |")
    print("|---|---|---|---|")
    for k, sv, fv, al in diffs:
        print("| %s | %s | %s | %s |" % (k, sv if sv is not None else "not shipped", fv, "allowed" if al else "MISMATCH"))
    if allow:
        print("allowed overrides: %s" % ", ".join(sorted(allow)))
    print("flown check %s" % ("fails on %d mismatches" % n if n else "ok"))
    return n


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", default=FW_REPO, help="firmware tree holding the yaml and airframe")
    ap.add_argument("--yaml", action="append")
    ap.add_argument("--params", default=os.path.join(REPO, PARAMS))
    ap.add_argument("--airframe")
    ap.add_argument("--flown-ulg")
    ap.add_argument("--allow", default="")
    ap.add_argument("--flown-only", action="store_true",
                    help="exit status from the flown-vs-shipped check only (P6: no validated params file)")
    a = ap.parse_args(argv)
    yamls = a.yaml or [os.path.join(a.repo_root, y) for y in YAMLS]
    a.airframe = a.airframe or os.path.join(a.repo_root, AIRFRAME)
    rows, extra = compute(yamls, a.params, a.airframe)
    print("| param | firmware default | validated | airframe set-default | equal | equal with airframe | class |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        print("| %s | %s | %s | %s | %s | %s | %s |" % (
            r["name"], r["fw"], r["val"] if r["val"] is not None else "not set -> fw default",
            r["af"] if r["af"] is not None else "-", "yes" if r["eq"] else "NO",
            "yes" if r["eq_eff"] else "NO", r["cls"] or "-"))
    for k in extra:
        print("params file sets %s which is not in any yaml" % k)
    bad = [r for r in rows if not r["eq"]]
    print("\nmismatches: %d (%s)" % (len(bad), ", ".join("%s:%s" % (r["name"], r["cls"]) for r in bad) or "none"))
    n1 = sum(1 for r in bad if r["cls"] == "i") + len(extra)
    print("G7(c) %s" % ("fails on %d class (i) mismatches" % n1 if n1 else "would pass (0 class (i) mismatches)"))
    nf = 0
    if a.flown_ulg:
        try:
            flown = ulg_initial_params(a.flown_ulg)
        except ImportError:
            print("pyulog missing: run via indi_flight/bench/run_wt_control.sh", file=sys.stderr)
            return 2
        allow = {x for x in a.allow.split(",") if x}
        nf = report_flown(shipped_values(yamls, a.airframe), flown, allow)
    if a.flown_only:
        return 1 if nf else 0
    return 1 if (n1 or nf) else 0


if __name__ == "__main__":
    sys.exit(main())
