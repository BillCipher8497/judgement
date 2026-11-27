"""Auditor's independent N24 recount from saved theta + N22 raw integer tables. No optimizer."""
import json, os, math
from fractions import Fraction as F
from pathlib import Path
import numpy as np

R13 = Path(r'C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments\round13')
OUT = Path(__file__).parent
sel = json.loads((R13/'N22/results/selection.json').read_text())
rows = []
files_seen = set()
for tag, s in sel.items():
    assert len(s['indices']) == 32 and len(set(s['indices'])) == 32
    for kid in s['indices']:
        with np.load(R13/'N22/results'/tag/f'{kid:07d}.npz') as d:
            owners = d['owners'].astype(int); post = d['posterior'].astype(int); Q = d['Q'].astype(int); actions = d['actions'].tolist()
        W, U = owners.shape
        feats = np.zeros((W, 3*U))
        for c in range(U):
            for k in range(3):
                feats[:, 3*c+k] = owners[:, c] == k
        mu = feats[post].mean(0)
        truth = [F(int(Q[post, a].sum()), len(post)) for a in range(Q.shape[1])]
        best = max(truth)
        relevant = min(truth) < max(truth)
        per = {}
        for name in ('default', 'tight'):
            p = R13/'N24/results'/tag/f'{kid:07d}_{name}.json'
            files_seen.add(p.name)
            r = json.loads(p.read_text())
            th = np.array(r['theta'], float)
            e = feats @ th
            mx = e.max(); z = mx + math.log(np.exp(e - mx).sum())
            prob = np.exp(e - z)
            grad = feats.T @ prob - mu
            res = float(np.abs(grad).max())
            kl = z - th @ mu - math.log(len(post))
            vals = prob @ Q
            choice = int(np.flatnonzero(vals >= vals.max() - 1e-10)[0])
            srt = np.sort(vals); margin = float(srt[-1] - srt[-2])
            near = [a for a in range(len(vals)) if vals[a] >= vals.max() - 1e-6]
            regret = best - truth[choice]
            per[name] = dict(theta=th, success=r['optimizer_success'], msg=r['optimizer_message'], nit=r['iterations'],
                             res=res, flag_res=res > 1e-8, margin=margin, amb=margin < 1e-6, choice=choice,
                             regret=regret, near=near, near_regrets=[str(best - truth[a]) for a in near],
                             second_true_gap=None,
                             match=(choice == r['choice_index'] and abs(res - r['max_holder_marginal_error_numeric']) < 1e-12
                                    and abs(kl - r['joint_KL_numeric']) < 1e-9 and str(regret) == r['true_regret_exact']
                                    and relevant == r['decision_relevant'] and (res <= 1e-8) == r['marginal_threshold_pass']
                                    and (margin >= 1e-6) == r['action_unambiguous']
                                    and [str(t) for t in truth] == r['true_values_exact']
                                    and np.allclose(prob, r['probabilities'], rtol=0, atol=1e-13)),
                             mtime=os.path.getmtime(p))
        d0, d1 = per['default'], per['tight']
        rows.append(dict(tag=tag, key=kid, relevant=relevant, W=W, n_actions=len(truth),
                         same_theta=bool(np.array_equal(d0['theta'], d1['theta'])),
                         **{f'{n}_{k}': (v if not isinstance(v, (F, np.ndarray)) else (str(v) if isinstance(v, F) else None))
                            for n, dd in per.items() for k, v in dd.items() if k != 'theta'}))
# files in folder vs expected
extra = []
for tag in sel:
    for f in os.listdir(R13/'N24/results'/tag):
        if f not in files_seen and f not in ('contexts.json', 'summary.json'):
            extra.append((tag, f))
out = {'rows': rows, 'extra_files': extra}
(OUT/'b_n24.json').write_text(json.dumps(out, indent=1, default=str))

def tally(rs, fit):
    return dict(n=len(rs), relevant=sum(r['relevant'] for r in rs),
                pos_regret_relevant=sum(r['relevant'] and F(r[f'{fit}_regret']) > 0 for r in rs),
                pos_regret_any=sum(F(r[f'{fit}_regret']) > 0 for r in rs),
                solver_fail=sum(not r[f'{fit}_success'] for r in rs),
                res_flag=sum(r[f'{fit}_flag_res'] for r in rs),
                amb_relevant=sum(r['relevant'] and r[f'{fit}_amb'] for r in rs),
                amb_all=sum(r[f'{fit}_amb'] for r in rs),
                max_res=max(r[f'{fit}_res'] for r in rs),
                all_match=all(r[f'{fit}_match'] for r in rs),
                max_nit=max(r[f'{fit}_nit'] for r in rs))
for tag in sel:
    rs = [r for r in rows if r['tag'] == tag]
    for fit in ('default', 'tight'):
        print(tag, fit, tally(rs, fit))
print('ALL default', tally(rows, 'default')); print('ALL tight', tally(rows, 'tight'))
print('same theta all', all(r['same_theta'] for r in rows), 'choices stable', all(r['default_choice'] == r['tight_choice'] for r in rows))
print('extra files', extra)
from collections import Counter
print('messages', Counter(r['default_msg'] for r in rows), Counter(r['tight_msg'] for r in rows))
print('mtime span', min(min(r['default_mtime'], r['tight_mtime']) for r in rows), max(max(r['default_mtime'], r['tight_mtime']) for r in rows))
print('-- relevant contexts')
for r in rows:
    if r['relevant']:
        print(r['tag'], r['key'], 'choice', r['default_choice'], 'regret', r['default_regret'], 'margin %.3g' % r['default_margin'],
              'res %.2g' % r['default_res'], 'succ', r['default_success'], 'near', r['default_near'], r['default_near_regrets'])
print('-- flagged irrelevant? (any flag)')
print(sum(1 for r in rows if not r['relevant'] and (r['default_flag_res'] or not r['default_success'] or r['default_amb'])))
