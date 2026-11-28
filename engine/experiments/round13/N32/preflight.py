"""N32 collision check, run before any N32 data, fit or seed draw.

Checks the split base 2600000000 and the optimizer base 2610000000, and the
optimizer roots SeedSequence([2610000000, 0x4E60, ord(arm), seed]) together with
their 5 child states, against:
  1. every recorded seed root and state in engine/experiments (*seed* JSON/JSONL);
  2. whole-integer occurrences of either base anywhere in the tracked tree
     (git grep) and in untracked text files up to 5 MB.
Self-contained: imports no task module. Writes results/preflight.json and
refuses to pass if anything matches.  python -B preflight.py
"""
import json, re, subprocess, hashlib, datetime
from pathlib import Path
import numpy as np

TASK = Path(__file__).resolve().parent
R13 = TASK.parent
ENGINE = R13.parents[1]
ROOT = ENGINE.parent
SPLIT_BASE, OPT_BASE, DOMAIN = 2600000000, 2610000000, 0x4E60
ARMS = "ABC"
SEEDS = 5


def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def child_states(addr):
    ss = np.random.SeedSequence(addr)
    return [ss.generate_state(4).tobytes().hex()] + [
        c.generate_state(4).tobytes().hex() for c in ss.spawn(SEEDS)]


def main():
    out = TASK / "results"
    out.mkdir(parents=True, exist_ok=True)
    addrs = [[OPT_BASE, DOMAIN, ord(a), s] for a in ARMS for s in range(SEEDS)]
    mine_addr = {tuple(a) for a in addrs}
    mine_state = {x for a in addrs for x in child_states(a)}

    hexre = re.compile(r"^[0-9a-f]{32}$")
    hits = []
    seen_states = 0
    seed_files = 0

    def walk(v, name):
        nonlocal seen_states
        if isinstance(v, dict):
            for k, x in v.items():
                walk(k, name)
                walk(x, name)
        elif isinstance(v, list):
            if v and all(isinstance(x, int) for x in v) and tuple(v) in mine_addr:
                hits.append({"file": name, "address": v})
            for x in v:
                walk(x, name)
        elif isinstance(v, str) and hexre.match(v):
            seen_states += 1
            if v in mine_state:
                hits.append({"file": name, "state": v})

    for p in (ENGINE / "experiments").rglob("*seed*"):
        if p.suffix not in (".json", ".jsonl") or TASK in p.parents:
            continue
        seed_files += 1
        try:
            if p.suffix == ".jsonl":
                for line in p.open(encoding="utf-8-sig"):
                    if line.strip():
                        walk(json.loads(line), str(p))
            else:
                walk(json.loads(p.read_text(encoding="utf-8-sig")), str(p))
        except (OSError, json.JSONDecodeError) as e:
            hits.append({"file": str(p), "unreadable": repr(e)})

    toks = [str(SPLIT_BASE), str(OPT_BASE)]
    pat = r"(?<![0-9.])(?:" + "|".join(toks) + r")(?![0-9.])"
    gg = subprocess.run(
        ["git", "-C", str(ROOT), "grep", "-l", "-P", pat, "--", ".",
         ":(exclude)engine/experiments/round13/N32/**"],
        capture_output=True, text=True)
    assert gg.returncode in (0, 1), gg.stderr
    token_files = [x for x in gg.stdout.splitlines() if x.strip()]

    cre = re.compile(pat)
    scanned = 0
    others = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--others", "--exclude-standard"],
        capture_output=True, text=True).stdout.splitlines()
    for rel in others:
        p = ROOT / rel
        if TASK in p.parents or "Video Explanations" in rel:
            continue
        if p.suffix.lower() not in (".py", ".md", ".txt", ".json", ".jsonl", ".csv"):
            continue
        try:
            if p.stat().st_size <= 5_000_000:
                scanned += 1
                if cre.search(p.read_text(encoding="utf-8", errors="ignore")):
                    token_files.append(str(p))
        except OSError:
            pass

    rec = {"utc": stamp(), "task": "N32", "split_base": SPLIT_BASE,
           "optimizer_base": OPT_BASE, "domain": DOMAIN,
           "roots_reserved": len(addrs), "states_reserved": len(mine_state),
           "seed_files_scanned": seed_files, "prior_states_seen": seen_states,
           "untracked_text_files_scanned": scanned,
           "collisions": hits, "integer_token_files": token_files,
           "pass": not hits and not token_files,
           "scope": ("Known recorded repository roots/states and whole-integer base "
                     "tokens; reserved, not drawn. No N32 data, fit or seed draw has "
                     "happened.")}
    (out / "preflight.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rec.items() if k != "collisions"}, indent=1))
    print("collisions:", hits[:5], "... total", len(hits))
    assert rec["pass"], "N32 collision check FAILED; nothing may run"


if __name__ == "__main__":
    main()
