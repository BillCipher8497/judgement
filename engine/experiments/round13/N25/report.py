import json
from pathlib import Path
from fractions import Fraction as F
T=Path(__file__).resolve().parent
d=json.loads((T/'results/complete.json').read_text());v=json.loads((T/'results/verification.json').read_text());assert d['counts']==v['counts']
lines=['# N25 — rigorous finite product-oracle decision certificates','','**Separate Codex checks passed; new proof interpretation pending Claude external audit.**','',
'All 19 decision-relevant contexts in the fixed 64-context N22 subset have entropy-to-decision certificates excluding every truly inferior action from the ideal maximum-entropy moment-matching distribution. The other 45 contexts have equal true action values and are reported separately, not counted as powered successes. No sampling CI applies to these deterministic finite certificates.','',
'The certificates do not remove or change any N24 optimizer failure, marginal-residual flag or saved theta. They use an exact feasible rational belief as an entropy lower bound and the existing finite potentials as a dual upper bound. Correctly-rounded Decimal exp/ln enclosures and exact rational arithmetic propagate the entropy gap into a Pinsker payoff-contrast error bound. Every required strict decision inequality passes. The proof, its interpretation as the product-family dual closure, and implementation remain pending external review.','',
'The fixed reconstruction sequence fell back to the exact true posterior at 13 of 64 contexts; all attempts and failures are retained. No denominator, mixture, threshold, optimizer or population was retuned. P is a valid entropy lower bound even when it gives a loose bound.','',
'| condition / key | selected index | comparisons against inferior actions | largest entropy-gap upper bound (approximation of saved exact bound) | certified |','|---|---:|---:|---:|---|']
for p in sorted((T/'results').glob('*/*.json')):
 r=json.loads(p.read_text())
 if not r.get('decision_relevant'):continue
 lines.append(f"| {r['tag']}/{r['key_id']} | {r['selected_action']} | {len(r['comparisons'])} | {float(F(r['entropy_gap_upper_exact'])):.12g} | {r['certified_relevant']} |")
lines += ['', 'The independent reader imports no optimizer, QR, primary entropy or interval code. It checks every exact feasible moment and recomputes all 64 entropy brackets and contrasts with independently assembled 75-digit enclosures, versus the primary 100-digit path. Both paths share Python Decimal correctly-rounded transcendental primitives; rational-series fixtures independently bracket exp(1/8) and ln(2), but this is not a fully independent transcendental implementation or external investigator.','',
'N22 remains an exact counterexample for arbitrary marginal-consistent beliefs; N25 does not contradict it. These finite product-oracle decisions do not prove universal product sufficiency, learned-model accuracy, fresh-hand generalization, a neural gain or a 52-card policy result. True-optimal action ties need not be separated; every truly inferior action is excluded. All original N24 flags and nonbinding-cap nulls remain in place.','',
'Files: PROTOCOL.md, BOUND_PENDING_EXTERNAL.md, intervals.py, run.py, self_check.py, verify.py, all 64 exact q/interval/inequality records, sources/input hashes, progress/complete/verification receipts. No RNG, new seeds, refits, game draws, core/policy changes, commit or push. Absolute deadlines/commands and append-only checkpoints are in STATUS.txt.']
(T/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('N25 finite certification report written',flush=True)
