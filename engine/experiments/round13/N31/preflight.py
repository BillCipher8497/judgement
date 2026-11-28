"""N31 collision check: optimizer roots SeedSequence([2590000000, 0x4E5F, ord(arm), seed]) and their 5 child states
against every recorded seed root/state in engine/experiments; whole-integer tokens 2580000000/2590000000 via
git grep (tracked) plus untracked text files <=5MB. Writes results/preflight.json."""
import re, subprocess
from lib31 import *


def states(addr):
    ss = np.random.SeedSequence(addr)
    return [ss.generate_state(4).tobytes().hex()] + [s.generate_state(4).tobytes().hex() for s in ss.spawn(5)]


def main():
    out = TASK / "results"; out.mkdir(exist_ok=True)
    aa = [[OPT_BASE, DOMAIN, ord(a), s] for a in "ABC" for s in range(5)]
    ta = {tuple(a) for a in aa}; ts = {x for a in aa for x in states(a)}
    hexre = re.compile(r"^[0-9a-f]{32}$"); hits = []; ns = 0
    exp = S.B.ENGINE / "experiments"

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
    nf = 0
    for p in exp.rglob("*seed*"):
        if p.suffix not in (".json", ".jsonl") or TASK in p.parents:
            continue
        nf += 1
        if p.suffix == ".jsonl":
            for line in p.open(encoding="utf-8-sig"):
                if line.strip():
                    walk(json.loads(line), str(p))
        else:
            walk(json.loads(p.read_text(encoding="utf-8-sig")), str(p))
    root = S.B.ENGINE.parent
    toks = [str(SPLIT_BASE), str(OPT_BASE)]
    pat = r"(?<![0-9.])(?:" + "|".join(toks) + r")(?![0-9.])"
    gg = subprocess.run(["git", "-C", str(root), "grep", "-l", "-P", pat, "--", ".", ":(exclude)engine/experiments/round13/N31/**"], capture_output=True, text=True)
    assert gg.returncode in (0, 1), gg.stderr
    tok = [x for x in gg.stdout.splitlines() if x.strip()]
    cre = re.compile(pat); scanned = 0
    for rel in subprocess.run(["git", "-C", str(root), "ls-files", "--others", "--exclude-standard"], capture_output=True, text=True).stdout.splitlines():
        p = root / rel
        if TASK in p.parents or "Video Explanations" in rel or p.suffix.lower() not in (".py", ".md", ".txt", ".json", ".jsonl", ".csv"):
            continue
        try:
            if p.stat().st_size <= 5_000_000:
                scanned += 1
                if cre.search(p.read_text(encoding="utf-8", errors="ignore")):
                    tok.append(str(p))
        except OSError:
            pass
    rec = {"utc": stamp(), "split_base": SPLIT_BASE, "optimizer_base": OPT_BASE, "domain": DOMAIN, "roots": len(aa),
           "states": len(ts), "seed_files": nf, "prior_states": ns, "collisions": hits, "token_files": tok,
           "untracked_scanned": scanned, "pass": not hits and not tok}
    save(out / "preflight.json", rec); print(rec); assert rec["pass"]


if __name__ == "__main__":
    main()
