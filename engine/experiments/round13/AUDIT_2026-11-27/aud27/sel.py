"""Independent N27 selection audit: freeze order, exclusions, eligibility, RNG, freshness."""
import json, hashlib, os, sys
from pathlib import Path
import numpy as np
ROOT = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments")
N27 = ROOT / "round13/N27/results"
TAGS = ["S3R4n3_t0", "S3R4n3_t-1"]
BASES = {"screen": 2470000000, "confirmation": 2480000000}
DOMAIN = 0x4E57
R = 4

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

freeze = json.loads((N27 / "selection_freeze.json").read_text())
assert sha(N27 / "selection.json") == freeze["selection_sha256"]
assert sha(N27 / "population.json") == freeze["population_sha256"]
sel = json.loads((N27 / "selection.json").read_text())
pop = json.loads((N27 / "population.json").read_text())
print("freeze utc", freeze["utc"])

# mtime ordering: every table/fit/certificate written after the selection freeze file
tfreeze = os.path.getmtime(N27 / "selection_freeze.json")
first = {}
for kind in (".npz", "_fit.json", "_certificate.json"):
    ts = [os.path.getmtime(p) for p in N27.glob("*/*/*" + kind)]
    first[kind] = (len(ts), min(ts) - tfreeze)
print("n files and earliest-minus-freeze seconds:", first)
assert all(v[1] > 0 for v in first.values())

# prior keys: N22/N24/N25 file stems
prior = {}
for t in ("N22", "N24", "N25"):
    for tag in TAGS:
        prior.setdefault(tag, set()).update(int(p.stem.split("_")[0]) for p in (ROOT / "round13" / t / "results" / tag).glob("*.json") if p.stem[:7].isdigit())
print("prior N22/N24/N25 key counts", {k: len(v) for k, v in prior.items()})

for ti, tag in enumerate(TAGS):
    z = np.load(ROOT / "round12/N2/results" / tag / "posterior_supports.npz")
    keys, reach = z["keys"], z["reach_count"]
    n11 = set(json.loads((ROOT / "round12/N11/results" / tag / "selection.json").read_text())["indices"])
    n6 = {int(p.stem) for p in (ROOT / "round12/N6/results" / tag).glob("*.json") if p.stem.isdigit()}
    excl = n11 | n6
    assert sorted(excl) == pop[tag]["excluded"], tag
    assert prior[tag] <= excl, ("prior not excluded", sorted(prior[tag] - excl)[:5])
    groups = {str(a): [] for a in range(4)}
    for kid in range(len(keys)):
        if kid in excl or reach[kid] < 2: continue
        raw = bytes(keys[kid]).ljust(20, b"\0"); seat, L = raw[0], raw[1]
        mask = int.from_bytes(raw[2:4], "little"); hist = raw[4:4 + L]
        hand = [c for c in range(12) if mask >> c & 1]
        plays = list(hist[4:])
        if len(hand) != 3 or len(plays) != seat: continue  # seat0 leads trick1: hero's first-trick turn
        if plays:
            led = plays[0] // R; follow = [c for c in hand if c // R == led]
            nleg = len(follow) or len(hand)
        else: nleg = len(hand)
        if nleg >= 2: groups[str(seat)].append(kid)
    assert groups == pop[tag]["eligible_by_actor"], tag
    print(tag, "eligible", {a: len(v) for a, v in groups.items()}, "excluded", len(excl), "(N11", len(n11), "N6", len(n6), ")")
    used = set()
    for stage, base in BASES.items():
        allids = []
        for a in range(4):
            avail = [i for i in groups[str(a)] if i not in used]
            addr = [base, DOMAIN, ti, a]
            draw = [int(x) for x in np.random.default_rng(addr).choice(avail, 16, replace=False)]
            saved = sel[stage][tag]["by_actor"][str(a)]
            assert saved["indices"] == draw and saved["address"] == addr, (stage, tag, a)
            used.update(draw); allids += draw
        assert sel[stage][tag]["indices"] == allids
        assert len(set(allids)) == 64 and not (set(allids) & excl) and not (set(allids) & prior[tag])
        files = {int(p.stem) for p in (N27 / stage / tag).glob("*.npz")}
        assert files == set(allids)
    s, c = set(sel["screen"][tag]["indices"]), set(sel["confirmation"][tag]["indices"])
    assert not (s & c)
    print(tag, "RNG reproduced; screen/confirm disjoint; disjoint from N11/N6/N22/N24/N25")
print("SELECTION AUDIT PASS")
