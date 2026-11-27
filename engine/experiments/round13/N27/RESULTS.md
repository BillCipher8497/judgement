# N27 — fresh-key two-stage product-oracle diagnostics

**Separate Codex checks passed; all new certificates and interpretations pending Claude external audit.**

All 256 fresh selected keys completed: 103 decision-relevant, 153 indifferent, 100 certified safe, 3 certified ideal-inferior preferences and 0 uncertified. Numerical wrong choices: 3.

These are exact finite payoff/certificate diagnostics on the complete selected key sets, not population error-rate estimates. No sampling CIs apply to the integer values/rational bounds. Selector seeds create new disjoint keys in the same old toy corpus, not new chance deals, independent hands or52-card replication. All old N11/N6 payoff-evaluated keys were excluded before selection; both stages were frozen before new values.

| stage / condition | keys | relevant | indifferent | certified safe | certified ideal bad | uncertified | numerical wrong | solver failures | moment flags | ambiguous relevant |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| screen/S3R4n3_t0 | 64 | 24 | 40 | 24 | 0 | 0 | 0 | 11 | 31 | 8 |
| screen/S3R4n3_t-1 | 64 | 23 | 41 | 21 | 2 | 0 | 2 | 9 | 28 | 7 |
| confirmation/S3R4n3_t0 | 64 | 28 | 36 | 28 | 0 | 0 | 0 | 11 | 31 | 10 |
| confirmation/S3R4n3_t-1 | 64 | 28 | 36 | 27 | 1 | 0 | 1 | 9 | 27 | 19 |

A certified bad case means some inferior action beats EVERY true optimum at the ideal maximum-entropy belief. It does not identify the unique ideal action or equate the numerical selected-action regret with exact ideal regret. A saved positive lower bound is the smallest true regret among all inferior actions. Uncertified or numerically wrong cases are not promoted to ideal failures. True-optimal ties need not separate. All solver/gradient/ambiguity flags are retained; no fitting or reconstruction parameter was retuned.

| condition | screen ideal-bad count | confirmation ideal-bad count | same-condition existence replicated |
|---|---:|---:|---|
| S3R4n3_t0 | 0 | 0 | False |
| S3R4n3_t-1 | 2 | 1 | True |

## All positive certificates

Every positive is retained, including failed stage replication. Exact full support/payoffs/q/theta/entropy brackets remain beside the certificate. New finite existence interpretations remain pending external audit.

| stage / condition / key | true values | numerical chosen action index | certified ideal regret lower bound |
|---|---|---:|---|
| screen/S3R4n3_t-1/0002296_certificate | ['630/67', '630/67', '560/67'] | 2 | 70/67 |
| screen/S3R4n3_t-1/0002699_certificate | ['10', '10', '280/29'] | 2 | 10/29 |
| confirmation/S3R4n3_t-1/0000233_certificate | ['530/59', '550/59', '510/59'] | 0 | 20/59 |

Separate checks: 256 supports/contexts, 463102 integer world/action values, 256 numerical forwards/certificate classifications. Selection eligibility and both RNG reconstructions pass. All private supports were re-enumerated and all payoff entries manually replayed. Legal-action completeness and one-to-one world/owner rows were checked, then exact feasible moments and independent75digit entropy/value enclosures versus100digit primary. Shared private TA and Decimal exp/ln primitives are explicit; this is not an external investigator.

The oracle fits exact known posterior moments per context and is privileged, not a deployable neural model. Future hero actions use fixed private TA, not optimal private BR or PIMC. A finite null cannot prove universal product sufficiency, and a finite failure cannot establish a trained correlation-model or game-score gain. No novelty claim. All raw results, failure flags, source/input/selector hashes, absolute stops and append-only checkpoints remain local.

## Interpretation and limits for ML

The ideal oracle here is the maximum-entropy distribution with exactly true
holder marginals (the usual posterior-KL product-family dual closure, with that
interpretation still pending external proof audit). A certified inferior ideal
preference is NOT a theorem that every product belief must act incorrectly.
A product belief trained for decisions could deliberately distort marginals;
a richer correlated belief could instead aim to fit the true posterior. Those
are different future interventions requiring matched controls. No neural agent
or game-score improvement was tested by N27.

Unequal true action values alone do not guarantee that a belief family can
reverse their order; pointwise dominance can make a context uninformative
about correlation misspecification. Positive legal-game certificates, if any,
show the failure is possible; selected-key counts are not prevalence estimates
or held-out-hand generalization. Zero findings in a condition do not establish
universal sufficiency. No uniform-belief or alternative-family power control
was added post hoc to the frozen N27 protocol.

Future hero actions use fixed private TA. This is not an optimized private
best response, strategy-fusion repair or full dynamic belief-learning result.
Both stages sample disjoint keys of the same existing toy corpus, not new
chance deals; own hands can overlap. The numerical fit's chosen-action regret
is separate from the certified lower bound on regret of any ideal maximizer.
Every positive has a full self-contained world/payoff/entropy packet under
N27/results/witnesses; all null/uncertified cases remain in the full corpus.
All new proof interpretations remain pending external audit and novelty review.


## Claude external audit (2026-11-27)

PASS-with-changes. 103/153 and 100 safe / 3 inferior / 0 uncertified reproduced with independent readers. Corrections: the three ideal regrets are EXACT (2296 70/67, 2699 10/29, confirmation 233 20/59) because the ideal decision is fully determined; in 2296 and 2699 actions 0 and 1 have identical payoff columns; 'all 3 cards' means the hero's first-trick turn; payoffs come from the shared private-TA replay.

Full evidence: root CLAUDE_AUDIT_2026-11-27.md; auditor scripts in round13/AUDIT_2026-11-27/. Where this note conflicts with text above, this note governs.
