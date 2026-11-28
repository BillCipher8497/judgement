"""N31 pre-fit self-check (runs after build, before train). Uses 64 TRAIN keys only (no held outcome).
1. log_q from the batched padded torch code equals a per-key numpy brute force (product and mixture), sums to 1.
2. marginal targets are probability vectors over allowed holders; the posterior marginal of each card sums to 1.
3. Capacity check (reported, not a gate): per-key unconstrained product fit (L-BFGS on 27 params) KL to P, and a
   per-key 4-mixture fit (Adam on 4x27+4 params, 500 steps) KL to P, on the same 64 keys."""
from train import *
from scipy.special import logsumexp
from scipy.optimize import minimize

torch.manual_seed(7770031)
recs = load_split("train")[:64]
out = {}
for K in (1, 4):
    n = Net(K)
    T = batch_tensors(recs)
    with torch.no_grad():
        lq, tu = log_q(n, T[0], T[1], T[2], T[4])
    worst = 0.0
    for i, r in enumerate(recs):
        W = r["oh"].shape[0]
        th = tu[i].numpy()                      # (K,27)
        lpi = torch.log_softmax(n.mix(n.body(torch.from_numpy(r["x"][None]))), -1)[0].detach().numpy()
        E = r["oh"] @ th.T                       # (W,K)
        lqk = E - logsumexp(E, 0, keepdims=True)
        ref = logsumexp(lpi[None, :] + lqk, 1)
        worst = max(worst, float(np.abs(ref - lq[i, :W].numpy()).max()), abs(float(np.exp(lq[i, :W].numpy()).sum()) - 1))
    out[f"logq_bruteforce_maxdiff_K{K}"] = worst
    assert worst < 1e-9, worst
for r in recs:
    U = r["U"]; assert np.allclose(r["marg"][:U].sum(1), 1) and np.all(r["marg"][U:] == 0) and np.all(r["marg"][~r["allowed"]] == 0)
cap_p, cap_m = [], []
for r in recs:
    oh, post = r["oh"], r["post"]; P = np.zeros(len(oh)); P[post] = 1 / len(post); tgt = oh[post].mean(0)

    def f(th):
        e = oh @ th; z = logsumexp(e); p = np.exp(e - z)
        return float(z - th @ tgt), oh.T @ p - tgt
    res = minimize(f, np.zeros(27), jac=True, method="L-BFGS-B", options={"maxiter": 2000, "gtol": 1e-12})
    cap_p.append(float(res.fun - np.log(len(post))))  # KL(P||q) = -E_P log q - log|R|
    th = torch.zeros(4, 27, requires_grad=True); lp = torch.zeros(4, requires_grad=True)
    with torch.no_grad():
        th += 0.1 * torch.randn(4, 27)
    O = torch.from_numpy(oh); pidx = torch.from_numpy(post)
    opt = torch.optim.Adam([th, lp], lr=0.05)
    for _ in range(500):
        opt.zero_grad()
        E = O @ th.T; lqk = E - torch.logsumexp(E, 0, keepdim=True)
        lq = torch.logsumexp(torch.log_softmax(lp, 0)[None] + lqk, 1)
        l = -lq[pidx].mean(); l.backward(); opt.step()
    cap_m.append(float(l) - float(np.log(len(post))))
out["capacity_product_KL_mean"] = float(np.mean(cap_p))
out["capacity_mixture4_KL_mean"] = float(np.mean(cap_m))
out["capacity_note"] = "KL(P||best) per key, unconstrained per-key fit on 64 train keys; reported only, not a gate."
save(TASK / "self_check.json", out)
print(json.dumps(out, indent=1))
