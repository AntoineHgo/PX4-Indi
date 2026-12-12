#!/usr/bin/env bash
# Why: one command that scores a whole G3 P6 batch (B150 / PID60) with the settled rules (key 1 --skip-nav-change, early-exit
# wrappers for rpm-fault draws, item-2 key disagreement = FAIL) for the final tally; reads logs only, calls the existing scorers.
# Usage: indi_flight/bench/g3p6_final_score.sh [--force] [--pre-q62] [--src DIR] STACK(b150|pid60|all) WORK_DIR SUMMARY.md   (from repo root, e.g.
#   nice -n 19 indi_flight/bench/g3p6_final_score.sh all build/g3p6/final_partial indi_flight/results/p6_g3_b150/TALLY_PARTIAL_S396.md)
# Reads build/g3p6/STACK/run_III_lhs.{json,ulg|ulg.zst} and its checks/ (stored key 2 reused when valid); writes WORK_DIR/STACK/checks/
# run_III_lhs.key{1,2}.{json,txt}; .zst logs are decompressed to WORK_DIR/tmp and deleted after each draw. Draws already scored
# (valid key1+key2 json in WORK_DIR) are skipped unless --force. Serial; run under nice -n 19.
set -uo pipefail
cd /home/ahugo/Documents/Drotek/Codes/PX4-Indi || exit 1
export PYTHONPATH=${PYTHONPATH:-/tmp/indi_pr_pydeps}
B=indi_flight/bench
FORCE=0 PRE= SRCDIR=
while :; do case "${1:-}" in
	--force) FORCE=1; shift;;
	--pre-q62) PRE=--pre-q62; shift;;   # old (pre-Q62) rules in both keys
	--src) SRCDIR=${2:?--src DIR}; shift 2;;   # score DIR instead of build/g3p6/STACK (one STACK label only; e.g. build/g3p6/p98_b150)
	*) break;; esac; done
STACK=${1:?STACK b150|pid60|all}; WORK=${2:?WORK_DIR}; SUM=${3:?SUMMARY.md}
[ "$STACK" = all ] && STACK="b150 pid60"
valid() { python3 -c 'import json,sys; json.load(open(sys.argv[1]))' "$1" 2>/dev/null; }
mkdir -p "$WORK/tmp"
for st in $STACK; do
	SRC=${SRCDIR:-build/g3p6/$st} DST=$WORK/$st
	mkdir -p "$DST/checks"
	for rj in "$SRC"/run_[0-9][0-9][0-9]_*.json; do
		[ -s "$rj" ] || continue
		name=$(basename "$rj" .json)
		valid "$rj" || continue
		k1=$DST/checks/$name.key1 k2=$DST/checks/$name.key2
		[ $FORCE = 0 ] && valid "$k1.json" && valid "$k2.json" && continue
		log=$SRC/$name.ulg tmp=
		if [ ! -s "$log" ]; then
			[ -s "$log.zst" ] || continue
			tmp=$WORK/tmp/$name.ulg
			zstd -q -d -f "$log.zst" -o "$tmp" || { rm -f "$tmp"; continue; }
			log=$tmp
		fi
		flags=$(python3 -c 'import json,sys; j=json.load(open(sys.argv[1])); print(" ".join(f for f, k in (("--wind", "disturbance"), ("--sag", "thrust_sag")) if j.get(k)))' "$rj")
		# key 1: early-exit wrapper (hands normal draws to g3_checks.py with the same argv, incl. --skip-nav-change)
		rm -f "$k1.json"
		# shellcheck disable=SC2086
		python3 $B/g3_checks_early_exit.py "$log" --run-json "$rj" $flags --skip-nav-change $PRE --json "$k1.json" >"$k1.txt" 2>&1
		# key 2: reuse the stored output if valid, else score with the early-exit wrapper (identical to key 2 on normal draws)
		if valid "$k2.json" && [ $FORCE = 0 ]; then :
		elif [ -n "$PRE" ] && [ -z "$SRCDIR" ] && valid "$SRC/checks/$name.key2.json" && [ $FORCE = 0 ]; then
			cp "$SRC/checks/$name.key2.json" "$k2.json"; cp "$SRC/checks/$name.key2.txt" "$k2.txt" 2>/dev/null
		else
			stage=$DST/k2stage; mkdir -p "$stage/$name"
			ln -sf "$(realpath "$log")" "$stage/$name/flight.ulg"; ln -sf "$(realpath "$rj")" "$stage/$name/run.json"
			rm -f "$stage/out/$name.json"
			# shellcheck disable=SC2086
			python3 $B/g3_checks_key2_early_exit.py $flags $PRE --out "$stage/out" "$stage/$name" >"$k2.txt" 2>&1 &&
				mv "$stage/out/$name.json" "$k2.json"
			rm -f "$stage/$name/flight.ulg" "$stage/$name/run.json"
		fi
		[ -n "$tmp" ] && rm -f "$tmp"
	done
done
SRCDIR=$SRCDIR python3 - "$SUM" "$WORK" $STACK <<'PY'
import sys, json, os, re, glob
sys.path.insert(0, "indi_flight/bench")
import g3p6_tally as T
out, work, stacks = sys.argv[1], sys.argv[2], sys.argv[3:]
I5 = T.ITEMS[:5]
L = ["# G3 P6 final-score tally (g3p6_final_score.sh)", "",
     "Rules: key 1 re-scored with --skip-nav-change; early-exit draws (run.json g3_timeline.early_exit) scored by the two exit wrappers",
     "(item 1 only, items 2-5 NOT REACHED, counted neither pass nor fail); item-2 key disagreement counts as FAIL. Chatter is not item 2.", ""]
for st in stacks:
    src = os.environ.get("SRCDIR") or f"build/g3p6/{st}"
    flown = {}
    for f in glob.glob(f"{src}/run_*_*.json"):
        m = re.match(r"run_(\d+)_(.+)\.json$", os.path.basename(f))
        if m:
            try: rj = json.load(open(f))
            except (OSError, ValueError): continue
            flown[int(m.group(1))] = bool((rj.get("g3_timeline") or {}).get("early_exit"))
    rows = T.build(T.collect(f"{work}/{st}"))
    by = {r["idx"]: r for r in rows}
    ee = sorted(i for i, e in flown.items() if e)
    unscored = sorted(i for i in flown if i not in by or by[i]["missing"])
    L += [f"## {st}: {len(rows)} scored of {len(flown)} draws with a run json", ""]
    L += ["| item | key1 pass/fail | key2 pass/fail | combined FAIL (either key) | failing draws key1 | failing draws key2 | disagreeing draws |", "|---|---|---|---|---|---|---|"]
    for it in I5:
        c = {}
        for k in ("k1", "k2"):
            s_ = [(r["idx"], r[k]["items"][it]) for r in rows if r[k]]
            c[k] = ([i for i, s in s_ if s == "F"], sum(1 for _, s in s_ if s == "P"))
        dis = [r["idx"] for r in rows if r["agree"][it] == "N"]
        comb = sorted(set(c["k1"][0]) | set(c["k2"][0]))   # item 2: a key disagreement is therefore a FAIL
        L.append(f"| {it[1]} | {c['k1'][1]}/{len(c['k1'][0])} | {c['k2'][1]}/{len(c['k2'][0])} | {len(comb)} | {c['k1'][0] or '-'} | {c['k2'][0] or '-'} | {dis or '-'} |")
    anyfail = sorted(r["idx"] for r in rows if r["nc_fail"]["key1"] or r["nc_fail"]["key2"])
    clean = [r["idx"] for r in rows if r["k1"] and r["k2"] and not r["nc_fail"]["key1"] and not r["nc_fail"]["key2"] and r["idx"] not in ee]
    L += ["", f"- draws with any item fail on either key (items 1-6 as the tally): {len(anyfail)}: {anyfail}",
          f"- draws with no fail on either key, not early exit: {len(clean)}",
          f"- early-exit draws ({len(ee)}): {ee}",
          f"- missing/unscored draws ({len(unscored)}): {unscored}", ""]
    L += ["Per-draw (items 1-5, P/F/NR):", "", "| draw | key1 | key2 | agree |", "|---|---|---|---|"]
    for r in rows:
        f = lambda x: " ".join(x["items"][i] for i in I5) if x else "-"
        L.append(f"| {r['idx']} | {f(r['k1'])} | {f(r['k2'])} | {''.join(r['agree'][i] for i in I5)} |")
    L.append("")
open(out, "w").write("\n".join(L) + "\n")
PY
rmdir "$WORK/tmp" 2>/dev/null
exit 0
