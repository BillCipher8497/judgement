# N22 — correct holder marginals can fail with further private choices

**Separate Codex world/reach/payoff/dual checks passed; new finite witnesses pending external audit.**

Among 64 fixed three-card contexts, 19 have genuinely different true action values. Three admit an exact-marginal-consistent belief that UNIQUELY selects a truly inferior action. The other 45 contexts have equal true action values and provide no power to detect current regret. These are complete counts of a deliberately chosen known diagnostic subset, not prevalence estimates or sampling inference.

| condition | selected / exact reach | all true actions tied | decision-relevant | strict inferior winner possible | top tie possible | uncertified action cases |
|---|---:|---:|---:|---:|---:|---:|
| S3R4n3_t0 | 32 / 929 | 21 | 11 | 1 | 4 | 0 |
| S3R4n3_t-1 | 32 / 983 | 24 | 8 | 2 | 2 | 0 |

Top-tie and strict-winner context counts can overlap for different inferior actions. No sampling confidence interval applies to the enumerated values or exact LP bounds.

## What changed from N19

The hero retains all three cards at the current action, so future hero choices remain. After forcing the current card, EVERY player uses the same fixed private TA continuation, seeing only its own initial hand and public history. This is not an optimal belief-adaptive private best response, not PIMC/MaxN and not a strategy-fusion repair. These new payoff tables are separate from N11's PI/private-BR tables.

N19's two-card result remains correct on its fixed contexts. N22 establishes that first-order marginal identification does not extend universally to this private multi-step continuation. It does NOT establish that the conditional-product I-projection fails here, that the low-rank N16 network can represent these beliefs, or that a correlation-aware trained student improves play. Those require new controlled tasks. No isolated causal effect of card count is claimed from different context sets.

## All positive witnesses

| condition / key / chosen action | true action values | alternative-belief values | actual true regret | strict all-action winning margin |
|---|---|---|---|---|
| S3R4n3_t-1/1477, card 5 | ['10', '250/31', '10'] | ['100/31', '10', '100/31'] | 60/31 | 210/31 |
| S3R4n3_t-1/1965, card 2 | ['124/13', '10', '10'] | ['126/13', '94/13', '94/13'] | 6/13 | 32/13 |
| S3R4n3_t0/3825, card 2 | ['264/67', '605/67', '132/67'] | ['528/67', '517/67', '517/67'] | 341/67 | 11/67 |
| S3R4n3_t0/3825, card 10 | ['264/67', '605/67', '132/67'] | ['33/67', '385/67', '11'] | 473/67 | 352/67 |

Every witness saves ALL structural worlds, integer action scores, true posterior indices, exact alternative belief weights and matching marginals. No family restriction is imposed on the alternative belief; it can place mass on worlds excluded by the known private-profile posterior. This is the same misspecified-belief domain as N19, not a second correct Bayesian posterior for the declared profile.

## Verification and resource limits

The separate verifier re-enumerated all 64 reaching supports and manually replayed all 113060 structural-world/action integer values using separate legal/winner/score transitions. It checked all 25 inferior-action maximum-margin LPs with exact primal feasibility, all dual inequalities and zero gaps. Comparing against EVERY legal action prevents a candidate from merely beating one of several true-optimal ties. Shared fixed policy functions define the task; these are same-investigator checks, not external approval.

The full selector was frozen before values: eight evenly spaced contexts per original N11 actor/condition list. The eight-context timing pilot passed its predeclared resource forecast and was included in the fixed 64, not added as extra trials. Fresh scientific and verification deadlines/cadences are in append-only STATUS and launches. No random sampling, new seed namespace, fit, game, old source/data change, optimizer-count extension or threshold retuning occurred.

Code: study22.py, run.py, verify.py, self_check.py, report.py, check_witnesses.py. Data: every table and margin certificate under results/, all positive full-world exports under results/witnesses/. A third algebra-only reader checks those exports without importing game, optimizer or primary solver code. New witnesses remain local pending external audit; no novelty, general game or 52-card claim.
