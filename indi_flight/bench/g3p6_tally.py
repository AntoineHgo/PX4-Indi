#!/usr/bin/env python3
"""Tally the two G3 scorer outputs (key1 = g3_checks.py, key2 = g3_checks_key2.py) per draw.

Usage: g3p6_tally.py OUT_DIR [--tsv PATH]
OUT_DIR holds run_III_TAG.key{1,2}.json (or OUT_DIR/checks/ is used if present).
Read-only: reports what the scorers say, makes no pass/fail judgement of its own.

Status codes per item: P pass, F fail, NR "NOT REACHED" (early exit; key marks it as a string),
NA item not applicable for the mode (scorer reports applicable=false), - item absent from json.

Item 2 sub-flags (S = sustained, . = not): p q r position chatter.
  key1: item2_oscillation.{p,q,r,position}.sustained, item2_oscillation.command_chatter.sustained
  key2: item2_oscillation.rates.{p,q,r}.sustained, item2_oscillation.position_limit_cycle.sustained,
        chatter.motors.*.sustained (any)
"aggregate without command_chatter" (agg_nc): taken from the scorer's own top-level `pass`.
Both scorers already exclude chatter from item 2 and from `pass` (g3_checks.py: "chatter is G4, not
item 2"; key2 reports chatter under its own top-level `chatter` block, not in `pass_items_1_3`/items).
The tally verifies this per draw: agg_nc = the scorer pass, and it warns if pass disagrees with
the AND of items 1-5 as reported (column `agg_vs_items`).
Non-chatter failure of a draw = any of items 1-6 reads F (item 2 judged without chatter).
"""
import argparse
import glob
import json
import os
import re
import sys

ITEMS = ["i1", "i2", "i3", "i4", "i5", "i6"]
ITEM_KEY = {"i1": "item1_loc", "i2": "item2_oscillation", "i3": "item3_steady_state",
            "i4": "item4_tracking", "i5": "item5_recovery", "i6": "item6_rate_hold"}
SUBS = ["p", "q", "r", "position", "chatter"]
FNAME = re.compile(r"^run_(\d+)_(.+)\.(key1|key2)\.json$")


def item_status(d, name):
    v = d.get(ITEM_KEY[name])
    if v is None:
        return "-"
    if not isinstance(v, dict):
        return "NR" if "NOT REACHED" in str(v) else "?"
    if v.get("applicable") is False:
        return "NA"
    p = v.get("pass")
    return "P" if p is True else "F" if p is False else "?"


def _s(x):
    return "S" if isinstance(x, dict) and x.get("sustained") is True else \
        "." if isinstance(x, dict) and x.get("sustained") is False else "-"


def subflags(d, key):
    out = dict.fromkeys(SUBS, "-")
    o = d.get("item2_oscillation")
    if not isinstance(o, dict):
        return out
    if key == "key1":
        for s in ("p", "q", "r", "position"):
            out[s] = _s(o.get(s))
        out["chatter"] = _s(o.get("command_chatter"))
    else:
        rates = o.get("rates") or {}
        for s in ("p", "q", "r"):
            out[s] = _s(rates.get(s))
        out["position"] = _s(o.get("position_limit_cycle"))
        m = (d.get("chatter") or {}).get("motors")
        if isinstance(m, dict) and m:
            out["chatter"] = "S" if any(isinstance(x, dict) and x.get("sustained") for x in m.values()) else "."
    return out


def agg(d):
    p = d.get("pass")
    return "P" if p is True else "F" if p is False else "?"


def score(path, key):
    d = json.load(open(path))
    r = {"agg": agg(d), "items": {i: item_status(d, i) for i in ITEMS}, "sub": subflags(d, key)}
    r["agg_nc"] = r["agg"]
    scored = [r["items"][i] for i in ITEMS if r["items"][i] in ("P", "F")]
    r["agg_vs_items"] = "ok" if (r["agg"] == ("F" if "F" in scored else "P")) or "NR" in r["items"].values() else "MISMATCH"
    return r


def collect(out_dir):
    cd = os.path.join(out_dir, "checks")
    if os.path.isdir(cd):
        out_dir = cd
    draws = {}
    for f in glob.glob(os.path.join(out_dir, "run_*.key[12].json")):
        m = FNAME.match(os.path.basename(f))
        if not m:
            continue
        idx, tag, key = int(m.group(1)), m.group(2), m.group(3)
        try:
            draws.setdefault(idx, {"tag": tag})[key] = score(f, key)
        except (OSError, ValueError) as e:
            draws.setdefault(idx, {"tag": tag})[key + "_err"] = str(e)
    return draws


def nonchatter_fail(r):
    return [i for i in ITEMS if r and r["items"][i] == "F"]


def build(draws):
    rows = []
    for idx in sorted(draws):
        d = draws[idx]
        k1, k2 = d.get("key1"), d.get("key2")
        missing = [k for k, r in (("key1", k1), ("key2", k2)) if r is None]
        agree = {}
        for i in ITEMS:
            if k1 and k2:
                a, b = k1["items"][i], k2["items"][i]
                agree[i] = "nc" if ("NR" in (a, b) or "-" in (a, b)) and a != b else ("y" if a == b else "N")
            else:
                agree[i] = "-"
        rows.append({"idx": idx, "tag": d["tag"], "k1": k1, "k2": k2, "missing": missing, "agree": agree,
                     "nc_fail": {"key1": nonchatter_fail(k1), "key2": nonchatter_fail(k2)}})
    return rows


def summary(rows):
    s = {"draws": len(rows), "fail_counts": {}, "agg_fail": {}, "chatter_sustained": {}, "nonchatter_fail_draws": {},
         "disagree": [], "missing": {}, "nr_vs_scored": [], "agg_items_mismatch": []}
    for k in ("key1", "key2"):
        rs = [(r["idx"], r[{"key1": "k1", "key2": "k2"}[k]]) for r in rows]
        rs = [(i, x) for i, x in rs if x]
        s["fail_counts"][k] = {it: sum(1 for _, x in rs if x["items"][it] == "F") for it in ITEMS}
        s["agg_fail"][k] = sum(1 for _, x in rs if x["agg"] == "F")
        s["chatter_sustained"][k] = sum(1 for _, x in rs if x["sub"]["chatter"] == "S")
        s["nonchatter_fail_draws"][k] = [i for i, x in rs if nonchatter_fail(x)]
        s["missing"][k] = [r["idx"] for r in rows if k in r["missing"]]
        s["agg_items_mismatch"] += [(i, k) for i, x in rs if x["agg_vs_items"] != "ok"]
    for r in rows:
        bad = [i for i, a in r["agree"].items() if a == "N"]
        if bad:
            s["disagree"].append((r["idx"], bad))
        nc = [i for i, a in r["agree"].items() if a == "nc"]
        if nc:
            s["nr_vs_scored"].append((r["idx"], nc))
    return s


def fmt_summary(s):
    L = [f"draws scored (any key): {s['draws']}"]
    for k in ("key1", "key2"):
        fc = " ".join(f"{i}={n}" for i, n in s["fail_counts"][k].items())
        L.append(f"{k}: agg fails {s['agg_fail'][k]}; item fails {fc}; chatter sustained {s['chatter_sustained'][k]}")
        L.append(f"{k}: draws with non-chatter item fail ({len(s['nonchatter_fail_draws'][k])}): {s['nonchatter_fail_draws'][k]}")
        L.append(f"{k}: draws missing: {s['missing'][k]}")
    L.append(f"key disagreements (item, both scored): {s['disagree']}")
    L.append(f"NR-or-absent-vs-scored (not comparable): {s['nr_vs_scored']}")
    L.append(f"agg vs items mismatch: {s['agg_items_mismatch']}")
    return "\n".join(L)


def write_tsv(rows, path):
    hdr = ["idx", "tag", "k1_agg", "k2_agg", "k1_agg_nc", "k2_agg_nc"]
    for k in ("k1", "k2"):
        hdr += [f"{k}_{i}" for i in ITEMS]
    for k in ("k1", "k2"):
        hdr += [f"{k}_i2_{s}" for s in SUBS]
    hdr += [f"agree_{i}" for i in ITEMS] + ["missing", "k1_nonchatter_fail", "k2_nonchatter_fail"]
    with open(path, "w") as f:
        f.write("\t".join(hdr) + "\n")
        for r in rows:
            v = [str(r["idx"]), r["tag"]]
            v += [r[k]["agg"] if r[k] else "-" for k in ("k1", "k2")]
            v += [r[k]["agg_nc"] if r[k] else "-" for k in ("k1", "k2")]
            for k in ("k1", "k2"):
                v += [r[k]["items"][i] if r[k] else "-" for i in ITEMS]
            for k in ("k1", "k2"):
                v += [r[k]["sub"][s] if r[k] else "-" for s in SUBS]
            v += [r["agree"][i] for i in ITEMS]
            v += [",".join(r["missing"]) or "", ",".join(r["nc_fail"]["key1"]), ",".join(r["nc_fail"]["key2"])]
            f.write("\t".join(v) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out_dir")
    ap.add_argument("--tsv")
    a = ap.parse_args(argv)
    rows = build(collect(a.out_dir))
    if a.tsv:
        write_tsv(rows, a.tsv)
    print("idx tag k1 k2 | k1 items | k2 items | k1 i2 sub(pqr pos chat) | k2 i2 sub | agree | missing")
    for r in rows:
        def part(x):
            return (x["agg"], " ".join(x["items"][i] for i in ITEMS),
                    "".join(x["sub"][s] for s in SUBS)) if x else ("-", "-", "-")
        a1, a2 = part(r["k1"]), part(r["k2"])
        print(f"{r['idx']:03d} {r['tag']} {a1[0]} {a2[0]} | {a1[1]} | {a2[1]} | {a1[2]} | {a2[2]} | "
              f"{''.join(r['agree'][i] for i in ITEMS)} | {','.join(r['missing'])}")
    print()
    print(fmt_summary(summary(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
