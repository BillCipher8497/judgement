"""N30 pre-data self-check (no reserved seed consumed: smoke seed 7770001, output to scratch folder).
Checks: each arm plays a full game; decisions only in NT rounds with <=3 cards; main draws = 16 * pilot batches;
weights: B = L, C = L - logq, P = 0 (ESS = M); pilot CPU >= 0.1 unless cap; K = 16 outputs."""
import tempfile
from lib30 import *

out = {}
belief = L.FrozenBelief()
lik = L.BidLikelihood(L.M_TA, L.Rules(), eps=.02)
tmp = Path(tempfile.mkdtemp(prefix="n30_selfcheck_"))
for arm in ARMS:
    pol = BudgetPolicy30(lik, belief, arm, 7770000, 1, tmp / arm)
    agents = [L.Agent(L.ModelBidder(L.M_TA), L.TargetAwarePolicy()) for _ in range(4)]
    agents[1] = L.Agent(L.ModelBidder(L.M_TA), pol)
    t0 = time.perf_counter()
    res = L.play_game(L.Rules(), agents, 7770001, record_trace=False)
    rows = [json.loads(p.read_text()) for p in sorted((tmp / arm).glob("d*.json"))]
    for r in rows:
        z = np.load((tmp / arm / f"d{r['decision_index']:02d}.npz"))
        assert r["info"]["trump"] == -1 and r["info"]["n_cards"] >= 3
        assert len(z["main_logL"]) == 16 * r["pilot_batches"] == r["effective_M"]
        lw = z["logweights"]
        if arm == "B":
            assert np.allclose(lw, z["main_logL"])
        elif arm == "C":
            assert np.allclose(lw, z["main_logL"] - z["main_logq"])
        else:
            assert np.all(lw == 0) and abs(r["ess"] - r["effective_M"]) < 1e-6
        assert len(z["indices"]) == 16
        assert r["pilot_cap_hit"] or z["pilot_cpu_ticks"][-1] >= PILOT_CPU
    out[arm] = {"decisions": len(rows), "hero_total": res.totals[1], "sec": time.perf_counter() - t0,
                "mean_effective_M": float(np.mean([r["effective_M"] for r in rows])) if rows else None,
                "sampler_cpu": float(sum(r["sampler_cpu"] for r in rows))}
save(TASK / "self_check.json", out)
print(json.dumps(out, indent=1))
