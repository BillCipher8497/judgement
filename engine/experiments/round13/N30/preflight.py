"""N30 seed-namespace collision check (pure Python; no ripgrep dependency).

1. Every reserved root address and its root+5 child SeedSequence states (lib23.states) are compared against
   every address / 32-hex state recorded in *seed*.json(l) files under engine/experiments.
2. Whole-integer base tokens 2550000000/2560000000/2570000000 are searched in all text files of the repo
   (excluding .git, N30 itself, and binary/data files).
Writes results/preflight.json and results/seed_addresses.jsonl; asserts pass.
"""
import re
from lib30 import *

TEXT = {".py", ".md", ".txt", ".json", ".jsonl", ".csv", ".ps1", ".sh", ".toml", ".cfg", ".yaml", ".yml"}


def main():
    out = TASK / "results"
    out.mkdir(exist_ok=True)
    aa = list(addresses())
    ta = {tuple(a) for a in aa}
    ts = {s for a in aa for s in states(a)}
    assert len(ts) == 6 * len(aa)
    hexre = re.compile(r"^[0-9a-f]{32}$")
    hits, na, ns, nfiles = [], 0, 0, 0

    def walk(v, name):
        nonlocal ns
        if isinstance(v, dict):
            for k, x in v.items():
                walk(k, name); walk(x, name)
        elif isinstance(v, list):
            if v and all(isinstance(x, int) for x in v) and tuple(v) in ta:
                hits.append({"file": name, "address": v})
            for x in v:
                walk(x, name)
        elif isinstance(v, str) and hexre.match(v):
            ns += 1
            if v in ts:
                hits.append({"file": name, "state": v})

    exp = L.ENGINE / "experiments"
    for p in exp.rglob("*seed*"):
        if p.suffix not in (".json", ".jsonl") or TASK in p.parents:
            continue
        nfiles += 1
        if p.suffix == ".jsonl":
            for line in p.open(encoding="utf-8-sig"):
                if not line.strip():
                    continue
                d = json.loads(line)
                a = d.get("address") if isinstance(d, dict) else None
                if a:
                    na += 1
                walk(d, str(p))
        else:
            walk(json.loads(p.read_text(encoding="utf-8-sig")), str(p))
    import subprocess
    toks = [str(b) for b in BASES.values()]
    pat = re.compile(r"(?<![0-9.])(?:" + "|".join(toks) + r")(?![0-9.])")
    gg = subprocess.run(["git", "-C", str(L.ROOT), "grep", "-l", "-P", r"(?<![0-9.])(?:" + "|".join(toks) + r")(?![0-9.])", "--", ".", ":(exclude)engine/experiments/round13/N30/**"],
                        capture_output=True, text=True)
    assert gg.returncode in (0, 1), gg.stderr
    token_files = [x for x in gg.stdout.splitlines() if x.strip()]
    ut = subprocess.run(["git", "-C", str(L.ROOT), "ls-files", "--others", "--exclude-standard"], capture_output=True, text=True).stdout.splitlines()
    scanned = 0
    for rel in ut:
        p = L.ROOT / rel
        if TASK in p.parents or p.suffix.lower() not in TEXT or "Video Explanations" in rel:
            continue
        try:
            if p.stat().st_size > 5_000_000:
                continue
            scanned += 1
            if pat.search(p.read_text(encoding="utf-8", errors="ignore")):
                token_files.append(str(p))
        except OSError:
            pass
    receipt = {"utc": stamp(), "bases": BASES, "domain": DOMAIN, "roots_reserved": len(aa), "states_reserved": len(ts),
               "seed_files_scanned": nfiles, "prior_addresses": na, "prior_states": ns, "collisions": hits,
               "untracked_text_files_scanned": scanned, "tracked_scan": "git grep -P over tracked tree", "integer_token_files": token_files,
               "pass": not hits and not token_files,
               "scope": "Known recorded repository roots/states and whole-integer base tokens; reserved, not all drawn."}
    save(out / "preflight.json", receipt)
    with (out / "seed_addresses.jsonl").open("w") as f:
        for a in aa:
            f.write(json.dumps({"address": a, "states": states(a)}) + "\n")
    print({k: v for k, v in receipt.items() if k not in ("integer_token_files",)}, receipt["integer_token_files"][:10], flush=True)
    assert receipt["pass"], "collision check failed"


if __name__ == "__main__":
    main()
