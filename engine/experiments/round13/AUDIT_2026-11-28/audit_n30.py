"""Independent reader for N30 (Claude external audit, 2026-11-27/28).

Written from scratch. Imports no N30/N23/N4 task code and does not run any task
verifier. Reads only the saved per-game JSON and per-decision JSON/NPZ, and
recomputes every reported number plus structural invariants.
"""
import json, math, sys, os
from pathlib import Path
import numpy as np
from scipy.stats import t as student_t

ROOT = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments\round13\N30")
RES = ROOT / "results"
GAMES = RES / "games"
ARMS = ("B", "C", "P")
BASES = {"resource": 2550000000, "screen": 2560000000, "confirmation": 2570000000}
DOMAIN = 20062
problems = []
notes = []
SURPLUS = []


def P(msg):
    problems.append(msg)
    print("PROBLEM:", msg)


def strat_ci(a):
    """Four-seat stratified Welch-Satterthwaite t95, as predeclared in N30/PROTOCOL.md
    (strata = game index mod 4, equal weights 1/4)."""
    a = np.asarray(a, float)
    cells = [a[np.arange(len(a)) % 4 == h] for h in range(4)]
    w = 0.25
    terms = [w * w * float(np.var(c, ddof=1)) / len(c) for c in cells]
    v = sum(terms)
    den = sum(tm * tm / (len(c) - 1) for tm, c in zip(terms, cells))
    df = v * v / den
    half = float(student_t.ppf(0.975, df)) * math.sqrt(v)
    m = float(np.mean(a))
    return m, m - half, m + half, df


def tci(a):
    a = np.asarray(a, float)
    m = float(np.mean(a))
    h = float(student_t.ppf(0.975, len(a) - 1)) * float(np.std(a, ddof=1)) / math.sqrt(len(a))
    return m, m - h, m + h


def close(x, y, tol=1e-9, label=""):
    if not (abs(x - y) <= tol * max(1.0, abs(x), abs(y))):
        P(f"mismatch {label}: mine={x!r} theirs={y!r}")
        return False
    return True


def systematic(weights, u, K):
    """Systematic resampling: offsets (u+i)/K against the normalised cumulative."""
    cw = np.cumsum(weights / weights.sum())
    pos = (u + np.arange(K)) / K
    return np.searchsorted(cw, pos, side="left")


def read_decision(d):
    j = json.loads((d.with_suffix(".json")).read_text())
    z = np.load(d.with_suffix(".npz"))
    return j, z


def check_decision(j, z, arm, stage, g, idx, deep):
    tag = f"{stage}/{g:03d}/{arm}/d{idx:02d}"
    # address prefix as predeclared: [base, DOMAIN, g, 99, idx]
    want = [BASES[stage], DOMAIN, g, 99, idx]
    if list(j["address_prefix"]) != want:
        P(f"{tag}: address prefix {j['address_prefix']} != {want}")
    if j["method"] != arm:
        P(f"{tag}: method {j['method']} != {arm}")
    if j["clock"] != "process_time":
        P(f"{tag}: clock {j['clock']}")
    if j["K"] != 16:
        P(f"{tag}: K={j['K']}")
    nb = j["pilot_batches"]
    if j["effective_M"] != nb * 16:
        P(f"{tag}: effective_M {j['effective_M']} != 16*{nb}")
    if not (1 <= nb <= 2048):
        P(f"{tag}: pilot_batches {nb} outside [1,2048]")
    if bool(j["pilot_cap_hit"]) != (nb >= 2048):
        P(f"{tag}: pilot_cap_hit {j['pilot_cap_hit']} vs batches {nb}")
    # sampler_cpu is the OUTER total (cpu0 -> after weights+resampling), so it must be
    # at least pilot+main; the surplus is the post-main weighting/resampling work plus
    # the 1/64 s tick quantisation of this host's process_time.
    inner = j["pilot_cpu"] + j["main_cpu"]
    if j["sampler_cpu"] < inner - 1e-12:
        P(f"{tag}: sampler_cpu {j['sampler_cpu']} < pilot+main {inner}")
    SURPLUS.append(j["sampler_cpu"] - inner)
    # the pilot must have run until CPU >= 0.100 s (or hit the cap)
    if j["pilot_cpu"] < 0.100 - 1e-12 and not j["pilot_cap_hit"]:
        P(f"{tag}: pilot stopped at {j['pilot_cpu']} CPU < 0.100 without cap")
    if not deep:
        return nb
    pw, mw = z["pilot_worlds"], z["main_worlds"]
    if pw.shape[0] != nb * 16 or mw.shape[0] != nb * 16:
        P(f"{tag}: world counts {pw.shape[0]}/{mw.shape[0]} != {nb*16}")
    lw, w = z["logweights"], z["weights"]
    logL, logq = z["main_logL"], z["main_logq"]
    if arm == "B":
        if not np.all(np.isnan(logq)):
            P(f"{tag}: arm B has non-nan logq")
        exp_lw = logL
    elif arm == "C":
        if np.any(np.isnan(logq)):
            P(f"{tag}: arm C has nan logq")
        exp_lw = logL - logq
    else:
        exp_lw = np.zeros_like(logL)
    if not np.allclose(lw, exp_lw, atol=1e-9, equal_nan=True):
        P(f"{tag}: logweights do not match arm-{arm} rule (max dev "
          f"{np.nanmax(np.abs(lw - exp_lw))})")
    # weights are the normalised exp of logweights (shift-invariant)
    ew = np.exp(lw - np.max(lw))
    ew = ew / ew.sum()
    if not np.allclose(w, ew, atol=1e-10):
        P(f"{tag}: weights != softmax(logweights), max dev {np.max(np.abs(w-ew)):.3g}")
    ess = (w.sum() ** 2) / (w ** 2).sum()
    close(ess, j["ess"], 1e-7, f"{tag} ess")
    close(float(np.max(w) / w.sum()), j["max_weight"], 1e-9, f"{tag} max_weight")
    idxs = z["indices"]
    if idxs.shape[0] != 16:
        P(f"{tag}: {idxs.shape[0]} resampled indices, want 16")
    mine = systematic(w, j["resampling_u"], 16)
    if not np.array_equal(np.sort(mine), np.sort(idxs)):
        P(f"{tag}: systematic resampling indices differ: mine {mine[:6]} theirs {idxs[:6]}")
    uo = len(set(map(tuple, mw[idxs].tolist())))
    if uo != j["unique_output_worlds"]:
        P(f"{tag}: unique_output_worlds {j['unique_output_worlds']} != {uo}")
    up = len(set(map(tuple, mw.tolist())))
    if up != j["unique_proposals"]:
        P(f"{tag}: unique_proposals {j['unique_proposals']} != {up}")
    # chosen action must maximise the recorded scores (lowest card on ties)
    sc = {int(k): v for k, v in j["scores"].items()}
    best = max(sc.values())
    want_c = min(k for k, v in sc.items() if v == best)
    if j["chosen"] != want_c:
        P(f"{tag}: chosen {j['chosen']} but argmax/lowest-card is {want_c} ({sc})")
    # legal mask must contain every scored card and the chosen one
    legal = int(j["legal"])
    for k in sc:
        if not (legal >> k) & 1:
            P(f"{tag}: scored card {k} not legal")
    if len(sc) < 2:
        P(f"{tag}: decision recorded with {len(sc)} legal action(s) (should be non-forced)")
    # declared search conditions: NT, <=3 cards in hand
    info = j["info"]
    if info["trump"] != -1:
        P(f"{tag}: searched a non-NT round (trump={info['trump']})")
    nh = bin(int(info["hand"])).count("1")
    if nh > 3:
        P(f"{tag}: searched with {nh} cards in hand (>3)")
    if info["seat"] != g % 4:
        P(f"{tag}: seat {info['seat']} != g%4 {g%4}")
    return nb


def main():
    deep_every = int(os.environ.get("DEEP_EVERY", "10"))
    out = {}
    for stage in ("screen", "confirmation"):
        n = 300
        rows = {a: [] for a in ARMS}
        per_dec = {a: {"nb": [], "ndec": 0, "deep": 0} for a in ARMS}
        for g in range(n):
            folder = GAMES / stage / f"{g:03d}"
            if not (folder / "complete.json").exists():
                P(f"{stage}/{g:03d}: no complete.json")
            seen_seed = set()
            for a in ARMS:
                j = json.loads((folder / f"{a}.json").read_text())
                rows[a].append(j)
                if j["stage"] != stage or j["g"] != g or j["arm"] != a:
                    P(f"{stage}/{g:03d}/{a}: header mismatch")
                if j["seed"] != BASES[stage] + g:
                    P(f"{stage}/{g:03d}/{a}: seed {j['seed']} != {BASES[stage]+g}")
                seen_seed.add(j["seed"])
                if j["hero"] != g % 4:
                    P(f"{stage}/{g:03d}/{a}: hero {j['hero']} != g%4")
                # totals must equal the per-round score sums
                tot = np.sum(np.array(j["round_scores"], float), axis=0)
                if not np.allclose(tot, j["totals"]):
                    P(f"{stage}/{g:03d}/{a}: totals != sum(round_scores)")
                if len(j["round_scores"]) != 25:
                    P(f"{stage}/{g:03d}/{a}: {len(j['round_scores'])} rounds")
                # exact-hit scoring: 10+bid on a hit, 0 on a miss
                for ri, (bd, tk, sc) in enumerate(zip(j["bids"], j["tricks"], j["round_scores"])):
                    for p in range(4):
                        want = (10 + bd[p]) if bd[p] == tk[p] else 0
                        if sc[p] != want:
                            P(f"{stage}/{g:03d}/{a}: r{ri} p{p} score {sc[p]} != {want}")
                h = j["hero"]
                want_tie = int(j["totals"][h] == max(j["totals"]))
                if j["ties_as_win"] != want_tie:
                    P(f"{stage}/{g:03d}/{a}: ties_as_win {j['ties_as_win']} != {want_tie}")
                # per-decision records
                ds = sorted((folder / a).glob("d*.npz"))
                if len(ds) != j["active_decisions"]:
                    P(f"{stage}/{g:03d}/{a}: {len(ds)} decision files != active_decisions {j['active_decisions']}")
                deep = (g % deep_every == 0)
                scpu = swall = pcpu = mcpu = 0.0
                caps = 0
                esss, uos, ems = [], [], []
                for k, d in enumerate(ds):
                    dj, dz = read_decision(d)
                    check_decision(dj, dz, a, stage, g, k, deep)
                    if deep:
                        per_dec[a]["deep"] += 1
                    per_dec[a]["nb"].append(dj["pilot_batches"])
                    per_dec[a]["ndec"] += 1
                    scpu += dj["sampler_cpu"]; swall += dj["sampler_wall"]
                    pcpu += dj["pilot_cpu"]; mcpu += dj["main_cpu"]
                    caps += int(dj["pilot_cap_hit"])
                    esss.append(dj["ess"]); uos.append(dj["unique_output_worlds"]); ems.append(dj["effective_M"])
                    dz.close()
                close(scpu, j["sampler_cpu"], 1e-9, f"{stage}/{g:03d}/{a} sampler_cpu sum")
                close(swall, j["sampler_wall"], 1e-9, f"{stage}/{g:03d}/{a} sampler_wall sum")
                close(pcpu, j["pilot_cpu"], 1e-9, f"{stage}/{g:03d}/{a} pilot_cpu sum")
                close(mcpu, j["main_cpu"], 1e-9, f"{stage}/{g:03d}/{a} main_cpu sum")
                if caps != j["pilot_cap_hits"]:
                    P(f"{stage}/{g:03d}/{a}: pilot_cap_hits {j['pilot_cap_hits']} != {caps}")
                if esss:
                    close(float(np.mean(esss)), j["ess_mean"], 1e-9, f"{stage}/{g:03d}/{a} ess_mean")
                    close(float(np.mean(uos)), j["unique_output_mean"], 1e-9, f"{stage}/{g:03d}/{a} uo_mean")
                    close(float(np.mean(ems)), j["effective_M_mean"], 1e-9, f"{stage}/{g:03d}/{a} eM_mean")
            if len(seen_seed) != 1:
                P(f"{stage}/{g:03d}: arms do not share one deal seed: {seen_seed}")
            if g % 25 == 0:
                print(f"  {stage} block {g} read", flush=True)

        def hero(j):
            return j["totals"][j["hero"]]
        theirs = json.loads((RES / f"{stage}_summary.json").read_text())
        mine = {"stage": stage, "n": n, "contrasts": {}, "ratios": {}}
        for x, y in (("C", "B"), ("P", "B"), ("P", "C")):
            key = f"{x}-{y}"
            dd = {
                "score": [hero(a) - hero(b) for a, b in zip(rows[x], rows[y])],
                "ties_as_win": [a["ties_as_win"] - b["ties_as_win"] for a, b in zip(rows[x], rows[y])],
                "table_total": [sum(a["totals"]) - sum(b["totals"]) for a, b in zip(rows[x], rows[y])],
                "mean_opponent": [(sum(a["totals"]) - hero(a)) / 3 - (sum(b["totals"]) - hero(b)) / 3
                                  for a, b in zip(rows[x], rows[y])],
                "active_decisions": [a["active_decisions"] - b["active_decisions"] for a, b in zip(rows[x], rows[y])],
            }
            mine["contrasts"][key] = {}
            for metric, vals in dd.items():
                m, lo, hi, df = strat_ci(vals)
                mine["contrasts"][key][metric] = [m, lo, hi, df]
                th = theirs["contrasts"][key][metric]
                for nm, a_, b_ in (("mean", m, th["mean"]), ("lower", lo, th["lower"]),
                                   ("upper", hi, th["upper"]), ("df", df, th["df"])):
                    close(a_, b_, 1e-7, f"{stage} {key} {metric} {nm}")
        for x in ("C", "P"):
            ok = [(a, b) for a, b in zip(rows[x], rows["B"]) if a["sampler_cpu"] > 0 and b["sampler_cpu"] > 0]
            rr = {}
            rr["per_game_cpu"] = tci([a["sampler_cpu"] / b["sampler_cpu"] for a, b in ok])
            rr["geometric_cpu_logratio"] = tci([math.log(a["sampler_cpu"] / b["sampler_cpu"]) for a, b in ok])
            rr["pooled_cpu"] = sum(a["sampler_cpu"] for a, b in ok) / sum(b["sampler_cpu"] for a, b in ok)
            rr["per_game_wall"] = tci([a["sampler_wall"] / b["sampler_wall"] for a, b in ok])
            okm = [(a, b) for a, b in ok if a["main_cpu"] > 0 and b["main_cpu"] > 0]
            rr["main_phase_cpu"] = tci([a["main_cpu"] / b["main_cpu"] for a, b in okm])
            rr["n_ok"] = len(ok)
            mine["ratios"][f"{x}/B"] = rr
            th = theirs["ratios"][f"{x}/B"]
            for k in ("per_game_cpu", "geometric_cpu_logratio", "per_game_wall", "main_phase_cpu"):
                for i, nm in enumerate(("mean", "lower", "upper")):
                    close(rr[k][i], th[k][nm], 1e-7, f"{stage} {x}/B {k} {nm}")
            close(rr["pooled_cpu"], th["pooled_cpu"], 1e-9, f"{stage} {x}/B pooled")
            if th["n_games_with_search_both"] != len(ok):
                P(f"{stage} {x}/B n_ok {th['n_games_with_search_both']} != {len(ok)}")
        cb = mine["ratios"]["C/B"]["per_game_cpu"]
        matched = bool(0.9 <= cb[0] <= 1.1 and cb[1] >= 0.8 and cb[2] <= 1.2)
        if matched != bool(theirs["C_B_cpu_matched_at_game_level"]):
            P(f"{stage}: gate verdict {theirs['C_B_cpu_matched_at_game_level']} != mine {matched}")
        mine["C_B_cpu_matched_at_game_level"] = matched
        caps = {a: int(sum(r["pilot_cap_hits"] for r in rows[a])) for a in ARMS}
        if caps != theirs["pilot_cap_hits"]:
            P(f"{stage}: pilot cap hits {theirs['pilot_cap_hits']} != {caps}")
        mine["pilot_cap_hits"] = caps
        mine["arm_means"] = {a: {
            "hero_score": float(np.mean([hero(r) for r in rows[a]])),
            "ess": float(np.mean([r["ess_mean"] for r in rows[a]])),
            "unique_output": float(np.mean([r["unique_output_mean"] for r in rows[a]])),
            "sampler_cpu_per_game": float(np.mean([r["sampler_cpu"] for r in rows[a]])),
            "active_total": int(sum(r["active_decisions"] for r in rows[a])),
        } for a in ARMS}
        for a in ARMS:
            for k in ("hero_score", "ess", "unique_output", "sampler_cpu_per_game"):
                close(mine["arm_means"][a][k], theirs["arm_means"][a][k], 1e-7, f"{stage} {a} {k}")
        mine["n_games_total"] = 3 * n
        mine["decisions_checked"] = {a: per_dec[a]["ndec"] for a in ARMS}
        mine["decisions_deep_checked"] = {a: per_dec[a]["deep"] for a in ARMS}
        out[stage] = mine
        print(f"{stage} done; problems so far {len(problems)}", flush=True)

    # decision rule, applied to my own numbers
    verdict = {}
    for key in ("C-B", "P-B", "P-C"):
        s = out["screen"]["contrasts"][key]["score"]
        c = out["confirmation"]["contrasts"][key]["score"]
        both_above = s[1] > 0 and c[1] > 0
        both_below = s[2] < 0 and c[2] < 0
        verdict[key] = {
            "screen": s[:3], "confirmation": c[:3],
            "reading": "better" if both_above else ("worse" if both_below else "no replicated difference"),
        }
    out["verdict"] = verdict
    out["problems"] = problems
    out["n_problems"] = len(problems)
    import numpy as _np
    sp = _np.array(SURPLUS)
    out["sampler_cpu_surplus_over_pilot_plus_main"] = {
        "n": int(sp.size), "mean": float(sp.mean()), "max": float(sp.max()),
        "frac_nonzero": float((sp > 1e-12).mean())}
    print("surplus:", out["sampler_cpu_surplus_over_pilot_plus_main"])
    (Path(sys.argv[1]) if len(sys.argv) > 1 else Path("audit_n30_out.json")).write_text(json.dumps(out, indent=1))
    print(json.dumps(verdict, indent=1))
    print("TOTAL PROBLEMS:", len(problems))


if __name__ == "__main__":
    main()
