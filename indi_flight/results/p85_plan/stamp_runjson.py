"""P8.5.a: stamp build/p85/<run>/run.json with the binary sha256 / PID params file (merge if the driver wrote run.json). args: RUNDIR BINARY PIDPARAMS_OR_EMPTY RC"""
import sys, os, json, hashlib
d, binp, pp, rc = sys.argv[1:5]
f = os.path.join(d, "run.json")
try: j = json.load(open(f))
except Exception: j = {}
if not isinstance(j, dict): j = {"driver_run_json": j}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
j["p85"] = {"binary": binp, "binary_sha256": sha(binp), "stack": "pid" if pp else "indi",
            "pid_params_file": os.path.basename(pp) if pp else None, "pid_params_sha256": sha(pp) if pp else None, "runner_rc": int(rc)}
os.makedirs(d, exist_ok=True)
json.dump(j, open(f, "w"), indent=1)
