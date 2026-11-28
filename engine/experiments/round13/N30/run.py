"""N30 runner (Claude). Stages: resource (timing only) -> resource gate -> screen -> confirmation.
env JUDGEMENT_JOB_DEADLINE=<unix>.  python -B run.py"""
from lib30 import *


def strat_ci(a):
    from scipy.stats import t
    a = np.asarray(a, float)
    cells = [a[np.arange(len(a)) % 4 == h] for h in range(4)]
    assert all(len(x) >= 2 for x in cells)
    terms = [float(x.var(ddof=1)) * .25 ** 2 / len(x) for x in cells]
    v = sum(terms)
    den = sum(x * x / (len(c) - 1) for x, c in zip(terms, cells))
    df = v * v / den if den else None
    half = float(t.ppf(.975, df)) * v ** .5 if df else 0.
    m = float(a.mean())
    return {"mean": m, "lower": m - half, "upper": m + half, "n": len(a), "df": df,
            "CI": "paired four-seat stratified Welch-Satterthwaite t95%"}


def tci(a):
    from scipy.stats import t
    a = np.asarray(a, float)
    m = float(a.mean())
    h = float(t.ppf(.975, len(a) - 1)) * float(a.std(ddof=1)) / np.sqrt(len(a))
    return {"mean": m, "lower": m - h, "upper": m + h, "n": len(a), "CI": "paired per-game t95%"}


def block(stage, g, belief, lik):
    base = BASES[stage]
    folder = TASK / "results" / "games" / stage / f"{g:03d}"
    t0 = time.perf_counter()
    order = ARMS[g % 3:] + ARMS[:g % 3]
    for arm in order:
        p = folder / f"{arm}.json"
        if p.exists():
            continue
        check()
        pol = BudgetPolicy30(lik, belief, arm, base, g, folder / arm)
        agents = [L.Agent(L.ModelBidder(L.M_TA), L.TargetAwarePolicy()) for _ in range(4)]
        agents[g % 4] = L.Agent(L.ModelBidder(L.M_TA), pol)
        c0, w0 = time.process_time(), time.perf_counter()
        res = L.play_game(L.Rules(), agents, base + g, record_trace=False)
        gcpu, gwall = time.process_time() - c0, time.perf_counter() - w0
        rows = [json.loads(x.read_text()) for x in sorted((folder / arm).glob("d*.json"))]
        assert len(rows) == pol.active
        hero = g % 4

        def sm(k):
            return float(sum(r[k] for r in rows))
        save(p, {"stage": stage, "g": g, "seed": base + g, "hero": hero, "arm": arm, "totals": list(map(float, res.totals)),
                 "round_scores": [list(map(float, r.scores)) for r in res.rounds], "bids": [list(r.bids) for r in res.rounds],
                 "tricks": [list(r.tricks) for r in res.rounds],
                 "ties_as_win": int(res.totals[hero] == max(res.totals)), "active_decisions": pol.active,
                 "sampler_cpu": sm("sampler_cpu"), "sampler_wall": sm("sampler_wall"), "pilot_cpu": sm("pilot_cpu"),
                 "main_cpu": sm("main_cpu"), "search_cpu": sm("search_cpu"), "search_wall": sm("search_wall"),
                 "pilot_cap_hits": int(sum(r["pilot_cap_hit"] for r in rows)),
                 "ess_mean": float(np.mean([r["ess"] for r in rows])) if rows else None,
                 "unique_output_mean": float(np.mean([r["unique_output_worlds"] for r in rows])) if rows else None,
                 "effective_M_mean": float(np.mean([r["effective_M"] for r in rows])) if rows else None,
                 "game_cpu": gcpu, "game_wall": gwall, "utc": stamp()})
    save(folder / "complete.json", {"g": g, "block_wall": time.perf_counter() - t0})
    return time.perf_counter() - t0


def summary(stage):
    n = COUNTS[stage]
    G = [{a: json.loads((TASK / "results" / "games" / stage / f"{g:03d}" / f"{a}.json").read_text()) for a in ARMS} for g in range(n)]

    def hero(r):
        return r["totals"][r["hero"]]
    out = {"stage": stage, "n_blocks": n, "contrasts": {}, "ratios": {}}
    for x, y in (("C", "B"), ("P", "B"), ("P", "C")):
        c = {"score": strat_ci([hero(b[x]) - hero(b[y]) for b in G]),
             "ties_as_win": strat_ci([b[x]["ties_as_win"] - b[y]["ties_as_win"] for b in G]),
             "table_total": strat_ci([sum(b[x]["totals"]) - sum(b[y]["totals"]) for b in G]),
             "mean_opponent": strat_ci([(sum(b[x]["totals"]) - hero(b[x])) / 3 - (sum(b[y]["totals"]) - hero(b[y])) / 3 for b in G]),
             "active_decisions": strat_ci([b[x]["active_decisions"] - b[y]["active_decisions"] for b in G])}
        out["contrasts"][f"{x}-{y}"] = c
    for x in ("C", "P"):
        ok = [b for b in G if b["B"]["sampler_cpu"] > 0 and b[x]["sampler_cpu"] > 0]
        r = {"per_game_cpu": tci([b[x]["sampler_cpu"] / b["B"]["sampler_cpu"] for b in ok]),
             "geometric_cpu_logratio": tci([np.log(b[x]["sampler_cpu"] / b["B"]["sampler_cpu"]) for b in ok]),
             "pooled_cpu": float(sum(b[x]["sampler_cpu"] for b in ok) / sum(b["B"]["sampler_cpu"] for b in ok)),
             "per_game_wall": tci([b[x]["sampler_wall"] / b["B"]["sampler_wall"] for b in ok]),
             "n_games_with_search_both": len(ok), "n_games_total": n}
        okm = [b for b in ok if b["B"]["main_cpu"] > 0 and b[x]["main_cpu"] > 0]
        r["main_phase_cpu"] = tci([b[x]["main_cpu"] / b["B"]["main_cpu"] for b in okm]) if len(okm) > 2 else None
        out["ratios"][f"{x}/B"] = r
    cb = out["ratios"]["C/B"]["per_game_cpu"]
    out["C_B_cpu_matched_at_game_level"] = bool(.9 <= cb["mean"] <= 1.1 and cb["lower"] >= .8 and cb["upper"] <= 1.2)
    out["pilot_cap_hits"] = {a: int(sum(b[a]["pilot_cap_hits"] for b in G)) for a in ARMS}
    out["arm_means"] = {a: {"hero_score": float(np.mean([hero(b[a]) for b in G])),
                            "ess": float(np.nanmean([b[a]["ess_mean"] if b[a]["ess_mean"] is not None else np.nan for b in G])),
                            "unique_output": float(np.nanmean([b[a]["unique_output_mean"] if b[a]["unique_output_mean"] is not None else np.nan for b in G])),
                            "effective_M": float(np.nanmean([b[a]["effective_M_mean"] if b[a]["effective_M_mean"] is not None else np.nan for b in G])),
                            "sampler_cpu_per_game": float(np.mean([b[a]["sampler_cpu"] for b in G])),
                            "game_wall": float(np.mean([b[a]["game_wall"] for b in G]))} for a in ARMS}
    return out


def guard(frozen):
    for p, h in frozen.items():
        assert sha(p) == h, f"frozen source changed: {p}"


def main():
    assert json.loads((TASK / "results" / "preflight.json").read_text())["pass"]
    frozen = json.loads((TASK / "results" / "sources.json").read_text())
    guard(frozen)
    belief = L.FrozenBelief()
    lik = L.BidLikelihood(L.M_TA, L.Rules(), eps=.02)
    deadline = float(os.environ["JUDGEMENT_JOB_DEADLINE"])
    rg = TASK / "results" / "resource_gate.json"
    if not rg.exists():
        costs = [block("resource", g, belief, lik) for g in range(COUNTS["resource"])]
        forecast = 600 * max(costs) + 1800
        ok = forecast <= deadline - time.time()
        save(rg, {"block_wall": costs, "forecast_seconds": forecast, "remaining_seconds": deadline - time.time(), "pass": ok,
                  "outcomes_excluded": True, "utc": stamp()})
        log(f"N30 resource gate pass={ok}: forecast {forecast:.0f}s, blocks {costs}")
    if not json.loads(rg.read_text())["pass"]:
        save(TASK / "results" / "games_not_run.json", {"reason": "resource gate failed", "n_scientific_blocks": 0})
        log("N30 scope failure: resource gate failed; no scientific games")
        return
    for stage in ("screen", "confirmation"):
        for g in range(COUNTS[stage]):
            if g % 10 == 0:
                guard(frozen)
            if not (TASK / "results" / "games" / stage / f"{g:03d}" / "complete.json").exists():
                block(stage, g, belief, lik)
            if (g + 1) % 25 == 0:
                log(f"N30 {stage} {g + 1}/{COUNTS[stage]} complete blocks")
        save(TASK / "results" / f"{stage}_summary.json", summary(stage))
        log(f"N30 {stage} COMPLETE")
    save(TASK / "results" / "complete.json", {"utc": stamp(), "screen": COUNTS["screen"], "confirmation": COUNTS["confirmation"]})


if __name__ == "__main__":
    main()
