"""Independent reader for N31 (Claude external audit, 2026-11-27/28).

Imports no N31 code. Loads the raw state_dict tensors, runs its own numpy forward
pass and its own normalisation over each key's structural world list, decides with
its own tie rule, and computes exact regret with Fraction arithmetic from the
stored integer payoff table and the posterior index set. Then it recomputes every
cluster CI and every headline number in RESULTS.md.
"""
import json, math, hashlib, sys, os
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy.stats import t as tdist

ROOT = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments\round13\N31")
RES = ROOT / "results"
R13 = ROOT.parent
SPLIT_BASE, OPT_BASE, DOMAIN = 2580000000, 2590000000, 0x4E5F
TAG = "S3R4n3_t-1"
CAPS = {"train": 8000, "validation": 1000, "screen": 1024, "confirmation": 1024}
ARMS = {"A": 1, "B": 1, "C": 4}
SEEDS = 5
problems = []


def P(m):
    problems.append(m)
    print("PROBLEM:", m, flush=True)


def close(x, y, tol, label):
    if not (abs(x - y) <= tol * max(1.0, abs(x), abs(y))):
        P(f"{label}: mine={x!r} theirs={y!r}")
        return False
    return True


# ---------------------------------------------------------------- model forward
def load_sd(p):
    """Read a torch .pt state dict without using N31 code."""
    import torch
    sd = torch.load(p, map_location="cpu")
    return {k: v.detach().numpy().astype(np.float64) for k, v in sd.items()}


def forward(sd, x, K):
    h = x @ sd["body.0.weight"].T + sd["body.0.bias"]
    h = np.maximum(h, 0.0)
    h = h @ sd["body.2.weight"].T + sd["body.2.bias"]
    h = np.maximum(h, 0.0)
    th = (h @ sd["theta.weight"].T + sd["theta.bias"]).reshape(K, 12, 3)
    ml = h @ sd["mix.weight"].T + sd["mix.bias"]
    lpi = ml - logsumexp(ml, axis=0)
    return th, lpi


def logsumexp(a, axis=None):
    m = np.max(a, axis=axis, keepdims=True)
    s = np.log(np.sum(np.exp(a - m), axis=axis, keepdims=True)) + m
    return np.squeeze(s, axis=axis) if axis is not None else float(s)


def belief(sd, x, K, owners, unseen):
    """q over the key's structural world list, by the documented law
    q(w) proportional to exp(sum_u theta[card_u, owner_w(u)]), mixed over K components."""
    th, lpi = forward(sd, x, K)
    Wn, U = owners.shape
    E = np.zeros((K, Wn))
    for u in range(U):
        E += th[:, int(unseen[u]), :][:, owners[:, u]]
    lqk = E - logsumexp(E, axis=1)[:, None]
    lq = logsumexp(lpi[:, None] + lqk, axis=0)
    q = np.exp(lq)
    return q / q.sum()


def decide(q, Q):
    v = q @ Q
    return int(np.flatnonzero(v >= v.max() - 1e-12)[0])


# ---------------------------------------------------------------- CIs
def cluster_ci(d, clusters):
    d = np.asarray(d, float)
    m = d.mean()
    N = len(d)
    g = {}
    for x, c in zip(d - m, clusters):
        g[c] = g.get(c, 0.0) + x
    G = len(g)
    se = math.sqrt(G / (G - 1) * sum(v * v for v in g.values())) / N if G > 1 else 0.0
    h = float(tdist.ppf(0.975, G - 1)) * se if G > 1 else 0.0
    return m, m - h, m + h, N, G


# ---------------------------------------------------------------- splits
def hand_hash(hand):
    h = hashlib.sha256(json.dumps([SPLIT_BASE, DOMAIN, list(map(int, hand))]).encode()).digest()
    return int.from_bytes(h[:8], "big") / 2 ** 64


def priority(kid):
    return int(hashlib.sha256(json.dumps([SPLIT_BASE, DOMAIN, 1, int(kid)]).encode()).hexdigest()[:12], 16)


def split_of(u):
    return "train" if u < .7 else "validation" if u < .8 else "screen" if u < .9 else "confirmation"


def check_selection():
    sel = json.loads((RES / "selection.json").read_text())
    frz = json.loads((RES / "selection_freeze.json").read_text())
    h = hashlib.sha256((RES / "selection.json").read_bytes()).hexdigest()
    if h != frz["selection_sha256"]:
        P(f"selection.json hash {h} != frozen {frz['selection_sha256']}")
    # 1. counts and caps
    for s, cap in CAPS.items():
        if len(sel[s]) > cap:
            P(f"split {s}: {len(sel[s])} keys > cap {cap}")
    # 2. every key's hand hashes into its own split, and hands never straddle splits
    hand_split = {}
    for s, rows in sel.items():
        for r in rows:
            hd = tuple(r["hand"])
            want = split_of(hand_hash(hd))
            if want != s:
                P(f"key {r['kid']} hand {hd} in {s} but hashes to {want}")
            if hand_split.setdefault(hd, s) != s:
                P(f"hand {hd} appears in both {hand_split[hd]} and {s}")
    # 3. key ids are globally unique across splits
    allk = [r["kid"] for rows in sel.values() for r in rows]
    if len(set(allk)) != len(allk):
        P("duplicate key ids across splits")
    # 4. lowest-priority selection within each capped split
    for s in ("screen", "confirmation"):
        pr = [priority(r["kid"]) for r in sel[s]]
        if pr != sorted(pr):
            P(f"{s}: chosen keys are not in priority order")
    return sel, dict(hand_split), set(allk)


def check_exclusions(allk):
    """Rebuild the excluded id set from the source selections, independently."""
    r12 = R13.parent / "round12"
    ex = set()
    src = {}
    v = json.loads((r12 / "N11/results" / TAG / "selection.json").read_text())["indices"]
    ex |= set(int(i) for i in v); src["N11"] = len(set(v))
    n6 = {int(p.stem) for p in (r12 / "N6/results" / TAG).glob("*.json") if p.stem.isdigit()}
    ex |= n6; src["N6"] = len(n6)
    s22 = json.loads((R13 / "N22/results/selection.json").read_text())[TAG]
    w22 = {int(i) for row in s22["by_actor"].values() for i in row}
    ex |= w22; src["N22"] = len(w22)
    s27 = json.loads((R13 / "N27/results/selection.json").read_text())
    n27 = set()
    for stage in s27.values():
        n27 |= set(int(i) for i in stage[TAG]["indices"])
    ex |= n27; src["N27"] = len(n27)
    bad = ex & allk
    if bad:
        P(f"{len(bad)} excluded key ids appear in N31 splits: {sorted(bad)[:10]}")
    rec = json.loads((RES / "selection_meta.json").read_text())
    print("  exclusion sources:", src, "union", len(ex), "recorded n_excluded_ids", rec.get("n_excluded_ids"))
    if rec.get("n_excluded_ids") != len(ex):
        P(f"recorded n_excluded_ids {rec.get('n_excluded_ids')} != my union {len(ex)}")
    # known witnesses explicitly
    # the known witnesses, named explicitly: N22's exact action witnesses (from the
    # witness filenames) and N27's certified ideal-inferior keys (from its results).
    wit = set()
    for f in (R13 / "N22/results/witnesses").glob("*.json"):
        w = json.loads(f.read_text())
        if w["tag"] == TAG:
            wit.add(int(w["key_id"]))
    n27x = json.loads((R13 / "N27/results/witness_export.json").read_text())
    for pk in n27x["packets"]:
        nm = pk["file"]
        if TAG in nm:
            wit.add(int(nm.rsplit("_", 1)[1].split(".")[0]))
    print("  known witness kids:", sorted(wit))
    if wit & allk:
        P(f"known witness keys inside N31 splits: {sorted(wit & allk)}")
    else:
        print(f"  all {len(wit)} known witness kids absent from every N31 split: OK")
    if not wit <= ex:
        P(f"known witnesses not in the exclusion union: {sorted(wit - ex)}")
    return ex


# ---------------------------------------------------------------- held evaluation
def load_rec(stage, kid):
    z = np.load(RES / "data" / stage / f"{kid:07d}.npz")
    own = z["owners"].astype(np.int64)
    Wn, U = own.shape
    oh = np.zeros((Wn, 27))
    for u in range(U):
        oh[np.arange(Wn), 3 * u + own[:, u]] = 1
    return {"own": own, "U": U, "unseen": z["unseen"].astype(np.int64), "post": z["posterior"].astype(np.int64),
            "Q": z["Q"].astype(np.int64), "x": z["x"], "oh": oh, "actions": z["actions"], "W": Wn}


def main():
    print("== selection and splits ==", flush=True)
    sel, hand_split, allk = check_selection()
    print("== exclusions ==", flush=True)
    check_exclusions(allk)

    print("== models ==", flush=True)
    nets = {}
    for arm, K in ARMS.items():
        for s in range(SEEDS):
            meta = json.loads((RES / f"models/{arm}_s{s}.json").read_text())
            h = hashlib.sha256((RES / f"models/{arm}_s{s}.pt").read_bytes()).hexdigest()
            if h != meta["model_sha256"]:
                P(f"{arm}_s{s}: weight hash differs from its metadata")
            if meta["selected_epoch"] != 40:
                print(f"  note: {arm}_s{s} selected epoch {meta['selected_epoch']}")
            if [t["epoch"] for t in meta["trace"]] != [10, 20, 40]:
                P(f"{arm}_s{s}: epoch grid {[t['epoch'] for t in meta['trace']]} != [10,20,40]")
            vl = [t["val_loss"] for t in meta["trace"]]
            if vl != sorted(vl, reverse=True):
                print(f"  note: {arm}_s{s} validation loss not monotone: {vl}")
            if meta["selected_epoch"] != meta["trace"][int(np.argmin(vl))]["epoch"]:
                P(f"{arm}_s{s}: selected epoch is not the argmin of the trace")
            nets[(arm, s)] = (load_sd(RES / f"models/{arm}_s{s}.pt"), K)
    print(f"  {len(nets)} fits loaded; all selected epoch 40" if all(
        json.loads((RES / f'models/{a}_s{s}.json').read_text())["selected_epoch"] == 40
        for a in ARMS for s in range(SEEDS)) else "  epoch selection varies")

    theirs_sum = json.loads((RES / "summary.json").read_text())
    out = {}
    for stage in ("screen", "confirmation"):
        ev = {int(r["kid"]): r for r in json.loads((RES / f"eval_{stage}.json").read_text())}
        rows = []
        Us = []
        for i, r in enumerate(sel[stage]):
            kid = r["kid"]
            rec = load_rec(stage, kid)
            Us.append(rec["U"])
            Q, post = rec["Q"], rec["post"]
            n = len(post)
            if n < 2:
                P(f"{stage}/{kid}: reach count {n} < 2")
            if Q.shape[1] < 2:
                P(f"{stage}/{kid}: {Q.shape[1]} actions")
            truth = [Fraction(int(Q[post, a].sum()), n) for a in range(Q.shape[1])]
            best = max(truth)
            relevant = min(truth) < best
            Pv = np.zeros(rec["W"]); Pv[post] = 1.0 / n
            margP = (rec["oh"] * Pv[:, None]).sum(0)
            row = {"kid": kid, "hand": tuple(r["hand"]), "relevant": relevant, "U": rec["U"]}
            # cross-check their stored truth and relevance
            th = ev[kid]
            if [str(t) for t in truth] != th["true_values"]:
                P(f"{stage}/{kid}: true values {truth} != stored {th['true_values']}")
            if bool(relevant) != bool(th["relevant"]):
                P(f"{stage}/{kid}: relevance {relevant} != stored {th['relevant']}")
            for (arm, s), (sd, K) in nets.items():
                q = belief(sd, rec["x"], K, rec["own"], rec["unseen"])
                a = decide(q, Q)
                reg = best - truth[a]
                kl = float(np.sum(Pv[post] * (np.log(Pv[post]) - np.log(np.maximum(q[post], 1e-300)))))
                me = float(np.abs((rec["oh"] * q[:, None]).sum(0) - margP).max())
                row[f"{arm}{s}"] = (a, reg, kl, me)
                t = th[f"{arm}{s}"]
                if a != t["choice"]:
                    P(f"{stage}/{kid} {arm}s{s}: choice {a} != stored {t['choice']}")
                if str(reg) != t["regret"]:
                    P(f"{stage}/{kid} {arm}s{s}: regret {reg} != stored {t['regret']}")
                close(kl, t["kl"], 1e-6, f"{stage}/{kid} {arm}s{s} kl")
                close(me, t["marg_err"], 1e-6, f"{stage}/{kid} {arm}s{s} marg_err")
            # uniform control, recomputed
            qu = np.full(rec["W"], 1.0 / rec["W"])
            au = decide(qu, Q)
            row["uniform"] = (au, best - truth[au])
            if str(best - truth[au]) != th["uniform"]["regret"]:
                P(f"{stage}/{kid} uniform: regret {best-truth[au]} != stored {th['uniform']['regret']}")
            row["pstar"] = Fraction(th["pstar"]["regret"])
            rows.append(row)
            if (i + 1) % 200 == 0:
                print(f"  {stage} {i+1}/{len(sel[stage])} keys, problems {len(problems)}", flush=True)

        rel = [r for r in rows if r["relevant"]]
        cl = [r["hand"] for r in rel]
        allcl = [r["hand"] for r in rows]
        st = {"n_keys": len(rows), "n_relevant": len(rel), "n_hands_relevant": len(set(cl)),
              "U_counts": {int(u): Us.count(u) for u in sorted(set(Us))}}
        tt = theirs_sum[stage]
        for k, v in (("n_keys", len(rows)), ("n_relevant", len(rel)), ("n_hands_relevant", len(set(cl)))):
            if tt[k] != v:
                P(f"{stage}: {k} {tt[k]} != {v}")

        def armreg(r, arm):
            return float(np.mean([float(r[f"{arm}{s}"][1]) for s in range(SEEDS)]))

        def cmp_ci(mine, key):
            m, lo, hi, N, G = mine
            t = tt[key]
            close(m, t["mean"], 1e-9, f"{stage} {key} mean")
            close(lo, t["lower"], 1e-9, f"{stage} {key} lower")
            close(hi, t["upper"], 1e-9, f"{stage} {key} upper")
            if t["n_keys"] != N or t["n_hand_clusters"] != G:
                P(f"{stage} {key}: n/G {t['n_keys']}/{t['n_hand_clusters']} != {N}/{G}")
            return [m, lo, hi, N, G]

        for a, b in (("C", "A"), ("B", "A"), ("C", "B")):
            st[f"{a}-{b}_regret"] = cmp_ci(cluster_ci([armreg(r, a) - armreg(r, b) for r in rel], cl), f"{a}-{b}_regret")
        for arm in ARMS:
            st[f"{arm}_mean_regret"] = cmp_ci(cluster_ci([armreg(r, arm) for r in rel], cl), f"{arm}_mean_regret")
            st[f"{arm}_wrong_rate"] = cmp_ci(cluster_ci(
                [np.mean([r[f"{arm}{s}"][1] > 0 for s in range(SEEDS)]) for r in rel], cl), f"{arm}_wrong_rate")
            st[f"{arm}_joint_kl"] = cmp_ci(cluster_ci(
                [np.mean([r[f"{arm}{s}"][2] for s in range(SEEDS)]) for r in rows], allcl), f"{arm}_joint_kl")
            st[f"{arm}_marg_err"] = cmp_ci(cluster_ci(
                [np.mean([r[f"{arm}{s}"][3] for s in range(SEEDS)]) for r in rows], allcl), f"{arm}_marg_err")
            per_seed = [float(np.mean([float(r[f"{arm}{s}"][1]) for r in rel])) for s in range(SEEDS)]
            m, sd_ = float(np.mean(per_seed)), float(np.std(per_seed, ddof=1))
            half = float(tdist.ppf(.975, 4)) * sd_ / math.sqrt(5)
            st[f"{arm}_seed_t95"] = [m, half]
            close(m, tt[f"{arm}_seed_t95"]["mean"], 1e-9, f"{stage} {arm} seed mean")
            close(half, tt[f"{arm}_seed_t95"]["half"], 1e-9, f"{stage} {arm} seed half")
        st["uniform_mean_regret"] = cmp_ci(cluster_ci([float(r["uniform"][1]) for r in rel], cl), "uniform_mean_regret")
        st["uniform_wrong_count"] = int(sum(r["uniform"][1] > 0 for r in rel))
        st["pstar_mean_regret"] = cmp_ci(cluster_ci([float(r["pstar"]) for r in rel], cl), "pstar_mean_regret")
        st["pstar_wrong_count"] = int(sum(r["pstar"] > 0 for r in rel))
        for k in ("uniform_wrong_count", "pstar_wrong_count"):
            if tt[k] != st[k]:
                P(f"{stage} {k}: {tt[k]} != {st[k]}")
        out[stage] = st
        print(f"{stage} done; problems {len(problems)}", flush=True)

    p = (out["screen"]["C-A_regret"], out["confirmation"]["C-A_regret"])
    out["primary_rule"] = ("C reduces regret" if all(c[2] < 0 for c in p) else
                           "C increases regret" if all(c[1] > 0 for c in p) else "no replicated difference")
    if out["primary_rule"] != theirs_sum["primary_rule"]:
        P(f"primary rule {theirs_sum['primary_rule']} != mine {out['primary_rule']}")
    out["problems"] = problems
    out["n_problems"] = len(problems)
    Path(sys.argv[1] if len(sys.argv) > 1 else "audit_n31_out.json").write_text(json.dumps(out, indent=1, default=str))
    print("primary:", out["primary_rule"])
    print("TOTAL PROBLEMS:", len(problems))


if __name__ == "__main__":
    main()
