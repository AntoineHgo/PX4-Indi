#!/usr/bin/env python3
"""The project plan (indi_flight/PLAN.tsv) and the check of its evidence against the repository and GitHub.

PLAN.tsv, tab-separated, one row per item, header line first:

  id      title   state   evidence   note

- id: dotted path, the parent of P4.d1.2 is P4.d1 (rows may come in any order; a missing parent is added).
- state: TODO, ACTIVE, DONE, FAILED, SKIPPED or WAITING OWNER, as the orchestrator declares it. FAILED is a finished
  leaf whose verdict is a fail (a P6 gate row): it needs evidence like DONE. A parent's progress is computed from its
  leaves; its own state only says what is going on there now.
- evidence: what makes DONE true, checked here, several separated by ";" (all must hold). A DONE leaf counts as done
  only when every piece is verified. Kinds:
    file:PATH             the file or directory exists (relative to indi_flight/, else to the repository root)
    commit:SHA            the commit exists;  commit:SHA@BRANCH  it is on that branch
    branch:NAME           the local branch exists
    q:Q39                 the owner answered Q39 ("**Owner answer Q39" in QUESTIONS.md or "## D-OWNER-Q39" in DECISIONS.md)
    pr:#N or pr:BRANCH    the GitHub PR exists (head branch BRANCH);  pr:#N:closed  in that state (open, closed, merged)
    gate:G5:PASSED        that row of GATE_STATUS.tsv has that state
- note: free text, one line; not progress (the supervisor ignores it).

  indi_flight/plan.py              the plan as text, with the check of every DONE leaf
  indi_flight/plan.py --verified   ids of the DONE/FAILED leaves whose evidence holds, one per line (the supervisor's
                                   progress measure)
"""
import json
import os
import re
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PLAN = os.path.join(HERE, "PLAN.tsv")
STATES = ("TODO", "ACTIVE", "DONE", "FAILED", "SKIPPED", "WAITING OWNER")


def _read(path):
    try:
        with open(path, errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def _git(*args, timeout=10):
    try:
        r = subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout
    except (OSError, subprocess.SubprocessError):
        return 1, ""


def load(path=PLAN):
    """[dict(id, title, state, evidence, note)] in file order."""
    rows = []
    for line in _read(path).splitlines()[1:]:
        f = line.split("\t") + [""] * 5
        if f[0].strip() and not f[0].startswith("#"):
            st = f[2].strip().upper()
            rows.append(dict(id=f[0].strip(), title=f[1].strip(), state=st if st in STATES else st or "TODO",
                             evidence=f[3].strip(), note=f[4].strip()))
    # a missing parent (e.g. P6.G5 when only its rows P6.G5.x are written) is added, titled by its id
    have = {r["id"] for r in rows}
    for r in list(rows):
        p = parent(r["id"])
        while p and p not in have:
            have.add(p)
            rows.append(dict(id=p, title=p.rsplit(".", 1)[-1], state="TODO", evidence="", note=""))
            p = parent(p)
    return rows


def parent(i):
    return i.rsplit(".", 1)[0] if "." in i else None


def leaves(rows):
    ids = {r["id"] for r in rows}
    has_kids = {parent(i) for i in ids}
    return [r for r in rows if r["id"] not in has_kids]


# --- GitHub, read with gh; slow, so cached and refreshable in the background --------------------------------------

def repo_slug():
    rc, out = _git("remote", "get-url", "origin")
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", out.strip()) if rc == 0 else None
    return m[1] if m else None


class GitHub:
    """PRs of the origin repository and the ids of their top-level comments; refresh() blocks, start() runs it in a
    thread every `period` seconds. Fields are None until the first successful read."""

    def __init__(self, period=300):
        self.slug, self.period = repo_slug(), period
        self.prs = None          # [dict(number, state, head, base, title, url)]
        self.comments = {}       # PR number -> set of comment ids
        self.t = 0
        self._thread = None

    def _gh(self, *args):
        r = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=20)
        if r.returncode:
            raise subprocess.SubprocessError(r.stderr)
        return r.stdout

    def refresh(self):
        if not self.slug:
            return
        try:
            prs = json.loads(self._gh("pr", "list", "--repo", self.slug, "--state", "all", "--limit", "30", "--json",
                                      "number,state,headRefName,baseRefName,title,url"))
            self.prs = [dict(number=p["number"], state=p["state"].lower(), head=p["headRefName"],
                             base=p["baseRefName"], title=p["title"], url=p["url"]) for p in prs]
            for p in self.prs:
                if p["state"] != "open":
                    continue
                ids = set()
                for ep in (f"pulls/{p['number']}/comments", f"issues/{p['number']}/comments",
                           f"pulls/{p['number']}/reviews"):
                    ids |= set(self._gh("api", "--paginate", f"repos/{self.slug}/{ep}", "--jq",
                                        '.[] | select((.body // "") != "" and (.in_reply_to_id == null)) | .id').split())
                self.comments[p["number"]] = ids
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            pass
        self.t = time.time()

    def start(self):
        def loop():
            while True:
                self.refresh()
                time.sleep(self.period)
        if not self._thread:
            self._thread = threading.Thread(target=loop, daemon=True)
            self._thread.start()

    def find(self, ref):
        """The PR named '#N' or by its head branch (the most recent one), or None."""
        if self.prs is None:
            return None
        m = re.fullmatch(r"#?(\d+)", ref)
        hits = [p for p in self.prs if (m and p["number"] == int(m[1])) or p["head"] == ref]
        return max(hits, key=lambda p: p["number"]) if hits else None


# --- evidence ------------------------------------------------------------------------------------------------------

class Checker:
    """check(evidence) -> (ok: True/False/None, [(piece, ok, why)]); None = cannot tell yet (GitHub not read)."""

    def __init__(self, github=None):
        self.gh = github
        self._cache = {}

    def _memo(self, key, fn, ttl=20):
        v = self._cache.get(key)
        if v and time.time() - v[0] < ttl:
            return v[1]
        r = fn()
        self._cache[key] = (time.time(), r)
        return r

    def piece(self, p):
        kind, _, arg = p.partition(":")
        kind, arg = kind.strip().lower(), arg.strip()
        if kind == "file":
            ok = any(os.path.exists(os.path.join(b, arg)) for b in (HERE, REPO))
            return ok, "" if ok else "missing"
        if kind == "commit":
            sha, _, br = arg.partition("@")
            if self._memo(("c", sha), lambda: _git("cat-file", "-e", f"{sha}^{{commit}}")[0]) != 0:
                return False, "unknown commit"
            if br and self._memo(("a", sha, br), lambda: _git("merge-base", "--is-ancestor", sha, br)[0]) != 0:
                return False, f"not on {br}"
            return True, ""
        if kind == "branch":
            ok = self._memo(("b", arg), lambda: _git("rev-parse", "--verify", "-q", f"refs/heads/{arg}")[0]) == 0
            return ok, "" if ok else "no such branch"
        if kind == "q":
            q = arg.upper()
            ok = bool(re.search(rf"\*\*Owner answer {q}\b", _read(os.path.join(HERE, "QUESTIONS.md"))) or
                      re.search(rf"^## D-OWNER-{q}\b", _read(os.path.join(HERE, "DECISIONS.md")), re.M))
            return ok, "" if ok else "not answered"
        if kind == "pr":
            ref, _, want = arg.partition(":")
            if self.gh is None or self.gh.prs is None:
                return None, "GitHub not read yet"
            pr = self.gh.find(ref)
            if not pr:
                return False, "no such PR"
            if want and pr["state"] != want.lower():
                return False, f"#{pr['number']} is {pr['state']}"
            return True, f"#{pr['number']}"
        if kind == "gate":
            g, _, want = arg.partition(":")
            for line in _read(os.path.join(HERE, "GATE_STATUS.tsv")).splitlines()[1:]:
                f = line.split("\t")
                if f[0] == g:
                    ok = not want or f[1].strip().upper() == want.upper()
                    return ok, "" if ok else f[1].strip()
            return False, "no such gate row"
        return False, f"unknown evidence kind '{kind}'"

    def check(self, evidence):
        parts = [p.strip() for p in evidence.split(";") if p.strip()]
        if not parts:
            return False, [("(none)", False, "no evidence given")]
        res = [(p, *self.piece(p)) for p in parts]
        oks = [r[1] for r in res]
        return (False if False in oks else None if None in oks else True), res


def status(rows, checker):
    """{id: 'done' | 'failed' | 'unverified' | 'pending' | state} for every leaf: 'done'/'failed' = DONE/FAILED and
    evidence verified, 'unverified' = DONE/FAILED but a piece fails, 'pending' = GitHub not read yet."""
    out = {}
    for r in leaves(rows):
        if r["state"] not in ("DONE", "FAILED"):
            out[r["id"]] = r["state"]
            continue
        ok, _ = checker.check(r["evidence"])
        out[r["id"]] = r["state"].lower() if ok else "pending" if ok is None else "unverified"
    return out


def progress(rows, st, prefix):
    """(done, total) over the leaves under prefix (SKIPPED leaves left out)."""
    ls = [i for i in st if (i == prefix or i.startswith(prefix + ".")) and st[i] != "SKIPPED"]
    return sum(1 for i in ls if st[i] == "done"), len(ls)


def main():
    gh = GitHub()
    rows = load()
    if not rows:
        sys.exit(f"no rows in {PLAN}")
    if any(r["state"] in ("DONE", "FAILED") and "pr:" in r["evidence"] for r in rows):
        gh.refresh()
    ck = Checker(gh)
    st = status(rows, ck)
    if sys.argv[1:] == ["--verified"]:
        print("\n".join(i for i, s in st.items() if s in ("done", "failed")))
        return
    for r in rows:
        depth = r["id"].count(".")
        d, t = progress(rows, st, r["id"])
        mark = {"done": "✔", "failed": "✘", "unverified": "⚠", "pending": "?"}.get(st.get(r["id"]), "")
        print(f"{'  ' * depth}{r['id']:<10} {r['state']:<13} {d}/{t} {mark} {r['title']}")
        if st.get(r["id"]) in ("unverified", "pending"):
            for p, ok, why in ck.check(r["evidence"])[1]:
                if not ok:
                    print(f"{'  ' * depth}           {p}: {why}")


if __name__ == "__main__":
    main()
