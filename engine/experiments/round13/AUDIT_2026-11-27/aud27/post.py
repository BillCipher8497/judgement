"""Posterior identity check: N27 posterior world sets vs the frozen N2 support_deal_index (own deal enumeration)."""
import json
from itertools import combinations
from pathlib import Path
import numpy as np
ROOT = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments")
N27 = ROOT / "round13/N27/results"
TAGS = ["S3R4n3_t0", "S3R4n3_t-1"]

def deals(deck, n, hands=()):
    if len(hands) == 3:
        yield hands + (tuple(deck),); return
    for hand in combinations(deck, n):
        taken = set(hand)
        yield from deals(tuple(c for c in deck if c not in taken), n, hands + (tuple(hand),))

ALL = list(deals(tuple(range(12)), 3)); assert len(ALL) == 369600
sel = json.loads((N27 / "selection.json").read_text())
ok = 0
for tag in TAGS:
    z = np.load(ROOT / "round12/N2/results" / tag / "posterior_supports.npz")
    off, idx = z["support_offset"], z["support_deal_index"]
    for stage in ("screen", "confirmation"):
        for kid in sel[stage][tag]["indices"]:
            t = np.load(N27 / stage / tag / f"{kid:07d}.npz")
            hero = int(t["hero"])
            worlds = {tuple(tuple(sorted(map(int, h))) for h in w): i for i, w in enumerate(t["hands"])}
            sup = [ALL[int(d)] for d in idx[off[kid]:off[kid + 1]]]
            mine = sorted(worlds[tuple(tuple(sorted(h)) for h in d)] for d in sup)
            assert len(set(mine)) == len(mine) and mine == sorted(t["posterior"].tolist()), (stage, tag, kid)
            ok += 1
print("posterior sets identical to frozen N2 support for", ok, "contexts")
