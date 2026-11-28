"""Independent check of N31's capacity claim (Claude external audit).

Recomputes, with its own objective, gradient and optimiser calls:
  - the per-key product-family optimum KL(P||q) (convex in theta, so this is the family optimum);
  - a per-key 4-component mixture fit (non-convex, so an upper bound on the family optimum),
on the same 64 train keys N31's self-check used, and additionally on 64 HELD screen keys,
which is the set the amortized learners are measured on.
"""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize

ROOT = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments\round13\N31")
RES = ROOT / "results"


def lse(a, axis=None):
    m = np.max(a, axis=axis, keepdims=True)
    out = np.log(np.sum(np.exp(a - m), axis=axis, keepdims=True)) + m
    return np.squeeze(out, axis=axis) if axis is not None else float(np.asarray(out).reshape(()))


def load(stage, kid):
    z = np.load(RES / "data" / stage / f"{kid:07d}.npz")
    own = z["owners"].astype(np.int64)
    W, U = own.shape
    oh = np.zeros((W, 27))
    for u in range(U):
        oh[np.arange(W), 3 * u + own[:, u]] = 1
    return oh, z["posterior"].astype(np.int64)


def product_opt(oh, post):
    """min_theta KL(P || q_theta) for the single product family. Convex: the
    objective is logZ(theta) - theta.target, whose Hessian is a covariance."""
    tgt = oh[post].mean(0)
    n = len(post)

    def f(th):
        e = oh @ th
        z = lse(e)
        p = np.exp(e - z)
        return float(z - th @ tgt), oh.T @ p - tgt
    best = None
    starts = [np.zeros(27)] + [0.5 * np.random.default_rng(10 + t).normal(size=27) for t in range(3)]
    gn = float("nan")
    for x0 in starts:
        r = minimize(f, x0, jac=True, method="L-BFGS-B",
                     options={"maxiter": 20000, "gtol": 1e-14, "ftol": 1e-18})
        v = float(r.fun) - math.log(n)
        best = v if best is None else min(best, v)
        gn = float(np.linalg.norm(r.jac))
    return best, gn


def mixture_opt(oh, post, K=4, steps=4000, lr=0.05, restarts=3):
    """Per-key mixture of K products, fitted by plain Adam written here from scratch.
    Non-convex, so this is an upper bound on the family optimum."""
    n = len(post)
    best = None
    for rs in range(restarts):
        rng = np.random.default_rng(900 + rs)
        th = 0.1 * rng.normal(size=(K, 27))
        lp = np.zeros(K)
        m = [np.zeros_like(th), np.zeros_like(lp)]
        v = [np.zeros_like(th), np.zeros_like(lp)]
        b1, b2, eps = 0.9, 0.999, 1e-8
        for t in range(1, steps + 1):
            E = oh @ th.T                        # (W,K)
            lqk = E - lse(E, axis=0)[None, :]    # normalise over worlds
            lpi = lp - lse(lp)
            Lw = lpi[None, :] + lqk              # (W,K)
            lq = lse(Lw, axis=1)                 # (W,)
            loss = -lq[post].mean()
            # gradients
            resp = np.exp(Lw - lq[:, None])      # (W,K) responsibilities
            # d loss / d lqk[w,k] = -(1/n) * [w in post] * resp[w,k]
            g_lqk = np.zeros_like(lqk)
            g_lqk[post] = -resp[post] / n
            # lqk = E - lse_w(E): d/dE[w',k] = delta_ww' - softmax_w(E)[w',k]
            sm = np.exp(lqk)                     # (W,K), columns sum to 1
            g_E = g_lqk - sm * g_lqk.sum(0)[None, :]
            g_th = g_E.T @ oh                    # (K,27)
            # d loss / d lpi[k] = -(1/n) sum_{w in post} resp[w,k]
            g_lpi = -resp[post].sum(0) / n
            pi = np.exp(lpi)
            g_lp = g_lpi - pi * g_lpi.sum()
            for i, (p_, g_) in enumerate(((th, g_th), (lp, g_lp))):
                m[i] = b1 * m[i] + (1 - b1) * g_
                v[i] = b2 * v[i] + (1 - b2) * g_ * g_
                p_ -= lr * (m[i] / (1 - b1 ** t)) / (np.sqrt(v[i] / (1 - b2 ** t)) + eps)
        kl = float(loss) - math.log(n)
        best = kl if best is None else min(best, kl)
    return best


def run(stage, kids, label):
    pr, mx, gn = [], [], []
    for i, kid in enumerate(kids):
        oh, post = load(stage, kid)
        p, g = product_opt(oh, post)
        pr.append(p); gn.append(g)
        mx.append(mixture_opt(oh, post))
        if (i + 1) % 16 == 0:
            print(f"  {label} {i+1}/{len(kids)}", flush=True)
    r = {"label": label, "n_keys": len(kids),
         "product_KL_mean": float(np.mean(pr)), "product_KL_max": float(np.max(pr)),
         "mixture4_KL_mean": float(np.mean(mx)), "mixture4_KL_max": float(np.max(mx)),
         "max_final_grad_norm": float(np.max(gn)),
         "min_product_KL": float(np.min(pr)), "min_mixture_KL": float(np.min(mx))}
    print(json.dumps(r, indent=1), flush=True)
    return r


def main():
    sel = json.loads((RES / "selection.json").read_text())
    out = {}
    out["train64"] = run("train", [r["kid"] for r in sel["train"][:64]], "train (same 64 as the self-check)")
    out["screen64"] = run("screen", [r["kid"] for r in sel["screen"][:64]], "screen (held)")
    rec = json.loads((ROOT / "self_check.json").read_text())
    out["recorded_self_check"] = {k: rec[k] for k in ("capacity_product_KL_mean", "capacity_mixture4_KL_mean")}
    Path(sys.argv[1] if len(sys.argv) > 1 else "cap_out.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["recorded_self_check"], indent=1))


if __name__ == "__main__":
    main()
