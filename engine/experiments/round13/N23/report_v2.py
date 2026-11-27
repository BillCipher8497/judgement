import json
from pathlib import Path
T=Path(__file__).resolve().parent
def fmt(d):return f"{d['mean']:.8g} [{d['lower']:.8g}, {d['upper']:.8g}], n={d['n']} source games, paired t95% df7"
def main():
 c=json.loads((T/'results/corrected/calibration.json').read_text());v=json.loads((T/'results/corrected/validation.json').read_text()) if c['calibration_pass'] else None
 lines=['# N23 — corrected-proposal matched-state calibration','','**Local pending Claude external review. No game-performance intervention.**','',
'Each B/C comparison uses the same detached own/public observation, common proposal/resampling root tapes and rotated execution order. B weights uniform structural proposals by L; C weights the frozen N1 product proposal by L/q, targeting the same declared smoothed bid-likelihood law. ESS is computed from actual corrected weights, not a weight-one surrogate. No adaptive resets or silent fallback is used.','',
'Calibration uses eight source games, independent validation another eight if the fixed calibration gate passes. Within-source snapshots are clustered; no decision-level pseudo-replication. Timings are conditional on this machine and shared unrelated load, with frozen model loading outside timing. Search is unrun/null during calibration and separately timed on validation only. Sampler-time matching is not a claim of equal full-game compute.','',
'| calibration C M | C/B source-game sampler ratio [95% CI] |','|---|---|']
 for M,r in c['grid'].items():lines.append(f"| {M} | {fmt(r['sampler_ratio'])} |")
 lines+=['',f"Selected M={c['M_selected']}; calibration gate passed: **{c['calibration_pass']}**. Grid/window were not widened."]
 if v:
  lines+=['',f"Independent equal-sampler-time gate passed: **{v['equal_sampler_time_gate']}**. Ratio: {fmt(v['results']['sampler_ratio'])}.",'',f"Primary distinct-output-world C-minus-B contrast: **{fmt(v['primary'])}**.",
   'Interpret as equal-time efficiency evidence only if the independent timing gate passes; otherwise this is explicitly an unequal-time diagnostic. No score or win improvement was measured.','','| secondary validation C-B contrast | estimate [95% CI] |','|---|---|']
  for k,r in v['results']['C_minus_B'].items():
   if r is not None:lines.append(f'| {k} | {fmt(r)} |')
 else:lines+=['','Calibration failed: no validation draws occurred. No effect estimate is substituted for the unrun primary.']
 lines+=['','All per-decision raw proposal masks, logL/logq/logweights, normalized weights, offsets/indices, distinct indices/worlds, ESS/maxweight, phase timing and missingness are retained. Index diversity and world diversity are different. These finite SIR output worlds are not asserted to be iid exact posterior samples. All intervals are unadjusted; only the specified validation output-diversity contrast is primary. The target is a fixed likelihood model, not the exact true private-policy posterior.','',
'Separate verification rechecks raw hashes, capacity/void constraints, every corrected density with an independently written DP partition, likelihood weights, scalar ESS/resampling/diversity and all source-cluster means/CIs/gates. Frozen neural-factor and likelihood primitives are shared and timing values can only be audited, not exactly independently reproduced. External audit is still required. Seeds2410M/2420M, collision receipt and actual per-decision addresses are retained; only source games that ran count as consumed. No existing policy/source/model/core edits, no commit or push.']
 (T/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 print('N23 complete reporting, all gates/nulls retained',flush=True)
if __name__=='__main__':main()
