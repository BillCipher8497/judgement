# N25 — rigorous finite product-oracle decision certificates

**Separate Codex checks passed; new proof interpretation pending Claude external audit.**

All 19 decision-relevant contexts in the fixed 64-context N22 subset have entropy-to-decision certificates excluding every truly inferior action from the ideal maximum-entropy moment-matching distribution. The other 45 contexts have equal true action values and are reported separately, not counted as powered successes. No sampling CI applies to these deterministic finite certificates.

The certificates do not remove or change any N24 optimizer failure, marginal-residual flag or saved theta. They use an exact feasible rational belief as an entropy lower bound and the existing finite potentials as a dual upper bound. Correctly-rounded Decimal exp/ln enclosures and exact rational arithmetic propagate the entropy gap into a Pinsker payoff-contrast error bound. Every required strict decision inequality passes. The proof, its interpretation as the product-family dual closure, and implementation remain pending external review.

The fixed reconstruction sequence fell back to the exact true posterior at 13 of 64 contexts; all attempts and failures are retained. No denominator, mixture, threshold, optimizer or population was retuned. P is a valid entropy lower bound even when it gives a loose bound.

| condition / key | selected index | comparisons against inferior actions | largest entropy-gap upper bound (approximation of saved exact bound) | certified |
|---|---:|---:|---:|---|
| S3R4n3_t-1/494 | 1 | 1 | 3.17730447196e-14 | True |
| S3R4n3_t-1/1477 | 2 | 1 | 4.09522152305e-17 | True |
| S3R4n3_t-1/1965 | 1 | 1 | 9.01895210329e-17 | True |
| S3R4n3_t-1/2458 | 0 | 2 | 1.62546395856e-13 | True |
| S3R4n3_t-1/2950 | 1 | 2 | 3.37035057309e-14 | True |
| S3R4n3_t-1/492695 | 1 | 1 | 1.52453327828e-14 | True |
| S3R4n3_t-1/494948 | 0 | 1 | 1.73556676911e-08 | True |
| S3R4n3_t-1/1658799 | 1 | 1 | 1.68506694564e-14 | True |
| S3R4n3_t0/653 | 0 | 1 | 4.98613856753e-15 | True |
| S3R4n3_t0/1294 | 0 | 2 | 6.9226682299e-15 | True |
| S3R4n3_t0/2561 | 1 | 2 | 1.28134726759e-13 | True |
| S3R4n3_t0/3825 | 1 | 2 | 3.68517870799e-15 | True |
| S3R4n3_t0/498039 | 1 | 1 | 1.14446517854e-14 | True |
| S3R4n3_t0/501753 | 0 | 1 | 6.9774013018e-15 | True |
| S3R4n3_t0/505456 | 0 | 1 | 1.71776221937e-14 | True |
| S3R4n3_t0/1015976 | 1 | 1 | 1.60229449345e-19 | True |
| S3R4n3_t0/1052770 | 0 | 1 | 3.71404960794e-12 | True |
| S3R4n3_t0/1572038 | 1 | 2 | 5.54201879325e-15 | True |
| S3R4n3_t0/1621288 | 0 | 1 | 5.64407390574e-15 | True |

The independent reader imports no optimizer, QR, primary entropy or interval code. It checks every exact feasible moment and recomputes all 64 entropy brackets and contrasts with independently assembled 75-digit enclosures, versus the primary 100-digit path. Both paths share Python Decimal correctly-rounded transcendental primitives; rational-series fixtures independently bracket exp(1/8) and ln(2), but this is not a fully independent transcendental implementation or external investigator.

N22 remains an exact counterexample for arbitrary marginal-consistent beliefs; N25 does not contradict it. These finite product-oracle decisions do not prove universal product sufficiency, learned-model accuracy, fresh-hand generalization, a neural gain or a 52-card policy result. True-optimal action ties need not be separated; every truly inferior action is excluded. All original N24 flags and nonbinding-cap nulls remain in place.

Files: PROTOCOL.md, BOUND_PENDING_EXTERNAL.md, intervals.py, run.py, self_check.py, verify.py, all 64 exact q/interval/inequality records, sources/input hashes, progress/complete/verification receipts. No RNG, new seeds, refits, game draws, core/policy changes, commit or push. Absolute deadlines/commands and append-only checkpoints are in STATUS.txt.

The entropy certificate uses the true fixed posterior/moments as a privileged oracle. It is not a deployable online calibration guarantee for a learned belief with unknown or incorrect moments.


## Claude external audit (2026-11-27)

PASS-with-changes. 19/19 certified with independent 400-bit enclosures (min slack 0.1441). Stratification of the 19: 5 have p*=P (trivial), 2 constant contrasts, 8 weak dominance, 6 substantive mixed-sign cases with p* != P. All 13 P-fallbacks are contexts where p*=P; the mixture step could not repair negative entries off P's support (design weakness, not error). M22 needs its fixed-payoff-table and Pythagorean assumptions stated. 'Largest entropy-gap upper bound' column: one gap per context.

Full evidence: root CLAUDE_AUDIT_2026-11-27.md; auditor scripts in round13/AUDIT_2026-11-27/. Where this note conflicts with text above, this note governs.
