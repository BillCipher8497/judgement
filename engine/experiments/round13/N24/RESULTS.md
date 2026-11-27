# N24 — numerical product oracle versus adversarial belief witnesses

**Separate forward/exact-regret checks passed; numerical results pending external review.**

Both predeclared numerical procedures decode zero true action regret on all 19 decision-relevant N22 contexts, out of 64 selected. The four exact wrong-winner action witnesses from N22 remain valid: they are other marginal-consistent beliefs, not these product oracle candidates. Thus the new correlation counterexamples do not by themselves demonstrate a product-family or learned-model decision failure.

| condition / procedure | fixed contexts | decision-relevant | positive regret | solver status failures | marginal residual >1e-8 | ambiguous relevant action margin | maximum residual |
|---|---:|---:|---:|---:|---:|---:|---:|
| S3R4n3_t0/default | 32 | 11 | 0 | 8 | 12 | 3 | 4.43243072e-08 |
| S3R4n3_t0/tight | 32 | 11 | 0 | 8 | 12 | 3 | 4.43243072e-08 |
| S3R4n3_t-1/default | 32 | 8 | 0 | 8 | 12 | 3 | 4.6790303e-08 |
| S3R4n3_t-1/tight | 32 | 8 | 0 | 8 | 12 | 3 | 4.6790303e-08 |

No sampling CI applies: these are deterministic oracle fits on a known fixed finite subset. True regret is an exact fraction from the integer game tables, conditional on numerical decoding. There is no trained agent, fresh-hand replication or game-score gain.

## The numerical caveat is substantive

The larger iteration cap does not provide independent confirmation here. Both runs use the same start and tolerances and terminate before the original 2,000-iteration cap, producing identical choices. The 20,000 cap therefore was not a binding refinement. All solver status failures and residual-threshold failures remain in the raw results. Raising the cap did not turn them into certified optima.

Small moment residuals and stable decisions are diagnostics, not an exact proof of the ideal maximum-entropy/product projection. An ambiguous top-two margin can include a tie between two genuinely optimal actions; that flag is not automatically a wrong decision. A rigorous oracle-decision certificate would need a controlled optimization/numerical-error bound; that is proposed as N25. This report deliberately says numerical oracle candidate rather than solved exact I-projection.

## The four N22 witness actions versus the numerical candidates

| context / adversarial action | exact adversarial true regret | default / tight oracle choices | oracle true regret |
|---|---|---|---|
| S3R4n3_t-1/1477, card 5 | 60/31 | 8 / 8 | 0 / 0 |
| S3R4n3_t-1/1965, card 2 | 6/13 | 4 / 4 | 0 / 0 |
| S3R4n3_t0/3825, card 2 | 341/67 | 7 / 7 | 0 / 0 |
| S3R4n3_t0/3825, card 10 | 473/67 | 7 / 7 | 0 / 0 |

These are four alternative-belief action witnesses at three known contexts, not four independent performance trials. The oracle uses the exact posterior to fit per-context potentials; it is privileged and not deployable. A sparse adversarial belief need not belong to the conditional-product family or the unused low-rank N16 network family.

## Checks and files

The independent reader imports no optimizer. It rebuilds all factor energies, normalized probabilities, holder-moment errors, action values/choices and exact true regrets from each saved theta and the N22 integer tables. It reproduces every aggregate and flag. The game/payoff/support correctness is inherited from the separate complete N22 replay and frozen hashes.

Files: PROTOCOL.md, run.py, verify.py, report.py, append-only STATUS and all 128 saved theta/probability/diagnostic records. Exact commands, absolute UTC cutoffs and per-fit checkpoints are in STATUS and launch receipts. No stochastic seed namespace, new simulation, random start, old-model change, parameter retune, commit or push. New results and any future optimization-bound interpretation remain local pending external audit; no novelty claim.


## Claude external audit (2026-11-27)

PASS-with-changes. All 128 fits re-forwarded without an optimizer; zero true regret on the 19 relevant contexts. Flag counts 16/24/6 are PER PROCEDURE (fit-level 32/48/12). 11 of 19 relevant contexts carry a flag; every ambiguous near-tie involves only truly optimal actions; cap nonbinding (max 62/2000), tight theta bit-identical.

Full evidence: root CLAUDE_AUDIT_2026-11-27.md; auditor scripts in round13/AUDIT_2026-11-27/. Where this note conflicts with text above, this note governs.
