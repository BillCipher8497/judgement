"""N30 — CPU-budgeted belief-in-search policy games (Claude, 2026-11-27).

New module. Imports N23's lib (and through it the frozen round12 N4/N1 code) read-only; edits nothing.
Controller = N28's validated process-CPU independent-pilot design, extended with a P arm:
  B: uniform structural proposals, weight L        (target pi_BI)
  C: frozen N1 capacity-product q, weight L/q       (target pi_BI)
  P: frozen N1 capacity-product q, weight 1         (target q, the learned belief)
Every arm computes L for every proposal, so per-proposal cost of C and P is identical.
"""
import os
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time, hashlib
from pathlib import Path
import numpy as np

TASK = Path(__file__).resolve().parent
R13 = TASK.parent
sys.path.insert(0, str(R13 / "N23"))
import lib23 as L  # noqa: E402  (read-only reuse)

DOMAIN = 0x4E5E
BASES = {"resource": 2550000000, "screen": 2560000000, "confirmation": 2570000000}
COUNTS = {"resource": 2, "screen": 300, "confirmation": 300}
ARMS = ("B", "C", "P")
PILOT_CPU = 0.100
BATCH = 16
MAX_BATCHES = 2048
K = 16

stamp, sha, save, dump, load, states = L.stamp, L.sha, L.save, L.dump, L.load, L.states


def check():
    assert time.time() < float(os.environ["JUDGEMENT_JOB_DEADLINE"]), "N30 absolute hard stop"


def log(msg):
    with (TASK / "STATUS.txt").open("a", encoding="utf-8") as f:
        f.write(stamp() + " " + msg + "\n")
    print(msg, flush=True)


def setup(info, method, belief, lik):
    opps = [(info.seat + k) % 4 for k in (1, 2, 3)]
    if method == "B":
        obj = L.HandSampler(info)
    else:
        cards, prob, _, _ = belief.factors(info)
        caps = [info.cards_left(p) for p in opps] + [52 - 4 * info.n_cards]
        obj = L.ConstraintProduct(cards, prob, caps, opps)
    bi = L.BidInformedWorlds(lik)

    def draw(rng):
        if method == "B":
            worlds = [obj.sample(rng) for _ in range(BATCH)]
            q = np.full(BATCH, np.nan)
        else:
            worlds, q, _ = obj.draw(BATCH, rng)
        ll = bi.log_weights(info, worlds)
        return np.array([[w[p] for p in opps] for w in worlds], np.uint64), ll, q

    return opps, draw


def controlled(info, method, belief, lik, address):
    """Process-CPU independent pilot (N28 semantics). Returns meta, raw arrays, K resampled worlds."""
    check()
    wall0, cpu0 = time.perf_counter(), time.process_time()
    rng = np.random.default_rng(address + [0])
    opps, draw = setup(info, method, belief, lik)
    pilot, ticks = [], []
    for _ in range(MAX_BATCHES):
        pilot.append(draw(rng))
        ticks.append(time.process_time() - cpu0)
        if ticks[-1] >= PILOT_CPU:
            break
    nb = len(pilot)
    pilot_cpu, pilot_wall = time.process_time() - cpu0, time.perf_counter() - wall0
    c1, w1 = time.process_time(), time.perf_counter()
    rng = np.random.default_rng(address + [1])
    opps, draw = setup(info, method, belief, lik)
    main = [draw(rng) for _ in range(nb)]
    main_cpu, main_wall = time.process_time() - c1, time.perf_counter() - w1
    raw = {}
    for phase, blocks in (("pilot", pilot), ("main", main)):
        for name, j in (("worlds", 0), ("logL", 1), ("logq", 2)):
            raw[f"{phase}_{name}"] = np.concatenate([b[j] for b in blocks])
    ll, lq = raw["main_logL"], raw["main_logq"]
    lw = ll if method == "B" else (ll - lq if method == "C" else np.zeros_like(ll))
    w = np.exp(lw - lw.max())
    w /= w.sum()
    u = float(np.random.default_rng(address + [2]).random())
    idx = np.minimum(np.searchsorted(np.cumsum(w), (u + np.arange(K)) / K), len(w) - 1)
    raw.update(logweights=lw, weights=w, indices=idx, pilot_cpu_ticks=np.array(ticks))
    total_cpu, total_wall = time.process_time() - cpu0, time.perf_counter() - wall0
    worlds = raw["main_worlds"]
    uniq = lambda a: len({tuple(map(int, r)) for r in a})  # noqa: E731
    meta = {"method": method, "clock": "process_time", "address_prefix": address, "pilot_batches": nb,
            "effective_M": BATCH * nb, "pilot_cpu": pilot_cpu, "main_cpu": main_cpu, "sampler_cpu": total_cpu,
            "pilot_wall": pilot_wall, "main_wall": main_wall, "sampler_wall": total_wall,
            "pilot_cap_hit": nb == MAX_BATCHES and ticks[-1] < PILOT_CPU, "ess": float(1 / np.sum(w * w)),
            "max_weight": float(w.max()), "unique_proposals": uniq(worlds), "unique_output_worlds": uniq(worlds[idx]),
            "resampling_u": u, "K": K}
    out = [{p: int(worlds[int(i), h]) for h, p in enumerate(opps)} for i in idx]
    return meta, raw, out


class BudgetPolicy30(L.N4Policy):
    """TA+v2 everywhere except non-forced hero decisions with <=3 cards in NT rounds of original n>=3,
    where it runs PIMC MaxN over K=16 worlds from the CPU-budgeted controller."""

    def __init__(self, likelihood, belief, method, base, g, folder):
        super().__init__(likelihood, "B", K=16, M=256, pimc_cards=3)
        self.arm, self.belief, self.base_seed, self.g = method, belief, base, g
        self.folder = Path(folder)
        self.active = 0
        self.name = f"n30_{method}_cpu_pilot"

    def play(self, info, legal, rng):
        if legal.bit_count() <= 1:
            return legal.bit_length() - 1
        if info.trump != -1 or info.n_cards < 3 or info.hand.bit_count() > 3:
            return self.base.play(info, legal, rng)
        obs = L.detach(info)
        idx = self.active
        assert idx < 15
        self.active += 1
        meta, raw, worlds = controlled(obs, self.arm, self.belief, self.bi.lik, [self.base_seed, DOMAIN, self.g, 99, idx])
        c0, w0 = time.process_time(), time.perf_counter()
        scores = self._scores(obs, legal, worlds)
        search_cpu, search_wall = time.process_time() - c0, time.perf_counter() - w0
        card = max(sorted(scores), key=lambda c: scores[c])
        path = self.folder / f"d{idx:02d}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(path.with_suffix(".npz"), **raw)
        meta.update(info=dump(obs), legal=int(legal), chosen=int(card), scores={str(k): float(v) for k, v in scores.items()},
                    search_cpu=search_cpu, search_wall=search_wall, decision_index=idx, hero=info.seat,
                    raw_sha256=sha(path.with_suffix(".npz")))
        save(path, meta)
        return card


def addresses():
    for stage, b in BASES.items():
        for g in range(COUNTS[stage]):
            yield [b + g]
            for idx in range(15):
                for stream in range(3):
                    yield [b, DOMAIN, g, 99, idx, stream]
