"""Independent auditor reader for N23/N26/N28 timing records. Read-only on project."""
import json, math, os, sys, glob, statistics
from pathlib import Path
import numpy as np

R = Path(sys.argv[1])  # round13 dir
OUT = Path(sys.argv[2])

# ---- own t quantile: Simpson integration of Student t pdf + bisection
def tpdf(x, v):
    c = math.exp(math.lgamma((v + 1) / 2) - math.lgamma(v / 2)) / math.sqrt(v * math.pi)
    return c * (1 + x * x / v) ** (-(v + 1) / 2)
def tcdf_upper_half(x, v, n=20000):  # integral 0..x
    h = x / n; s = tpdf(0, v) + tpdf(x, v)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * tpdf(i * h, v)
    return s * h / 3
def tq975(v):
    lo, hi = 1.0, 20.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if 0.5 + tcdf_upper_half(mid, v) < 0.975: lo = mid
        else: hi = mid
    return (lo + hi) / 2
TQ = {}
def ci(a):
    a = [float(x) for x in a]; n = len(a); m = sum(a) / n
    sd = statistics.stdev(a)
    if n - 1 not in TQ: TQ[n - 1] = tq975(n - 1)
    h = TQ[n - 1] * sd / math.sqrt(n)
    return dict(mean=m, lower=m - h, upper=m + h, n=n)
def gate(c):  # point in [.9,1.1] and CI in [.8,1.2]
    return .9 <= c['mean'] <= 1.1 and c['lower'] >= .8 and c['upper'] <= 1.2

def rows(folder):
    out = []
    for p in sorted(folder.glob('r*.json')):
        d = json.loads(p.read_text()); d['_npz'] = str(p.with_suffix('.npz')); out.append(d)
    return out
def distinct_out(npz, wkey):
    z = np.load(npz); w = z[wkey]; idx = z['indices']
    return len({tuple(map(int, w[i])) for i in idx})

res = {}
# ================= N23
n23 = {}
GRID = [16, 32, 48, 64, 96, 128, 192, 256, 384, 512, 768, 1024]
for stage in ('calibration', 'validation'):
    games = sorted((R / 'N23/results' / stage).glob('[0-9][0-9]'))
    per = {}
    for gdir in games:
        per[gdir.name] = rows(gdir)
    n23[stage] = per
cal = {}
seeds = {}
for M in GRID:
    rat, pooled_c, pooled_b, dec_rat = [], 0, 0, []
    for g, rs in n23['calibration'].items():
        B = {r['round_index']: r for r in rs if r['actual_method'] == 'B'}
        C = {r['round_index']: r for r in rs if r['actual_method'] == 'C' and r['effective_M'] == M}
        assert set(B) == set(C) and B
        cb = np.mean([B[k]['sampler_sec'] for k in B]); cc = np.mean([C[k]['sampler_sec'] for k in B])
        rat.append(cc / cb); pooled_c += sum(C[k]['sampler_sec'] for k in B); pooled_b += sum(B[k]['sampler_sec'] for k in B)
        dec_rat.append(np.mean([C[k]['sampler_sec'] / B[k]['sampler_sec'] for k in B]))
    cal[M] = dict(ci=ci(rat), source_ratios=rat, pooled_ratio_of_sums=pooled_c / pooled_b, mean_of_decision_ratio_ci=ci(dec_rat))
best = min(GRID, key=lambda M: (abs(cal[M]['ci']['mean'] - 1), M))
n23_out = dict(calibration={str(M): cal[M] for M in GRID}, selected=best, cal_pass=.9 <= cal[best]['ci']['mean'] <= 1.1)
# validation
rat, prim, prim_json, ndec, dec_rat, search_c, search_b = [], [], [], 0, [], [], []
phase_bad = 0; pc = pb = 0
for g, rs in n23['validation'].items():
    B = {r['round_index']: r for r in rs if r['actual_method'] == 'B'}
    C = {r['round_index']: r for r in rs if r['actual_method'] == 'C'}
    assert set(B) == set(C) and all(r['effective_M'] == best for r in C.values()) and all(r['effective_M'] == 256 for r in B.values())
    ndec += len(B) + len(C)
    for r in list(B.values()) + list(C.values()):
        s = r['proposal_sec'] + r['likelihood_sec'] + r['resampling_sec']
        if s > r['sampler_sec'] + 1e-12: phase_bad += 1
    rat.append(np.mean([C[k]['sampler_sec'] for k in B]) / np.mean([B[k]['sampler_sec'] for k in B]))
    pc += sum(C[k]['sampler_sec'] for k in B); pb += sum(B[k]['sampler_sec'] for k in B)
    dec_rat.append(np.mean([C[k]['sampler_sec'] / B[k]['sampler_sec'] for k in B]))
    prim.append(np.mean([distinct_out(C[k]['_npz'], 'worlds') - distinct_out(B[k]['_npz'], 'worlds') for k in B]))
    prim_json.append(np.mean([C[k]['selected_distinct_worlds'] - B[k]['selected_distinct_worlds'] for k in B]))
    search_c.append(np.mean([C[k]['search_sec'] for k in B])); search_b.append(np.mean([B[k]['search_sec'] for k in B]))
v = ci(rat)
n23_out['validation'] = dict(ratio=v, source_ratios=rat, gate=gate(v), pooled_ratio_of_sums=pc / pb, mean_of_decision_ratio_ci=ci(dec_rat),
                             primary_from_npz=ci(prim), primary_from_json=ci(prim_json), arm_decisions=ndec, phase_sum_exceeds_total=phase_bad,
                             search_sec_mean_C=float(np.mean(search_c)), search_sec_mean_B=float(np.mean(search_b)))
# calibration M=128 per-game ratio vs validation (transfer)
# seeds / disjointness
def snapseeds(task, stage):
    out = []
    for gdir in sorted((R / task / 'results' / stage).glob('[0-9][0-9]')):
        s = json.loads((gdir / 'snapshots.json').read_text()); out.append(s['seed'])
    return out
n23_out['seeds'] = {st: snapseeds('N23', st) for st in ('calibration', 'validation')}
cal_n = sum(len(rs) for rs in n23['calibration'].values())
n23_out['calibration_arm_decisions'] = cal_n
res['N23'] = n23_out

# ================= N26 / N28
def controller(task, wallkey, cpukey=None):
    out = {}
    for stage in ('calibration', 'validation'):
        rat, ratw, div_npz, div_json, main_rat, mainw_rat = [], [], [], [], [], []
        caps = 0; nd = 0; bad = []; pilot_share = []; wall_over_cpu = []; ticks_main = []; cpu_vals = []
        pilot_eq_main_len = True; lw_ok = True
        for gdir in sorted((R / task / 'results' / stage).glob('[0-9][0-9]')):
            rs = rows(gdir)
            B = {r['round_index']: r for r in rs if r['method'] == 'B'}; C = {r['round_index']: r for r in rs if r['method'] == 'C'}
            assert set(B) == set(C) and B
            nd += len(rs)
            key = cpukey or wallkey
            rat.append(sum(C[k][key] for k in B) / sum(B[k][key] for k in B))
            if cpukey: ratw.append(sum(C[k][wallkey] for k in B) / sum(B[k][wallkey] for k in B))
            mk = 'main_seconds'
            main_rat.append(sum(C[k][mk] for k in B) / max(1e-12, sum(B[k][mk] for k in B)))
            if cpukey: mainw_rat.append(sum(C[k]['main_wall_seconds'] for k in B) / sum(B[k]['main_wall_seconds'] for k in B))
            for r in rs:
                caps += bool(r['pilot_cap_hit'])
                z = np.load(r['_npz'])
                if len(z['main_worlds']) != 16 * r['pilot_batches'] or len(z['pilot_worlds']) != 16 * r['pilot_batches']: pilot_eq_main_len = False
                lw = z['main_logL'] if r['method'] == 'B' else z['main_logL'] - z['main_logq']
                if not np.allclose(lw, z['logweights']): lw_ok = False
                if r['pilot_seconds'] + r['main_seconds'] > r['sampler_seconds'] + 1e-12: bad.append(r['_npz'])
                pilot_share.append(r['pilot_seconds'] / r['sampler_seconds'] if r['sampler_seconds'] > 0 else float('nan'))
                if cpukey:
                    wall_over_cpu.append(r[wallkey] / r[cpukey] if r[cpukey] > 0 else float('inf'))
                    cpu_vals.append(r[cpukey]); ticks_main.append(r['main_seconds'])
            div_npz.append(np.mean([distinct_out(C[k]['_npz'], 'main_worlds') - distinct_out(B[k]['_npz'], 'main_worlds') for k in B]))
            div_json.append(np.mean([C[k]['unique_output_worlds'] - B[k]['unique_output_worlds'] for k in B]))
        c = ci(rat)
        o = dict(primary_ratio=c, gate=gate(c) and caps == 0, source_ratios=rat, caps=caps, arm_decisions=nd,
                 diversity_npz=ci(div_npz), diversity_json=ci(div_json), main_only_ratio=ci(main_rat),
                 pilot_plus_main_exceeds_total=len(bad), main_len_eq_16N=pilot_eq_main_len, logweights_match=lw_ok,
                 pilot_share_median=float(np.nanmedian(pilot_share)), pilot_share_min=float(np.nanmin(pilot_share)))
        if cpukey:
            cw = ci(ratw); o['wall_ratio'] = cw; o['wall_gate_if_applied'] = gate(cw); o['main_wall_ratio'] = ci(mainw_rat)
            cv = np.array(cpu_vals); q = 1 / 64
            o['cpu_tick_quantized_frac'] = float(np.mean(np.abs(cv / q - np.round(cv / q)) < 1e-6))
            o['cpu_total_median'] = float(np.median(cv)); o['cpu_main_median'] = float(np.median(ticks_main))
            o['main_cpu_zero_count'] = int(np.sum(np.array(ticks_main) == 0))
            o['wall_over_cpu_median'] = float(np.median(wall_over_cpu)); o['wall_over_cpu_p10_p90'] = [float(np.percentile(wall_over_cpu, 10)), float(np.percentile(wall_over_cpu, 90))]
        out[stage] = o
    out['seeds'] = {st: snapseeds(task, st) for st in ('calibration', 'validation')}
    return out
res['N26'] = controller('N26', 'sampler_seconds')
res['N28'] = controller('N28', 'sampler_wall_seconds', 'sampler_cpu_seconds')
res['t_quantiles_own'] = {str(k): v for k, v in TQ.items()}

# game artifacts
def game_files(task):
    hits = []
    for p in (R / task).rglob('*'):
        n = p.name.lower()
        if p.is_file() and any(s in str(p.relative_to(R / task)).lower() for s in ('screen', 'confirmation', 'resource', 'game_')) : hits.append(str(p.relative_to(R / task)))
    return hits
res['game_like_files'] = {t: game_files(t) for t in ('N23', 'N26', 'N28')}
OUT.write_text(json.dumps(res, indent=1, default=float))
print(json.dumps(res, indent=1, default=float)[:200])
