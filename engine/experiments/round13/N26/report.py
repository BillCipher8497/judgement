from pathlib import Path
import json
T=Path(__file__).resolve().parent
def fmt(x):return f"{x['mean']:.8g} [{x['lower']:.8g}, {x['upper']:.8g}], n={x['n']}, paired source-game t95%"
def main():
    v=json.loads((T/'results/timing_verification.json').read_text());assert v['separate_checks_pass']
    lines=['# N26 — independent-pilot controller: timing failure retained','','**Ready for external review; all new work local. No policy-score experiment ran.**','',
'The per-decision independent-pilot controller was frozen before new data. Both the eight-game calibration and sixteen-game independent validation gates were required. Calibration failed, even though independent validation passed. The calibration gate was not dropped retrospectively. Resource/screen/confirmation bases remain reserved and undrawn; zero policy/resource games are not a measured zero score effect.','',
'| stage | C/B total sampler-cost ratio [95% CI] | gate passed | C-B distinct output worlds [95% CI] |','|---|---|---|---|']
    for stage in ('calibration','validation'):
        d=json.loads((T/'results'/f'{stage}_gate.json').read_text());lines.append(f"| {stage} | {fmt(d['sampler_ratio'])} | {d['timing_gate_pass']} | {fmt(d['C_minus_B_output_diversity'])} |")
    lines+=['',f"Separate checks passed all {v['n_arm_decisions']} sampler decisions, {v['n_pilot_and_main_worlds']} pilot/main proposal worlds, {v['n_source_games']} source-game traces and {v['n_snapshots']} first-eligible observations.",'',
'The discarded pilot is real compute included in cost. It selects main N on a separate tape; fresh main draws use fixed archived N, so its stopping rule does not inspect main worlds. Existing frozen proposal/likelihood/engine primitives are shared; density DP, scalar weights/resampling, firstness and cluster/gate paths are separate. Replaying seeds alone cannot reproduce wallclock-selected N: archive and replay the saved N and independent main tapes, as the check did. This is a costly feasibility controller, not an optimal compute allocation.','',
'These are nominal clustered timing intervals on a single shared-load host, not machine-independent guarantees. Validation output diversity is lower for C, but that is not posterior accuracy, unseen-mode coverage or policy-score loss. Sampler-time matching says nothing automatic about whole-game time/search/active counts. The primary game-score contrast is unrun, not null/equivalent. No claim of network, nonlinear, human or52-card optimality benefit is made.','',
'Every missing snapshot, pilot cap/fallback/reset flag, raw pilot/main proposal/log-density/weight array, offset/index, timing phase, snapshot and source hash remains available. Fresh bases2430M/2440M were consumed for snapshots;2490M/2450M/2460M are undrawn reservations. N27 selector2470M/2480M are reserved for the next task. No grid/window/count/budget was widened. Full exact commands and absolute cuts are append-only in STATUS. No old source/core/policy/N0/model edit, commit or push.']
    (T/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print('N26 scope-failure/diagnostic report written',flush=True)
if __name__=='__main__':main()
