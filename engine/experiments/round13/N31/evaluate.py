"""N31 held evaluation (Claude). For every screen/confirmation key: exact true action values (Fraction),
decision-relevance, and for each fitted model, the ideal product p* (numerical posterior-KL fit, N27 style) and a
uniform-on-F control: chosen action (lowest index within 1e-12), exact regret, joint KL(P||q), max marginal error.
Then the predeclared analysis with own-hand cluster-robust t95. python -B evaluate.py"""
from fractions import Fraction
import importlib.util
from train import *
from scipy.special import logsumexp
from scipy.optimize import minimize
from scipy.stats import t as tdist


def pstar(oh, post):
    target = oh[post].mean(0)

    def f(th):
        e = oh @ th; z = logsumexp(e); p = np.exp(e - z)
        return float(z - th @ target), oh.T @ p - target
    r = minimize(f, np.zeros(27), jac=True, method="L-BFGS-B", options={"maxiter": 2000, "gtol": 1e-12, "ftol": 1e-16})
    e = oh @ r.x
    return np.exp(e - logsumexp(e)), bool(r.success)


def decide(q, Q):
    v = q @ Q
    return int(np.flatnonzero(v >= v.max() - 1e-12)[0])


def cluster_ci(d, clusters):
    d = np.asarray(d, float); m = d.mean(); N = len(d)
    groups = {}
    for x, c in zip(d - m, clusters):
        groups[c] = groups.get(c, 0.0) + x
    G = len(groups)
    se = np.sqrt(G / (G - 1) * sum(v * v for v in groups.values())) / N if G > 1 else 0.0
    h = tdist.ppf(.975, G - 1) * se if G > 1 else 0.0
    return {"mean": float(m), "lower": float(m - h), "upper": float(m + h), "n_keys": N, "n_hand_clusters": G,
            "CI": "own-hand cluster-robust t95 (df=G-1)"}


def main():
    out = TASK / "results"
    nets = {}
    for arm, (K, kind) in ARMS.items():
        for s in range(SEEDS):
            meta = json.loads((out / f"models/{arm}_s{s}.json").read_text())
            assert sha(out / f"models/{arm}_s{s}.pt") == meta["model_sha256"]
            n = Net(K); n.load_state_dict(torch.load(out / f"models/{arm}_s{s}.pt")); n.eval(); nets[(arm, s)] = n
    summary = {}
    for stage in ("screen", "confirmation"):
        recs = load_split(stage)
        rows = []
        for r in recs:
            Q = r["Q"]; post = r["post"]; W = Q.shape[0]
            truth = [Fraction(int(Q[post, a].sum()), len(post)) for a in range(Q.shape[1])]
            best = max(truth)
            row = {"kid": r["kid"], "hand": list(r["hand"]), "relevant": min(truth) < best, "true_values": list(map(str, truth))}
            P = np.zeros(W); P[post] = 1.0 / len(post)
            margP = (r["oh"] * P[:, None]).sum(0)

            def score(q):
                a = decide(q, Q)
                kl = float(np.sum(P[post] * (np.log(P[post]) - np.log(np.maximum(q[post], 1e-300)))))
                me = float(np.abs((r["oh"] * q[:, None]).sum(0) - margP).max())
                return {"choice": a, "regret": str(best - truth[a]), "kl": kl, "marg_err": me}
            T = batch_tensors([r])
            with torch.no_grad():
                for (arm, s), n in nets.items():
                    lq, _ = log_q(n, *[T[i] for i in (0, 1, 2, 4)])
                    row[f"{arm}{s}"] = score(np.exp(lq[0, :W].numpy()))
            ps, ok = pstar(r["oh"], post)
            row["pstar"] = score(ps) | {"solver_success": ok}
            row["uniform"] = score(np.full(W, 1.0 / W))
            rows.append(row)
        save(out / f"eval_{stage}.json", rows)
        rel = [x for x in rows if x["relevant"]]
        cl = [tuple(x["hand"]) for x in rel]

        def armreg(x, arm):
            return float(np.mean([float(Fraction(x[f"{arm}{s}"]["regret"])) for s in range(SEEDS)]))
        st = {"n_keys": len(rows), "n_relevant": len(rel), "n_hands_relevant": len(set(cl))}
        for a, b in (("C", "A"), ("B", "A"), ("C", "B")):
            st[f"{a}-{b}_regret"] = cluster_ci([armreg(x, a) - armreg(x, b) for x in rel], cl)
        for arm in ARMS:
            st[f"{arm}_mean_regret"] = cluster_ci([armreg(x, arm) for x in rel], cl)
            st[f"{arm}_wrong_rate"] = cluster_ci([np.mean([Fraction(x[f'{arm}{s}']['regret']) > 0 for s in range(SEEDS)]) for x in rel], cl)
            st[f"{arm}_joint_kl"] = cluster_ci([np.mean([x[f"{arm}{s}"]["kl"] for s in range(SEEDS)]) for x in rows], [tuple(x["hand"]) for x in rows])
            st[f"{arm}_marg_err"] = cluster_ci([np.mean([x[f"{arm}{s}"]["marg_err"] for s in range(SEEDS)]) for x in rows], [tuple(x["hand"]) for x in rows])
            # optimizer-seed interval: per-seed mean regret over relevant keys, t95 n=5
            per_seed = [np.mean([float(Fraction(x[f"{arm}{s}"]["regret"])) for x in rel]) for s in range(SEEDS)]
            m, sd = float(np.mean(per_seed)), float(np.std(per_seed, ddof=1))
            st[f"{arm}_seed_t95"] = {"mean": m, "half": float(tdist.ppf(.975, 4) * sd / np.sqrt(5)), "n_seeds": 5, "CI": "optimizer-seed only"}
        for ref in ("pstar", "uniform"):
            st[f"{ref}_mean_regret"] = cluster_ci([float(Fraction(x[ref]["regret"])) for x in rel], cl)
            st[f"{ref}_wrong_count"] = int(sum(Fraction(x[ref]["regret"]) > 0 for x in rel))
        st["pstar_solver_failures"] = int(sum(not x["pstar"]["solver_success"] for x in rows))
        summary[stage] = st
        log(f"N31 eval {stage}: C-A {st['C-A_regret']}")
    p = summary["screen"]["C-A_regret"], summary["confirmation"]["C-A_regret"]
    summary["primary_rule"] = ("C reduces regret" if all(c["upper"] < 0 for c in p) else
                               "C increases regret" if all(c["lower"] > 0 for c in p) else "no replicated difference")
    save(out / "summary.json", summary)
    print(json.dumps(summary, indent=1)[:4000])


if __name__ == "__main__":
    main()
