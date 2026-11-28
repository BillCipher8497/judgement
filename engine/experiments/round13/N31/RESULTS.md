# N31 — Matched learner objective/family controls: results

Claude, 2026-11-27. **Self-checked; pending external review.**
- **Provenance:** the predeclared protocol is PROTOCOL.md. Sources were committed in `b3fa6acf1` before any data. A pre-fit code correction (keys have 6–9 unseen cards, not always 9) was committed in `b22000c33` before any fit, and recorded in STATUS.
- **Seeds:** the collision check passed for split base 2580000000 and optimizer base 2590000000.
- **Software:** CPU torch 2.15.0, float64, 1 thread. NumPy 2.5.4. The suite after the install was 283 passed, 1 skipped.

## Design as run
- **Corpus:** S3R4n3_t-1 (NT), at the hero's first-trick decision (N27 eligibility). 62,034 eligible keys. All 447 key IDs used by N6, N11, N22, N24, N25, N27 and N29 were excluded.
- **Split:** by own-hand hash, keeping every key of a hand in one split.

  | split | keys | hands |
  |---|---|---|
  | train | 8,000 | 149 |
  | validation | 1,000 | 18 |
  | screen | 1,024 | 19 |
  | confirmation | 1,024 | 28 |

  Within the toy's 220 possible own hands, the held hand counts are small, so the hand-cluster intervals have df 16 and 25.
- **Arms:** A (product, marginal CE), B (product, joint NLL), C (4-component mixture of products, joint NLL). All three share the same encoder, optimizer and data. 5 seeds each, 40 epochs.
- **Selection: every one of the 15 fits chose epoch 40, the top of the {10, 20, 40} grid**, with validation loss still falling. The learners are under-trained relative to the grid, so no convergence or capacity conclusion follows. Per the protocol, epochs were not extended after seeing this.
- **Self-check, before any fit, on training keys only:**
  - batched exact normalization over F_k matches brute force to 1.8e-15 for K=1 and K=4;
  - marginal targets are valid;
  - **capacity, fitted per key:** the best single product reaches a mean KL of 0.255 nats to P, and the best 4-mixture reaches 0.030.

## Primary: mean exact decision regret, C − A
Per decision-relevant held key: regret of the chosen action, averaged over the 5 seeds. Own-hand cluster-robust t95.

| stage | relevant keys (hands) | C − A | 95% CI |
|---|---|---|---|
| screen | 283 (17) | −0.0163 | [−0.0424, +0.0098] |
| confirmation | 336 (26) | −0.0325 | [−0.0589, −0.0062] |

**Predeclared rule → no replicated difference.** The screen CI includes 0. The mixture trends lower in both stages, and the confirmation CI excludes 0 on its own.

## Secondary

| contrast | screen | confirmation | rule |
|---|---|---|---|
| B − A (objective, same family) | −0.0069 [−0.0317, +0.0179] | −0.0165 [−0.0321, −0.0008] | not replicated |
| C − B (family, same objective) | −0.0094 [−0.0303, +0.0115] | −0.0160 [−0.0348, +0.0027] | not replicated |

Per arm, with hand-cluster t95 except the last column:

| | A | B | C | ideal product p* | uniform on F |
|---|---|---|---|---|---|
| mean regret, screen | 0.1125 | 0.1056 | 0.0962 | 0.0111 [−0.0018, 0.0240] | 0.2715 [0.0381, 0.5049] |
| mean regret, confirmation | 0.1189 | 0.1024 | 0.0864 | 0.0179 [−0.0123, 0.0481] | 0.2560 [0.0771, 0.4350] |
| wrong-choice rate, screen | 0.043 [0.015, 0.071] | 0.046 [0.017, 0.075] | 0.040 [0.015, 0.065] | 5 / 283 keys | 23 / 283 |
| wrong-choice rate, confirmation | 0.044 [0.016, 0.073] | 0.037 [0.012, 0.062] | 0.031 [0.011, 0.051] | 3 / 336 | 30 / 336 |
| joint KL(P‖q), screen (all keys) | 1.109 [1.011, 1.206] | 1.071 [0.979, 1.164] | 0.906 [0.846, 0.967] | — | — |
| joint KL(P‖q), confirmation | 1.018 [0.943, 1.094] | 0.985 [0.910, 1.061] | 0.853 [0.790, 0.916] | — | — |
| max marginal error (mean) | about 0.34 | about 0.33 | about 0.31 | — | — |
| optimizer-seed t95 on mean regret (n=5) | ±0.022 / ±0.017 | ±0.013 / ±0.010 | ±0.024 / ±0.033 | — | — |

- **p* solver flags:** p* is the numerical posterior-KL product fit, as in N27. Its solver reported non-success on 46 / 49 keys, the same kind of flags as N24/N27. They are retained, and p* regret here is numerical, not certified.
- **Seed intervals** are optimization-only and labelled as such.

## Reading
1. **Learning error dominates the boundary effect.**
   - The ideal product belief's multi-step failures (N27: 3/103 certified) show up here as p* wrong choices: 5/283 and 3/336, with mean regret about 0.01–0.02.
   - All three learned beliefs are an order of magnitude worse: regret about 0.09–0.12, wrong choices about 3–5%, joint KL about 0.85–1.1 nats, marginal errors about 0.3.
   - The exact posterior is still far away. The capacity check shows the family is not the limit: a per-key mixture reaches KL 0.03.
2. **Objective and family both trend in the expected direction** (joint NLL ≤ marginal CE; mixture ≤ product), in every regret, KL and marginal-error column, in both stages. But no regret contrast replicates under the predeclared rule.
3. **The measure has power.** The uniform belief's regret is clearly positive in both stages.
4. **Scope:**
   - one toy NT condition, a fixed private-TA continuation, observable-feature amortized learners and under-trained selected pipelines (boundary epoch);
   - held hands are few (17/26 relevant clusters);
   - not prevalence, not 52-card, not game score;
   - the known witnesses were never used.

## Run note
The background wrapper reported exit code 1 after both `train.py` and `evaluate.py` had finished. Neither stderr file contains a traceback, and `summary.json`, `eval_screen.json` and `eval_confirmation.json` were all fully written. Treat this as an unexplained wrapper exit, recorded rather than hidden.

## Storage
- **Committed:** selection, freezes, preflight, resource gate, models (4.3 MB), evaluations and summary.
- **Kept local, regenerable:** the per-key data cache `results/data/` (46 MB). It is a deterministic function of the frozen corpus and the committed selection.


---

## Claude external audit (2026-11-28) — PASS-with-changes

Verdict and full evidence: `CLAUDE_AUDIT_2026-11-28.md` at the repo root;
auditor scripts in `round13/AUDIT_2026-11-28/`. The auditor did not re-read
`eval_*.json` and call that validation.

**The headline was recomputed from the weights.** For all **2,048 held keys x 15
fits** the auditor loaded the raw `state_dict` tensors, ran its own numpy forward
pass, built q over each key's structural world list with its own normalisation,
decided with its own tie rule, and computed regret as an exact `Fraction` from
the stored integer payoff table and the posterior index set. All 30,720
recomputed choices, exact regrets, joint KLs and maximum marginal errors match
the recorded values, as do the relevance flags, the exact true action values,
the uniform control, every cluster-robust CI, every optimizer-seed interval, the
key and hand counts, and the primary verdict. Weight files match their recorded
hashes. **0 problems.**

**Firstness confirmed.** Sources committed `b3fa6acf1` 13:28:39 ET, selection
frozen 13:28:43 ET (4 s later) and still matching its freeze hash. The pre-fit
correction `b22000c33` 13:43:16 ET touches only `load_split`'s handling of
U = 6..9 unseen cards and the matching self-check assertion; the earliest fit
began about 18:44:18Z, after the 18:43:16Z commit, and no source changed
afterwards. The held splits do exercise the corrected path: 526/333/111/54 keys
with 6/7/8/9 unseen cards on the screen, 549/317/114/44 on the confirmation.

**Exclusions confirmed.** The auditor rebuilt the excluded set independently —
N11 256 + N6 64 + N22 32 + N27 128 = **447 distinct ids**, exactly the recorded
count — and none appears in any N31 split. Naming the known witnesses
explicitly, N22's NT action witnesses 1477 and 1965 and N27's three certified
ideal-inferior keys 233, 2296 and 2699 are all absent from training, validation,
screen and confirmation, and all five lie inside the exclusion union. Every key's
hand hashes into the split it is filed under, no hand straddles splits, no key id
repeats, the caps hold, and the held keys are exactly the lowest-priority keys of
their split in priority order.

**Boundary-epoch selection confirmed as reported.** All 15 fits chose epoch 40;
every validation trace is strictly decreasing over 10 -> 20 -> 40; the selected
epoch is the argmin of each recorded trace; no trace contains an epoch outside
the frozen {10, 20, 40} grid. No epochs were extended after the fact.

**The uniform control does give the measure power:** its regret interval excludes
0 in both stages, 0.2715 [0.0381, 0.5049] and 0.2560 [0.0771, 0.4350], and it
chooses wrong 4-5x as often as p*.

**The wrapper exit was checked independently.** Both stderr files are 0 bytes;
`training_complete.json` and `build_complete.json` exist; all 15 .pt/.json pairs
exist with matching hashes; `eval_screen.json` and `eval_confirmation.json` each
hold exactly 1,024 complete key records with all 15 arm entries plus `pstar` and
`uniform`; `summary.json` holds both stages and the primary verdict. Nothing is
truncated or missing. The exit code stays unexplained and recorded.

### Required changes, applied here

1. **The capacity claim splits in two.** The auditor refitted per-key beliefs
   itself: the product optimum by L-BFGS on the convex 27-parameter objective
   (final gradient norms below 2.2e-7, minimum over keys 0 to 1e-14, so these
   are family optima) and a 4-mixture by its own Adam loop, 4,000 steps x 3
   restarts.

   | per-key fit | 64 train keys (this file's self-check set) | 64 held screen keys |
   |---|---|---|
   | product-family optimum, mean KL | 0.25503290 (recorded 0.25503406) | **0.3784** |
   | 4-mixture fit, mean KL | **0.01361** (recorded 0.03037) | **0.01386** |

   So "a per-key mixture reaches KL 0.03, so the family is not the limit" is true
   of the **mixture** family only. For arms A and B the **product** family's own
   per-key optimum on held keys is **0.378**, so their observed 1.02-1.11 is
   about 2.7x their family floor, not 30x: amortisation, not family capacity,
   accounts for most of their gap. This strengthens the reading but has to be
   stated precisely.
2. **The recorded mixture 0.030 is an upper bound** from a 500-step single-start
   fit. A longer independent fit reaches 0.0136, so the recorded figure is
   conservative and the claim stands.
3. **Held keys are harder for the family than train keys** (per-key product
   optimum 0.378 vs 0.255), so the two numbers are not interchangeable and the
   held figure is the one to compare against held-key learner KL.
4. **Boundary-epoch selection belongs in the paper's Limitations**, not only in
   Sect. 7, since it bounds the whole learner comparison. (Applied in
   `engine/paper/acg2027/`.)

No scientific conclusion changes: "no replicated difference" on the primary is
correct under the frozen rule, and the scale finding — learner regret 0.086-0.119
against 0.011 and 0.018 for the ideal product belief on the same keys, joint KL
0.85-1.11 nats — is reproduced exactly.
