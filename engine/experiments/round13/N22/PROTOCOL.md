# N22 — correlation relevance with multiple private continuation decisions

Predeclared 23 November 2026, before new continuation values. This is the
reframed N16 direction: the frozen one-step training draft is not run.
No random sampling, seed reservation, fitting or games. All new artifacts
local pending external review; no existing policy or old dataset changed.

## Fixed known contexts, not a fresh replication

Take the two large N11 conditions (three suits/four ranks/three cards),
using its already fixed 64-per-actor selected lists. Within EACH actor list
take eight evenly spaced integer positions including endpoints, or all if
fewer. This gives at most 32 contexts/condition, 64 total. Original criteria
are all three own cards remaining, at least two legal actions and posterior
support>=2. Freeze IDs and all support/input hashes BEFORE new values.
These are outcome-inspired known toy contexts, not new chance or hands.

For every selected context enumerate ALL structural worlds F, not only the
reaching posterior R. Force each legal hero action; EVERY future player,
including the hero, then follows the fixed private TA definition. No player
receives other hands or a world index. Hero has further free choices, unlike
N19, but their policy is held FIXED. This is a multi-step private-continuation
payoff table, NOT a belief-adaptive optimal private best response, team optimum
or a strategy-fusion comparison. Do not reuse N11's PI/private-BR values as
these new values. Save full initial hands, owners, posterior indices, actions
and integer terminal scores per world/action.

## Primary exact question

Let V_P(a) be the true uniform-reaching mean of each new action payoff.
For EVERY truly inferior current action i, solve

    maximize t
    q>=0, sum q=1, M.q=M.P,
    E_q[Q_i-Q_j]>=t for EVERY other legal action j.

All-action comparisons matter when two true-optimal actions tie. A positive
optimum supplies a marginal-consistent belief that UNIQUELY selects a truly
inferior action. A zero optimum permits a top tie only. A negative optimum
means this inferior action cannot even tie for the top under exact marginals.
Report all three cases and contexts whose true action values are all equal;
the last have NO power to detect current regret, not evidence of irrelevance.

PRIMARY: number of contexts admitting at least one certified positive-margin
inferior winner, per condition and overall, out of all selected/decision-
relevant counts. Exact finite diagnostic, no sampling CI/prevalence claim.
All per-action values, zero/negative margins and uncertified cases retained.
No outcome-based selection/count expansion if null or uninformative.

Use z=t+H>=0 with H=public exact-hit score10+hero bid, then minimize -z;
for every other action j use -(Q_i-Q_j).q+z+slack_j=H. Exact normalization
and card-holder moment equalities remain. N20's fixed reconstruction proposes
and checks full rational primal/dual feasibility and zero gap. All terminal
scores must be0orH, so feasible margin lies in[-H,H]. No floating optimum or
status alone is accepted. Save complete q and dual witnesses.

## Resource guard and independent checks

Freeze the full selector first. Timing pilot: the first selected context in
each actor/condition (up to8). Save complete tables, use ONLY elapsed time
and numbers of world-actions to forecast remaining tables. Conservative
2x maximum pilot seconds/world-action times all target world-actions +900s
LP/audit reserve must fit3600s. If not, stop as resource scope failure with
the pilot and no changed counts/algorithm; do not call it a scientific null.
If it passes, pilot contexts remain part of the fixed64, never extra trials.
Fresh absolute one-hour scientific stop, per-context tables/each LP checkpoint;
a cutoff leaves an explicitly incomplete result, not zero effects.

Separate fresh read-only stop: independently re-enumerate ALL tested private-
profile supports, manually replay every world/action using separate legal,
winner and score transitions, reconstruct the all-actions LP, and verify all
dual inequalities, exact gaps and classifications. Shared policy functions
are the definition, not independent investigators. Positive witnesses are
finite existence examples, not learned-model gains, general multi-step
theorems, game-strength results or novelty claims. New interpretations/proofs
remain pending Claude external. Preserve every failure and timing pilot.
