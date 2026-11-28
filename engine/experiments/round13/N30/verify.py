"""Independent N30 reader (written separately from run.py's summary; imports nothing from lib30/run).

From the raw per-arm game JSONs only: checks completeness, seat = g%4, seed = base+g, totals = sum of round
scores, scores = 10+bid on exact hit else 0, tricks sum to round size, dealer hook (last bid never makes the
sum equal n), identical non-searched behaviour is NOT assumed. Recomputes every contrast with its own
four-seat stratified Welch interval (own Satterthwaite df; t quantile from scipy only), and compares with
results/<stage>_summary.json to 1e-9. Writes results/verification.json.
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import t as tdist

T = Path(__file__).resolve().parent / "results"
BASES = {"screen": 2560000000, "confirmation": 2570000000}
ARMS = ("B", "C", "P")
LADDER = list(range(13, 0, -1)) + list(range(2, 14))


def welch_strat(x):
    x = np.asarray(x, float)
    seats = [x[h::4] for h in range(4)]
    v = [s.var(ddof=1) / len(s) / 16 for s in seats]
    V = sum(v)
    df = V * V / sum(vi * vi / (len(s) - 1) for vi, s in zip(v, seats)) if V > 0 else None
    m = x.mean()
    h = tdist.ppf(.975, df) * np.sqrt(V) if df else 0.0
    return m, m - h, m + h


def main():
    report, problems = {}, []
    for stage, base in BASES.items():
        d = T / "games" / stage
        n = len([p for p in d.glob("*") if (p / "complete.json").exists()]) if d.exists() else 0
        G = []
        for g in range(n):
            row = {}
            for a in ARMS:
                r = json.loads((d / f"{g:03d}" / f"{a}.json").read_text())
                if r["g"] != g or r["hero"] != g % 4 or r["seed"] != base + g or r["arm"] != a:
                    problems.append((stage, g, a, "identity"))
                rs = np.array(r["round_scores"])
                if not np.allclose(rs.sum(0), r["totals"]):
                    problems.append((stage, g, a, "totals"))
                for k, (bids, tricks, sc) in enumerate(zip(r["bids"], r["tricks"], r["round_scores"])):
                    nc = LADDER[k]
                    if sum(tricks) != nc:
                        problems.append((stage, g, a, "tricks", k))
                    if sum(bids) == nc:
                        problems.append((stage, g, a, "hook", k))
                    for b, tk, s in zip(bids, tricks, sc):
                        if s != (10 + b if b == tk else 0):
                            problems.append((stage, g, a, "score", k))
                row[a] = r
            G.append(row)
        hero = lambda r: r["totals"][r["hero"]]  # noqa: E731
        out = {"n_blocks": n}
        for x, y in (("C", "B"), ("P", "B"), ("P", "C")):
            out[f"{x}-{y}"] = {
                "score": welch_strat([hero(b[x]) - hero(b[y]) for b in G]),
                "ties_as_win": welch_strat([int(hero(b[x]) == max(b[x]["totals"])) - int(hero(b[y]) == max(b[y]["totals"])) for b in G]),
            }
        cpu = np.array([b["C"]["sampler_cpu"] / b["B"]["sampler_cpu"] for b in G if b["B"]["sampler_cpu"] > 0 and b["C"]["sampler_cpu"] > 0])
        m = cpu.mean(); h = tdist.ppf(.975, len(cpu) - 1) * cpu.std(ddof=1) / np.sqrt(len(cpu))
        out["C/B_cpu"] = (float(m), float(m - h), float(m + h), int(len(cpu)))
        sp = T / f"{stage}_summary.json"
        if sp.exists():
            S = json.loads(sp.read_text())
            for c in ("C-B", "P-B", "P-C"):
                for k in ("score", "ties_as_win"):
                    a = S["contrasts"][c][k]
                    mine = out[c][k]
                    if max(abs(a["mean"] - mine[0]), abs(a["lower"] - mine[1]), abs(a["upper"] - mine[2])) > 1e-9:
                        problems.append((stage, c, k, "summary mismatch", a, mine))
            cb = S["ratios"]["C/B"]["per_game_cpu"]
            if abs(cb["mean"] - out["C/B_cpu"][0]) > 1e-9:
                problems.append((stage, "cpu ratio mismatch"))
        report[stage] = {k: (list(map(float, v)) if isinstance(v, tuple) else v) for k, v in out.items()
                         if not isinstance(v, dict)}
        report[stage].update({c: {k: list(map(float, out[c][k])) for k in out[c]} for c in ("C-B", "P-B", "P-C")})
    report["problems"] = [list(map(str, p)) for p in problems]
    report["pass"] = not problems
    (T / "verification.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1)[:3000])
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
