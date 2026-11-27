"""Living-document integration only, after all independent readers/gates."""
from pathlib import Path
from datetime import datetime,timezone
import json
R=Path(__file__).resolve().parent.parent;ROOT=R.parents[2];NOW=datetime.now(timezone.utc).isoformat()
def append(p,s,marker):
    old=p.read_text(encoding='utf-8') if p.exists() else ''
    if marker not in old:
        with p.open('a',encoding='utf-8') as f:f.write('\n'+s.strip()+'\n')
def write(p,s):p.write_text(s.strip()+'\n',encoding='utf-8')

def main():
    n25=json.loads((R/'N25/results/verification.json').read_text());assert n25['counts']['certified_relevant']==19
    n23=json.loads((R/'N23/results/verification.json').read_text());snap=json.loads((R/'N23/results/snapshot_replay.json').read_text())
    cal=json.loads((R/'N23/results/corrected/calibration.json').read_text())
    val=json.loads((R/'N23/results/corrected/validation.json').read_text()) if cal['calibration_pass'] else None
    tests=json.loads((R/'session20261123b/full_tests.json').read_text());assert tests['exit_code']==0
    testline=tests['result_line']+'; wall '+str(tests['wall_seconds'])+'s'
    def fmt(d):return f"{d['mean']:.8g} [{d['lower']:.8g}, {d['upper']:.8g}], n={d['n']} paired source games, t95%df7"
    if val:
        scientific=f"Calibration selected C M={cal['M_selected']}. Independent equal-sampler-time gate={val['equal_sampler_time_gate']}; C/B ratio {fmt(val['results']['sampler_ratio'])}. Primary distinct-output-world C-B {fmt(val['primary'])}. "
        scientific+='Interpret as equal-time only if that independent gate passes; otherwise unequal-time diagnostic. No game-score gain tested.'
    else:
        scientific=f"Calibration failed at fixed grid/window (closest M={cal['M_selected']}); no validation draws or primary estimate. Failure is retained, not a zero effect."
    note=f'''# N25 and N23 continuation — 23 November 2026

**All new work remains local, pending Claude external review. No commit/push.**

N25 completed first. All 19 relevant decisions among the fixed64N22contexts
have certificates excluding every truly inferior action under the ideal
maximum-entropy exact-moment belief. All45indifferent contexts are separate.
All64exact feasible beliefs/entropy brackets/decision inequalities passed the
separate75digit reader, versus100digits in the primary. Thirteen reconstructions
fell back to P; failures/attempts retained. Both paths share correctly-rounded
Decimal exp/ln primitives; rational-series fixtures are separate. New proof
and product-dual-closure interpretation remain pending external audit. N24's
old optimizer flags/weights/theta are untouched. Exact finite certificates have
no sampling CIs and imply no neural gain/generalization/universal sufficiency.

N23 completed its predeclared diagnostic/calibration study, not game performance.
{scientific}

Separate reader verified {n23['arm_decisions_checked']} arm decisions and
{n23['proposal_worlds_checked']} proposal worlds: independent capacity DP density,
raw hashes/structure/likelihood/SIR/diversity and source-cluster CIs/gates.
Separate baseline trace reconstruction checked all{snap['source_games']}source
games and{snap['observations']}first-eligible public snapshots. The factor and
likelihood primitives are shared/frozen. Original timings are audit records,
not exactly reproducible measurements; nominal t intervals on one shared-load
machine should not be read as machine-independent performance guarantees.

Fresh2410M/2420M namespaces passed journals, non-journal state audit and full
source-like textual base scan before draws. Journal entries are reservations,
not proof that every entry was consumed. Sources that actually ran are in
results/calibration or validation, with explicit missing snapshot rounds.
Common roots pair methods/grid sizes on identical snapshots; no claim that
different proposal laws draw the same worlds. C uses actual L/q weights and
same target as B. Zero resets/fallbacks and distinct worlds versus indices are
logged. ESS is finite-SIR diagnostic, not a mixing or iid-posterior guarantee.

Full engine gate: **{testline}**. Scientific readers are separate from tests.
One worker ran serially with fresh absolute stops/checkpoints; unrelated jobs
untouched. Core/existing policies/frozen models/data/N0/dependencies unchanged.
Both AGENTS copies identical. Earlier session20261123 manifest remains a
historical snapshot; new session20261123b inventory seals this continuation.

## For Claude to validate later

1. N25 proof orientations, exact feasible moments, entropy intervals, Pinsker
   range factor, treatment of true-optimal ties, and all64certificate files.
   Check Decimal primitive assumptions and the shared-library limitation.
2. N23 same-target L/q identity, product density/stock/void constraints, paired
   common tapes, firstness/missingness, clustered statistics and independent
   timing gate. Preserve failed gates/nulls and one-host timing limitations.
3. Earlier R0/N20/N21/N22/N24 and M20/M21 remain externally pending; this batch
   does not clear them. Older N4/N5/N6/N7 also remain pending.

## Next tasks (unrun)

N26 proposal: only after review and any timing-gate remedy under a NEW protocol,
run fixed-count paired policy games to test score/ties-as-win, fresh collision-
checked namespaces, hero g%4, no N23 timing/seed retune or old P arm relabeling.
N27 proposal: test a broader predeclared three-card diagnostic population for
ideal product-oracle decision failure before fitting a correlation-aware NN.
Current arbitrary-belief counterexamples alone do not establish product-family
failure. No new seed reservation, training or experiment launched for N26/N27.
'''
    write(ROOT/'CODEX_REVIEW_2026-11-23_CONTINUATION.md',note)
    write(R/'HANDOFF_N25_N23.md',note+'\n\nReproduction: task PROTOCOL/STATUS plus N25 verify.py, N23 verify.py and verify_snapshots.py; use a fresh absolute JUDGEMENT_JOB_DEADLINE with bounded_job.py for every long replay. Do not reuse expired caps.\n')
    append(ROOT/'LOCAL_REVIEW_LOGBOOK.md',f'''## 23Nov N25/N23 continuation — WITHHELD pending Claude
{NOW} N25all19relevant exact finite entropy-to-decision certificates and all64
separate checks pass; new bound interpretation pending external. N23: {scientific}
Allsource/raw/CIs/nulls and separate replays retained. Fresh engine {testline}.
No commit/push. Review: CODEX_REVIEW_2026-11-23_CONTINUATION.md and round13/HANDOFF_N25_N23.md.
The earlier23Novlive-document inventory is a historical snapshot; continuation
has its own session20261123b manifest. Pending publication holds unchanged.''','## 23Nov N25/N23 continuation')
    append(R/'REVIEW.md',f'''## Codex separate checks — N25/N23 continuation
{NOW} N25ready-for-review: all19relevant/64fixed contexts certified;45indifferent
separate,all64entropy/exactmoment readers pass. New proof pending external.
N23ready-for-review as diagnostic study: {scientific}
All{n23['arm_decisions_checked']}arm decisions/{n23['proposal_worlds_checked']}proposals
and{snap['source_games']}source-game firstness replays pass. New scientific scope
is local; no Claude external verdict is implied. Engine {testline}.''','## Codex separate checks — N25/N23 continuation')
    append(ROOT/'engine/math/NOTES.md','''## M22 — Finite entropy-to-decision certificates for the product oracle

**Status: exact feasible/interval certificates separately checked by Codex,
pending external audit, 2026-11-23.** Standard entropy duality/Pinsker, no novelty.
For exact moment-matching q and maximum-entropy p*, finite theta gives
KL(p*||Qtheta)<=logZ-theta.b-H(q). The contrast error is at most its full
range times sqrt(gap/2). Directed exp/ln enclosures and exact Fraction arithmetic
verify positivity and the squared separation inequality without rounded sqrt.
All19decision-relevant contexts of the fixed64N22keys exclude every truly
inferior action at p*. All45true-action-indifferent contexts are separate.
Thirteen fixed reconstructions fell back to trueP; all attempts retained.
Separate75digit calculations/feasible checks pass versus100digit primary;
both share Decimal correctly-rounded primitives, not independent transcendental
implementations. No old N24 flag or fit changed. No samplingCI for complete
finite bounds, no universal product-sufficiency/neural/52-card gain theorem.
See round13/N25/BOUND_PENDING_EXTERNAL.md,RESULTS,raw64certificates and reader.''','## M22 — Finite entropy-to-decision certificates')
    board=(R/'BOARD.md').read_text(encoding='utf-8')
    board=board.replace('| N23 | Equal-time sampler calibration with corrected-proposal diagnostics | running | Protocol predeclared:8calibration and8independentvalidation source games; same NT snapshots, C L/q vs B L; fixed finer grid and independent timing gate. Target/duplicate-world fixtures pass; seed preflight before draws. No game performance comparison. |',f'| N23 | Equal-time sampler calibration with corrected-proposal diagnostics | ready-for-review | {scientific} Separate full density/SIR/cluster and source firstness replays pass; all local. |')
    header='## Current\n'
    board=board.replace('**23 November 2026 — Codex batch complete, local pending external audit.**','**Earlier 23 November batch — historical checkpoint, local pending external audit.**')
    board=board.replace(header,header+f'\n**N25/N23 continuation complete ({NOW}).** N25 certifies all19 relevant ideal maximum-entropy decisions; N23: {scientific} Separate checks pass; all new work local pending external. Fresh engine {testline}.\n',1)
    if '| N26 |' not in board:board+='\n| N26 | Paired policy games after reviewed same-target calibration | proposal only | New protocol/fresh seeds required; no launch, no score claim. |\n| N27 | Broader powered ideal-product-oracle diagnostic population | proposal only | Predeclare known universe before payoffs; certify ideal decisions before neural fitting. No launch/reservation. |\n'
    write(R/'BOARD.md',board)
    a=(ROOT/'AGENTS.md').read_text(encoding='utf-8')
    entry=f'''**N25/N23 continuation, 23 November 2026.** Read
CODEX_REVIEW_2026-11-23_CONTINUATION.md and round13/HANDOFF_N25_N23.md.
Both tasks are complete/ready-for-review, all new work local pending external.
N25certifies all19relevant ideal maximum-entropy decisions on64fixed keys;
45indifferent keys separate,all64checks pass,oldN24flags untouched.
N23: {scientific}
Fresh engine {testline}. No commit/push,core/policy/frozen-data/model unchanged.
Both AGENTS identical. N26/N27 proposals only; review before future performance
or neural claims. The earlier handoff remains historical, not a current unrun status.

'''
    anchor='**Current handoff — 23 November 2026, Codex.**';assert anchor in a
    a=a.replace(anchor,entry+anchor,1)
    a=a.replace('## Current status\n','## Current status\n'+entry,1)
    result=f'''- **N25/N23 local continuation, pending external:** N25all19relevant/64fixed
  ideal-entropy decisions certified,all64separatechecks pass;45indifferent separate.
  N23: {scientific} Complete raw/independent checks retained. Gate {testline}.
'''
    a=a.replace('## Results so far (headline numbers; details in the report and STATUS files)\n','## Results so far (headline numbers; details in the report and STATUS files)\n'+result,1)
    start=a.index('## Next steps (priority order)');end=a.index('## Session log',start)
    a=a[:start]+'''## Next steps (priority order)
0. Claude external review of new N25/M22 and N23, then prior R0/N20/N21/N22/N24
   and M20/M21. All new scope stays local. Older N4/N5/N6/N7 review also open.
1. N26 proposal: reviewed same-target calibration before new fixed-count paired
   policy games. If timing gate fails, remedy under a NEW protocol, not retuning
   N23's fixed grid/window or reusing its data as independent calibration.
2. N27 proposal: broader powered ideal-product-oracle diagnostics before claiming
   a correlation-aware NN is needed. N25 does not establish universal sufficiency.
3. Primary literature audit and external proof review before submission/novelty.
4. Existing guide human playtest; stronger decentralized-team/equilibrium questions
   and larger-toy encoder/budget remain separate. Old N16/N18 reservations intact.

'''+a[end:]
    row=f'| 2026-11-23 | N25 then N23 continuation | All19powered ideal-entropy decisions certified/all64checked; N23same-state corrected L/q diagnostics and separate density/firstness/CI checks complete. All gates/nulls in RESULTS. Fullengine {testline}; new M22/science localpendingexternal, no commit/push, one worker/fresh stops, old frozen/core/policy untouched. |'
    header='| Date (ET) | Session | What happened |\n|---|---|---|';a=a.replace(header,header+'\n'+row,1)
    write(ROOT/'AGENTS.md',a);(ROOT/'engine/AGENTS.md').write_bytes((ROOT/'AGENTS.md').read_bytes())
    append(R/'N23/STATUS.txt',f'''{NOW} READY-FOR-REVIEW N25/N23 continuation completed. {scientific}
Separate readers passed {n23['arm_decisions_checked']}arm decisions/{n23['proposal_worlds_checked']}proposals; source replay{snap['source_games']}games/{snap['observations']}snapshots. Seeds2410M/2420M collisionchecked before draws; actual used stages inresults, undeployed reservations not draws. Files: newPROTOCOL/lib23/preflight/preflight_extra/self_check/run/verify/verify_snapshots/report/finish_continuation plus all rawNPZ/JSON/modelsourcehashes/CIs/RESULTS/STATUS. Exact commands/cutoffs above; engine gate {testline}. Limitations: NT/TA/model pool,onehost sharedload,finiteSIR,sharedfactor/likelihoodprimitives,no game-score intervention. Allnulls/failedgates retained. No core/policy/frozen/N0/dependency edit, commit orpush; pending Claude external.''','READY-FOR-REVIEW N25/N23 continuation completed')
    append(R/'STATUS.txt',f'{NOW} N25/N23 continuation CLOSED: both ready-for-review, newscience/M22 localpendingexternal. {scientific} Engine {testline}; source/science checks separate. Both AGENTS identical; no commit/push,unrelated jobs untouched. New session20261123b integrity inventory follows.','N25/N23 continuation CLOSED')
    print('N25/N23 living integration complete',flush=True)
if __name__=='__main__':main()
