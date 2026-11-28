"""Independent re-derivation of the integer payoff tables (Claude external audit, Phase 2).

Closes the standing audit weakness: the tables behind N19-N31 had only ever been checked
by structural invariants, never re-derived by a separate path.

This file imports NOTHING from the judgement package or from any round12/round13 task
module. The toy rules (deck, legality, trick resolution, hook, exact-hit scoring), the key
decoder, the structural-world enumeration and the fixed target-aware continuation are all
written here from the published specification, and the resulting integer tables are diffed
against the stored arrays.

Usage: python -I -B rederive_payoffs.py <out.json> [--n22] [--n12 K] [--n31 K] [--n27 K]
"""
import json, sys, time, random
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import numpy as np

ENG = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine")
R12 = ENG / "experiments/round12"
R13 = ENG / "experiments/round13"
problems = []


def P(m):
    problems.append(m)
    print("PROBLEM:", m, flush=True)


# ------------------------------------------------------------------ the rules
class Toy:
    """Toy Judgement rules, written from the published specification:
    deck of S suits x R ranks, card c = s*R + r with higher r stronger; trump suit or -1;
    n cards each to N=4 seats; dealer = seat N-1 and may not make sum(bids) == n;
    seat 0 leads trick 1 and each trick winner leads the next; must follow suit, else free;
    a trick goes to the highest trump, else the highest card of the led suit;
    a seat scores 10 + bid when its tricks equal its bid, and 0 otherwise."""

    def __init__(self, S, R, n, trump, N=4, hit_base=10):
        self.S, self.R, self.n, self.trump, self.N, self.hit_base = S, R, n, trump, N, hit_base
        self.deck = tuple(range(S * R))

    def __hash__(self):
        return hash((self.S, self.R, self.n, self.trump, self.N))

    def __eq__(self, o):
        return (self.S, self.R, self.n, self.trump, self.N) == (o.S, o.R, o.n, o.trump, o.N)

    def suit(self, c):
        return c // self.R

    def rank(self, c):
        return c % self.R

    def legal(self, left, trick):
        if trick:
            led = self.suit(trick[0][1])
            f = [c for c in left if self.suit(c) == led]
            if f:
                return f
        return list(left)

    def beats(self, c, w, led):
        """Does c beat the currently winning card w in a trick led in suit led?"""
        sc, sw = self.suit(c), self.suit(w)
        if sc == sw:
            return c > w
        return self.trump != -1 and sc == self.trump

    def winner(self, trick):
        led = self.suit(trick[0][1])
        ws, wc = trick[0]
        for s, c in trick[1:]:
            if self.beats(c, wc, led):
                ws, wc = s, c
        return ws

    def hook_ok(self, bids):
        return not (len(bids) == self.N and sum(bids) == self.n)

    def score(self, bid, won):
        return self.hit_base + bid if bid == won else 0

    def walk(self, hands, hist):
        """Replay the public sequence. Returns (left, bids, trick, leader, tricks, to_move)."""
        N = self.N
        bids = list(hist[:N])
        left = [list(h) for h in hands] if hands is not None else None
        tricks = [0] * N
        trick, leader = [], 0
        for c in hist[N:]:
            s = (leader + len(trick)) % N
            if left is not None:
                if c not in self.legal(left[s], trick):
                    P(f"illegal card {c} in history for seat {s}")
                left[s].remove(c)
            trick.append((s, c))
            if len(trick) == N:
                leader = self.winner(trick)
                tricks[leader] += 1
                trick = []
        to_move = len(hist) if len(hist) < N else (leader + len(trick)) % N
        return left, bids, trick, leader, tricks, to_move


# ------------------------------------------------- the fixed TA continuation
def val(g, c):
    return g.rank(c) + (g.R if g.trump != -1 and g.suit(c) == g.trump else 0)


def voids_from(g, play_hist):
    N = g.N
    v = [set() for _ in range(N)]
    trick, leader = [], 0
    for c in play_hist:
        s = (leader + len(trick)) % N
        if trick and g.suit(c) != g.suit(trick[0][1]):
            v[s].add(g.suit(trick[0][1]))
        trick.append((s, c))
        if len(trick) == N:
            leader = g.winner(trick)
            trick = []
    return v


@lru_cache(maxsize=None)
def pwin(g, p, hand, play_hist):
    """P(the played card takes this trick) over hidden deals uniform on the seats'
    remaining holdings consistent with the observed voids, assuming every later seat
    that can beat the card does so. Written from the published TA specification."""
    N, n = g.N, g.n
    played = set(play_hist)
    left = [c for c in hand if c not in played]
    # cards already played per seat, and the current trick
    cnt = [0] * N
    trick, leader = [], 0
    for c in play_hist:
        s = (leader + len(trick)) % N
        cnt[s] += 1
        trick.append((s, c))
        if len(trick) == N:
            leader = g.winner(trick)
            trick = []
    vd = voids_from(g, play_hist)
    unseen = [c for c in g.deck if c not in played and c not in hand]
    others = [q for q in range(N) if q != p]
    worlds = []

    def rec(i, rest, acc):
        if i == len(others):
            worlds.append(dict(acc))
            return
        q = others[i]
        for h in combinations(rest, n - cnt[q]):
            if any(g.suit(c) in vd[q] for c in h):
                continue
            hs = set(h)
            acc[q] = list(h)
            rec(i + 1, [c for c in rest if c not in hs], acc)
        acc.pop(q, None)
    rec(0, unseen, {})
    legal = g.legal(left, trick)
    later = [(p + i) % N for i in range(1, N - len(trick))]
    out = {}
    for c in legal:
        led = g.suit(trick[0][1]) if trick else g.suit(c)
        if trick:
            w0 = trick[0][1]
            for _, x in trick[1:]:
                if g.beats(x, w0, led):
                    w0 = x
            if not g.beats(c, w0, led):
                out[c] = 0.0
                continue
        tr2 = list(trick) + [(p, c)]
        wins = 0
        for wd in worlds:
            if not any(any(g.beats(x, c, led) for x in g.legal(wd[q], tr2)) for q in later):
                wins += 1
        out[c] = wins / len(worlds)
    return out


def ta_card(g, p, hand, hist):
    """The fixed target-aware card rule, from the published specification."""
    N = g.N
    _, bids, trick, _, tricks, _ = g.walk(None, hist)
    left = [c for c in hand if c not in hist[N:]]
    legal = g.legal(left, trick)
    need, r = bids[p] - tricks[p], len(left)
    pw = pwin(g, p, tuple(hand), tuple(hist[N:]))

    def cheap(cs):
        return min(cs, key=lambda c: (val(g, c), c))

    def dear(cs):
        return max(cs, key=lambda c: (val(g, c), -c))
    if 0 < need <= r:
        sure = [c for c in legal if pw[c] >= 1.0]
        if sure:
            return cheap(sure)
        best = max(pw[c] for c in legal)
        if trick:
            if best > 0:
                return cheap([c for c in legal if pw[c] >= best - 0.1])
            return cheap(legal)
        return cheap([c for c in legal if pw[c] >= best])
    if need == 0:
        lose = [c for c in legal if pw[c] <= 0.0]
        if lose:
            return dear(lose)
        m = min(pw[c] for c in legal)
        return cheap([c for c in legal if pw[c] <= m])
    return cheap(legal)


def payoff(g, hands, hero, hist, action):
    """The hero's integer score after taking `action` here and letting the fixed
    private TA continuation finish the round."""
    h = tuple(hist) + (int(action),)
    while len(h) < g.N + g.N * g.n:
        left, _, trick, _, _, p = g.walk(hands, h)
        legal = g.legal(left[p], trick)
        c = legal[0] if len(legal) == 1 else ta_card(g, p, hands[p], h)
        if c not in legal:
            P("TA returned an illegal card")
        h += (int(c),)
    _, bids, _, _, won, _ = g.walk(hands, h)
    return g.score(bids[hero], won[hero])


# --------------------------------------------------------- keys and worlds
def game_of(tag):
    S = 2 if tag.startswith("S2") else 3
    n = 2 if tag.startswith("S2") else 3
    return Toy(S=S, R=4, n=n, trump=(0 if tag.endswith("t0") else -1))


def decode(raw):
    """20-byte private key: seat, history length, 12-bit own-hand mask, then the history."""
    b = bytes(raw).ljust(20, b"\0")
    seat, L = b[0], b[1]
    mask = int.from_bytes(b[2:4], "little")
    return seat, tuple(c for c in range(12) if (mask >> c) & 1), tuple(b[4:4 + L])


def structural_worlds(g, seat, hand, hist):
    """Every assignment of the unseen cards to the opponents that is consistent with
    the hero's own hand, the cards already played and the observed voids."""
    N = g.N
    played = [[] for _ in range(N)]
    trick, leader = [], 0
    vd = voids_from(g, hist[N:])
    for c in hist[N:]:
        s = (leader + len(trick)) % N
        played[s].append(c)
        trick.append((s, c))
        if len(trick) == N:
            leader = g.winner(trick)
            trick = []
    actor = (leader + len(trick)) % N
    assert actor == seat, (actor, seat)
    unknown = tuple(c for c in g.deck if c not in hand and c not in hist[N:])
    opps = [(seat + k) % N for k in range(1, N)]
    caps = [g.n - len(played[p]) for p in opps]
    out = []

    def rec(j, rest, acc):
        if j == len(opps):
            hands = [None] * N
            hands[seat] = tuple(hand)
            for p, h in zip(opps, acc):
                hands[p] = tuple(sorted(played[p] + list(h)))
            out.append(tuple(hands))
            return
        q = opps[j]
        for h in combinations(rest, caps[j]):
            if any(g.suit(c) in vd[q] for c in h):
                continue
            rec(j + 1, tuple(c for c in rest if c not in h), acc + [h])
    rec(0, unknown, [])
    return out, opps


# ------------------------------------------------------------------ checks
def check_table(tag, kid, stored_Q, stored_actions, stored_hands=None, stored_owners=None,
                stored_unseen=None, key=None, label=""):
    g = game_of(tag)
    seat, hand, hist = decode(key)
    worlds, opps = structural_worlds(g, seat, hand, hist)
    if len(worlds) != stored_Q.shape[0]:
        P(f"{label} {tag}/{kid}: {len(worlds)} structural worlds, stored table has {stored_Q.shape[0]} rows")
        return None
    if stored_hands is not None:
        mine = np.array([[list(h) for h in w] for w in worlds], np.uint8)
        if not np.array_equal(mine, np.asarray(stored_hands, np.uint8)):
            P(f"{label} {tag}/{kid}: my structural world list differs from the stored hands")
    left, _, trick, _, _, p0 = g.walk(worlds[0], hist)
    acts = g.legal(left[seat], trick)
    if list(map(int, stored_actions)) != list(map(int, acts)):
        P(f"{label} {tag}/{kid}: actions {list(stored_actions)} != mine {acts}")
        return None
    if stored_unseen is not None:
        un = [c for c in g.deck if c not in hand and c not in hist[g.N:]]
        if list(map(int, stored_unseen)) != un:
            P(f"{label} {tag}/{kid}: unseen {list(stored_unseen)} != mine {un}")
    if stored_owners is not None:
        own = np.array([[next(k for k, q in enumerate(opps) if c in w[q])
                         for c in [c for c in g.deck if c not in hand and c not in hist[g.N:]]]
                        for w in worlds], np.uint8)
        if not np.array_equal(own, np.asarray(stored_owners, np.uint8)):
            P(f"{label} {tag}/{kid}: owner matrix differs")
    mine = np.array([[payoff(g, w, seat, hist, a) for a in acts] for w in worlds], np.int64)
    pwin.cache_clear()
    bad = int(np.sum(mine != np.asarray(stored_Q, np.int64)))
    if bad:
        w, a = np.argwhere(mine != np.asarray(stored_Q, np.int64))[0]
        P(f"{label} {tag}/{kid}: {bad} payoff entries differ, e.g. world {w} action {a}: "
          f"mine {mine[w,a]} stored {stored_Q[w,a]}")
    return mine.size, bad


def main():
    out_path = Path(sys.argv[1])
    args = sys.argv[2:]
    want = {a.lstrip("-").split("=")[0]: a for a in args}
    totals = {}

    # ---------------- N22: the 64 multi-step contexts and their 113,060 payoffs
    if "n22" in want:
        t0 = time.time()
        ent = cells = 0
        done = 0
        sel = json.loads((R13 / "N22/results/selection.json").read_text())
        for tag in ("S3R4n3_t0", "S3R4n3_t-1"):
            for kid in sorted(sel[tag]["indices"]):
                f = R13 / "N22/results" / tag / f"{kid:07d}.npz"
                if not f.exists():
                    P(f"N22 {tag}/{kid}: missing npz")
                    continue
                z = np.load(f)
                r = check_table(tag, kid, z["Q"], z["actions"], z["hands"], z["owners"],
                                z["unseen"], key_of(tag, kid), "N22")
                if r:
                    ent += r[0]; cells += r[1]
                done += 1
                print(f"  N22 {tag}/{kid}: {ent} entries, {cells} differ, {time.time()-t0:.0f}s", flush=True)
        totals["N22"] = {"contexts": done, "entries": ent, "mismatches": cells,
                         "seconds": time.time() - t0}

    # ---------------- N27: the broader selected population
    if "n27" in want:
        t0 = time.time(); ent = cells = done = 0
        for stage in ("screen", "confirmation"):
            for tag in ("S3R4n3_t0", "S3R4n3_t-1"):
                for f in sorted((R13 / "N27/results" / stage / tag).glob("*.npz")):
                    kid = int(f.stem)
                    z = np.load(f)
                    r = check_table(tag, kid, z["Q"], z["actions"], z["hands"], z["owners"],
                                    z["unseen"], key_of(tag, kid), f"N27/{stage}")
                    if r:
                        ent += r[0]; cells += r[1]
                    done += 1
                    if done % 16 == 0:
                        print(f"  N27 {done} tables, {ent} entries, {cells} differ, {time.time()-t0:.0f}s", flush=True)
        totals["N27"] = {"tables": done, "entries": ent, "mismatches": cells, "seconds": time.time() - t0}

    # ---------------- N12: the two-action tables behind N19/N20/N21
    if "n12" in want:
        t0 = time.time(); ent = cells = done = 0
        lim = int(want["n12"].split("=")[1]) if "=" in want["n12"] else None
        for tag in ("S2R4n2_t0", "S2R4n2_t-1", "S3R4n3_t0", "S3R4n3_t-1"):
            fs = sorted((R12 / "N12/results" / tag).glob("*.npz"))
            if lim:
                fs = random.Random(20261128).sample(fs, min(lim, len(fs)))
            for f in fs:
                kid = int(f.stem)
                z = np.load(f)
                def as_bytes20(x):
                    pad = bytes(np.asarray(x).tobytes()).ljust(20, bytes([0]))[:20]
                    return np.frombuffer(pad, np.uint8)
                if "key" in z.files and not np.array_equal(as_bytes20(z["key"]),
                                                           as_bytes20(key_of(tag, kid))):
                    P(f"N12 {tag}/{kid}: stored key differs from the frozen N2 corpus key")
                r = check_table(tag, kid, z["Q"], z["actions"], z["hands"], None, None,
                                key_of(tag, kid), "N12")
                if r:
                    ent += r[0]; cells += r[1]
                done += 1
                if done % 100 == 0:
                    print(f"  N12 {done} tables, {ent} entries, {cells} differ, {time.time()-t0:.0f}s", flush=True)
        totals["N12"] = {"tables": done, "entries": ent, "mismatches": cells, "seconds": time.time() - t0}

    # ---------------- N31: the held learner-evaluation tables
    if "n31" in want:
        t0 = time.time(); ent = cells = done = 0
        lim = int(want["n31"].split("=")[1]) if "=" in want["n31"] else None
        sel = json.loads((R13 / "N31/results/selection.json").read_text())
        tag = "S3R4n3_t-1"
        for stage in ("screen", "confirmation"):
            kids = [r["kid"] for r in sel[stage]]
            if lim:
                kids = random.Random(20261128).sample(kids, min(lim, len(kids)))
            for kid in kids:
                z = np.load(R13 / "N31/results/data" / stage / f"{kid:07d}.npz")
                r = check_table(tag, kid, z["Q"], z["actions"], None, z["owners"],
                                z["unseen"], key_of(tag, kid), f"N31/{stage}")
                if r:
                    ent += r[0]; cells += r[1]
                done += 1
                if done % 25 == 0:
                    print(f"  N31 {done} tables, {ent} entries, {cells} differ, {time.time()-t0:.0f}s", flush=True)
        totals["N31"] = {"tables": done, "entries": ent, "mismatches": cells, "seconds": time.time() - t0}
    out_path.write_text(json.dumps({"totals": totals, "problems": problems,
                                    "n_problems": len(problems)}, indent=1))
    print(json.dumps(totals, indent=1))
    print("TOTAL PROBLEMS:", len(problems))


_KEYS = {}


def key_of(tag, kid):
    """The frozen private key for this context, from round12/N2's posterior supports."""
    if tag not in _KEYS:
        with np.load(R12 / "N2/results" / tag / "posterior_supports.npz") as z:
            _KEYS[tag] = z["keys"]
    return _KEYS[tag][kid]


if __name__ == "__main__":
    main()
