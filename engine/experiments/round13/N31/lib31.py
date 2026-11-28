"""N31 data layer (Claude). Read-only reuse of frozen N22/N20/N9/N2 helpers; edits nothing.

Per key: observable features (80 dims), the structural world list F_k as owners (|F|x9, owner index 0..2 for
the 3 opponents (hero+1..3)), the unseen card ids (9), the exact posterior indices (uniform on reaching worlds),
legal actions, and (held keys only) the integer payoff table Q (|F| x |A|) from the frozen N22 rollout.
"""
import os
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time, hashlib
from pathlib import Path

TASK = Path(__file__).resolve().parent
R13 = TASK.parent
sys.path.insert(0, str(R13 / "N22"))
import study22 as W  # noqa: E402
S = W.S
np = S.B.np
TAG = "S3R4n3_t-1"
SPLIT_BASE, OPT_BASE, DOMAIN = 2580000000, 2590000000, 0x4E5F
CAPS = {"train": 8000, "validation": 1000, "screen": 1024, "confirmation": 1024}
NF = 80
MAXW = 1680


def stamp():
    return S.stamp()


def check():
    assert time.time() < float(os.environ["JUDGEMENT_JOB_DEADLINE"]), "N31 hard stop"


def log(msg):
    with (TASK / "STATUS.txt").open("a", encoding="utf-8") as f:
        f.write(stamp() + " " + msg + "\n")
    print(msg, flush=True)


def save(p, d):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    t = p.with_suffix(".tmp"); t.write_text(json.dumps(d, indent=1)); t.replace(p)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def excluded_ids():
    ex = set()
    r12 = S.ROUND12
    ex |= set(json.loads((r12 / "N11/results" / TAG / "selection.json").read_text())["indices"])
    ex |= {int(p.stem) for p in (r12 / "N6/results" / TAG).glob("*.json") if p.stem.isdigit()}
    sel22 = json.loads((R13 / "N22/results/selection.json").read_text())[TAG]
    ex |= {int(i) for row in sel22["by_actor"].values() for i in row}
    sel27 = json.loads((R13 / "N27/results/selection.json").read_text())
    for stage in sel27.values():
        ex |= set(stage[TAG]["indices"])
    return ex  # N24/N25 use N22's 64; N29 uses N27's witnesses


def eligible(data):
    from reference import legal
    g = S.B.game(TAG)
    ex = excluded_ids()
    out = []
    for kid, key in enumerate(data["keys"]):
        if kid in ex or data["reach_count"][kid] < 2:
            continue
        actor, hand, hist = S.B.decode(key)
        if len(hist) - 4 != actor:
            continue
        trick = list(enumerate(hist[4:]))
        if len(legal(g, hand, trick)) >= 2:
            out.append(kid)
    return out, sorted(ex)


def hand_hash(hand):
    h = hashlib.sha256(json.dumps([SPLIT_BASE, DOMAIN, list(map(int, hand))]).encode()).digest()
    return int.from_bytes(h[:8], "big") / 2 ** 64


def priority(kid):
    return int(hashlib.sha256(json.dumps([SPLIT_BASE, DOMAIN, 1, int(kid)]).encode()).hexdigest()[:12], 16)


def split_of(u):
    return "train" if u < .7 else "validation" if u < .8 else "screen" if u < .9 else "confirmation"


def features(key):
    actor, hand, hist = S.B.decode(key)
    x = np.zeros(NF)
    x[actor] = 1
    for c in hand:
        x[4 + c] = 1
    for seat in range(4):
        x[16 + 4 * seat + min(int(hist[seat]), 3)] = 1
    for seat, c in enumerate(hist[4:]):
        x[32 + 12 * seat + int(c)] = 1
    return x


def selection(data):
    elig, ex = eligible(data)
    byhand = {}
    for kid in elig:
        _, hand, _ = S.B.decode(data["keys"][kid])
        u = hand_hash(hand)
        byhand.setdefault((u, tuple(hand)), []).append(kid)
    sets = {s: [] for s in CAPS}
    for (u, hand), kids in byhand.items():
        sets[split_of(u)].extend((priority(k), k, list(hand)) for k in kids)
    chosen = {}
    for s, rows in sets.items():
        rows.sort()
        chosen[s] = [{"kid": int(k), "hand": h} for _, k, h in rows[:CAPS[s]]]
    meta = {s: {"eligible_in_split": len(sets[s]), "chosen": len(chosen[s]),
                "hands": len({tuple(r["hand"]) for r in chosen[s]})} for s in CAPS}
    return chosen, {"n_eligible": len(elig), "n_excluded_ids": len(ex), "splits": meta}


def build(kid, data, payoffs):
    s = W.structure(TAG, kid, data)
    rec = {"owners": s["owners"], "unseen": np.array(s["unseen"], np.int16), "posterior": s["posterior"],
           "actions": np.array(s["actions"], np.int16), "x": features(data["keys"][kid]), "hit": s["hit"]}
    if payoffs:
        rows = []
        for world in s["worlds"]:
            rows.append([W.rollout(s["game"], world, s["hero"], s["history"], a) for a in s["actions"]])
        W.clear_mid()
        rec["Q"] = np.array(rows, np.int16)
    return rec
