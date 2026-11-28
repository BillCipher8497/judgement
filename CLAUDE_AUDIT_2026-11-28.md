# Claude external audit — 2026-11-28

Two jobs this session: externally validate **N30** and **N31**, the two tasks the
27 November session left self-checked only, and close the one weakness the
27 November audit left open — that **no independent path had ever re-derived the
integer payoff tables from the game rules**.

| item | verdict |
|---|---|
| N30 — equal-CPU policy games | **PASS-with-changes** |
| N31 — matched learner controls | **PASS-with-changes** |
| Payoff tables (N22, N27, N12, N31 samples) | **CLOSED — re-derived independently, zero mismatches** |

Everything below was computed by readers I wrote from scratch for this audit.
They import no task code and rerun no task verifier. The auditor scripts are in
`engine/experiments/round13/AUDIT_2026-11-28/`.

Nothing here clears N4–N7 or N18; those holds stand.

---

## N30 — PASS-with-changes

### Firstness: the protocol really was fixed before the data

- `62a7d428f` (2026-11-27 12:13:42 ET) commits `PROTOCOL.md`, `lib30.py`,
  `run.py`, `preflight.py`, `self_check.py`, `results/sources.json` and
  `results/preflight.json`. `git diff 62a7d428f HEAD` on every one of those
  paths is **empty**: no source or protocol text changed after the freeze.
- **The pre-data amendment is genuinely pre-data.** The section "Pre-data
  amendment (2026-11-27, before any N30 draw): applying the N28 timing audit"
  — the 1/64 s tick finding, the decision to assert matching at game level
  only, the sensitivity list and the wall-sized resource gate — is present in
  `PROTOCOL.md` **at `62a7d428f` itself** and unchanged since. It is not a
  later edit to a frozen file.
- Timeline: collision check 17:11:49Z → protocol and sources committed
  17:13:42Z → first resource block outcome 17:14:21Z → first scientific game
  record 17:14:25Z. The science starts 43 seconds after the freeze commit, and
  no result file predates it.
- The collision check records 0 collisions against 498,870 recorded addresses
  and 2,993,325 recorded states, with no whole-integer base-token hits.

### Independent recomputation: 0 problems

My reader read every per-game record and **every one of the 13,690
per-decision records at full depth** (not a sample), for both stages:

| what I recomputed, from the raw arrays | result |
|---|---|
| importance weights = softmax(logweights), per arm's own rule (B: $\log L$; C: $\log L-\log q$; P: $0$) | all match |
| ESS $=(\sum w)^2/\sum w^2$ and max weight against the recorded values | all match |
| systematic resampling indices, re-derived from `weights` and `resampling_u` | all match |
| unique proposals and unique output worlds, recounted from the world arrays | all match |
| `effective_M` $=16\times$ pilot batches; pilot batches within $[1,2048]$; cap flag | all match |
| the pilot ran until process CPU $\ge0.100$ s | holds at every decision |
| per-decision CPU/wall sums equal the per-game totals | all match |
| the search conditions as predeclared: NT only, at most 3 cards in hand, seat $=g\bmod4$, at least 2 legal actions | hold at every decision |
| the chosen card is the argmax of the recorded scores with the lowest card breaking ties | holds at every decision |
| addresses `[base, 0x4E5E, g, 99, idx]` | all match |
| game totals equal the sum of round scores; 10+bid on a hit, 0 on a miss, for all 4 seats in all 25 rounds | all match |
| hero $=g\bmod4$; the three arms share one deal seed $=\text{base}+g$ | all match |
| every contrast, every ratio, both gate verdicts, the cap counts and the arm means | all match to $10^{-7}$ |

**Problems found: 0.**

### The primary rule, applied to my own numbers

C$-$B hero score, four-seat stratified Welch–Satterthwaite $t_{95}$, $n=300$
paired games per stage, recomputed from the raw totals:

| stage | C$-$B | 95% CI |
|---|---|---|
| screen | $-0.2966667$ | $[-0.8512573, +0.2579240]$ |
| confirmation | $-0.5600000$ | $[-1.1194044, -0.0005956]$ |

The rule as written in the frozen protocol claims "better" only if both stage
CIs lie above 0 and "worse" only if both lie below. The screen CI contains 0.
**"No replicated difference" is the correct reading**, and it is the reading the
protocol forces — the protocol text is byte-identical to the version committed
before any draw, so the rule was not reinterpreted after the confirmation
interval came back nearly excluding zero.

CPU matching, recomputed: per-game C/B sampler-CPU ratio $1.0210995$
$[1.0095757, 1.0326233]$ (screen) and $1.0204928$ $[1.0088977, 1.0321028]$
(confirmation), $n=300$ paired games, $t_{95}$. Both satisfy the predeclared
label (mean in $[0.90,1.10]$, whole CI in $[0.80,1.20]$), so
**"CPU-matched at game level"** is earned. **CPU was predeclared as governing**
in the protocol's own "Governing clock — decided up front" section, committed
before any draw; wall time is recorded and reported, and nothing was matched on
it. Wall ratios are 1.030 and 1.027 per game, outside any gate.

Proposal efficiency, recomputed: mean ESS 134.5 (C) against 545.5 (B) on the
screen, 143.7 against 518.1 on the confirmation — the ~140-vs-~530 figure holds.
**Zero pilot-cap hits**, confirmed by recounting every game.

### The secondary P$-$C result is reported correctly, and I am adding a caution

P$-$C score is above 0 in both stages ($+0.8033$ $[+0.2873, +1.3194]$;
$+0.5333$ $[+0.0002, +1.0665]$), so by the rule it does replicate. RESULTS.md
already labels it secondary, notes the marginal confirmation bound, notes that
three secondary contrasts were tested without correction, and does not promote
it. That is the right treatment and I did not find it overstated. P$-$B does not
replicate.

For symmetry I am requiring one addition: the **primary's** nominal
confirmation sign is decided by $6\times10^{-4}$ points, the same knife edge as
P$-$C's $+2\times10^{-4}$. Neither sign should be leaned on.

### Required changes

1. **The game count is wrong.** RESULTS.md and `REPORT_2026-11-27.md` both say
   "zero pilot-cap hits in all 5,400 games". Recounting the saved records gives
   **1,806 games in total** — 6 resource (timing only, outcomes excluded) and
   **1,800 scientific**: 300 blocks × 3 arms × 2 stages. 5,400 appears to triple
   -count the arms. The substance is unaffected: cap hits are 0 in all 1,806.
2. **Say that the primary's confirmation sign is decided at the boundary**
   (upper bound $-0.0006$), next to the existing P$-$C caution.
3. **Record what `sampler_cpu` measures.** It is the outer total from the start
   of setup to after weighting and systematic resampling, so it is not
   pilot + main: it exceeds that sum on 1.8% of decisions, by at most one
   $\tfrac{1}{64}$ s tick (mean surplus 0.00028 s over 13,690 decisions). This
   matters for reading the table, because the main-phase-only ratio (1.050,
   1.044) is larger than the matched total ratio (1.021) — the pilot, equal by
   construction, dilutes the difference. RESULTS.md already reports both
   ratios; it should say which quantity the gate was applied to.

Nothing in the scientific conclusion changes.

---

## N31 — PASS-with-changes

### Firstness, including the pre-fit correction

- `b3fa6acf1` (13:28:39 ET) commits `PROTOCOL.md`, `lib31.py`, `build.py`,
  `train.py`, `evaluate.py`, `preflight.py` before any data. The selection was
  frozen at 13:28:43 ET — **4 seconds later** — and `selection.json` still
  matches its recorded freeze hash.
- `b22000c33` (13:43:16 ET) is the pre-fit correction. Its diff touches only
  `train.py`'s `load_split` (keys have 6–9 unseen cards, so `U = own.shape[1]`
  rather than a hard-coded 9, with the padded rows zeroed) and the matching
  self-check assertion. It is a correctness fix for a shape assumption, not a
  change of objective, family, features, epochs or counts.
- **It precedes every fit.** The earliest model metadata is stamped 18:45:05Z
  and that fit took about 47 s, so it began around 18:44:18Z — after the
  18:43:16Z commit. All 15 fits are later still. My own count of the held-key
  splits confirms 526/333/111/54 keys with 6/7/8/9 unseen cards on the screen
  and 549/317/114/44 on the confirmation, so the corrected path is the one that
  was exercised.
- No N31 source changed after `b22000c33`.

### Exclusions and the known witnesses

I rebuilt the excluded-id set from the four source selections myself:
N11 256 + N6 64 + N22 32 + N27 128 = **447 distinct ids**, exactly the recorded
`n_excluded_ids`. **None of the 447 appears in any N31 split.** Naming the known
witnesses explicitly — N22's exact action witnesses 1477 and 1965 in the NT
condition, and N27's three certified ideal-inferior keys 233, 2296 and 2699 —
all five are absent from training, validation, screen and confirmation, and all
five are inside the exclusion union.

I also re-derived the split assignment: every key's own hand hashes into the
split it is filed under, no hand straddles two splits, no key id repeats across
splits, the caps hold, and the screen and confirmation keys are exactly the
lowest-priority keys of their split in priority order.

### Independent recomputation of the headline: 0 problems

This is the load-bearing part. I did not re-read the evaluation file and call
that validation. For all **2,048 held keys × 15 fits** I loaded the raw
`state_dict` tensors, ran **my own numpy forward pass** (two ReLU layers, the
per-card/holder potential head and the mixture head), built $q$ over each key's
structural world list with my own exact normalisation, decided with my own
tie rule, and computed the regret as an exact `Fraction` from the stored integer
payoff table and the posterior index set.

Every one of the 30,720 recomputed choices, exact regrets, joint KLs and maximum
marginal errors matches the recorded values; so do the relevance flags, the exact
true action values, the uniform control, all cluster-robust CIs, all
optimizer-seed intervals, the key and hand counts, and the primary verdict. The
weight files match their recorded hashes. **Problems found: 0.**

Primary C$-$A mean exact regret, own-hand cluster-robust $t_{95}$:

| stage | relevant keys (hands) | C$-$A | 95% CI |
|---|---|---|---|
| screen | 283 (17) | $-0.01633$ | $[-0.04243, +0.00977]$ |
| confirmation | 336 (26) | $-0.03251$ | $[-0.05885, -0.00618]$ |

The screen CI contains 0, so **"no replicated difference"** is the correct
reading under the predeclared rule. B$-$A and C$-$B likewise do not replicate.

### The scale claim — verified, and sharpened

The paper's most load-bearing new number is that learning error swamps the
boundary effect. Recomputed:

| | A (product, marginal CE) | B (product, joint NLL) | C (4-mixture, joint NLL) | ideal product $p^\star$ | uniform on $F$ |
|---|---|---|---|---|---|
| mean regret, screen | 0.1125 | 0.1056 | 0.0962 | 0.0111 $[-0.0018,0.0240]$ | 0.2715 $[0.0381,0.5049]$ |
| mean regret, confirmation | 0.1189 | 0.1024 | 0.0864 | 0.0179 $[-0.0123,0.0481]$ | 0.2560 $[0.0771,0.4350]$ |
| joint KL, screen | 1.1086 | 1.0712 | 0.9062 | — | — |
| joint KL, confirmation | 1.0184 | 0.9852 | 0.8528 | — | — |
| wrong choices | 12–13 / 283, 10–15 / 336 | | | 5 / 283, 3 / 336 | 23 / 283, 30 / 336 |

So "learner regret 0.09–0.12 against 0.01–0.02 for the ideal product belief on
the same keys" and "joint KL 0.85–1.1 nats" both hold exactly as stated, as does
the 5–10× ratio.

**The uniform control does give the measure power**: its regret interval
excludes 0 in both stages ($[0.038,0.505]$ and $[0.077,0.435]$) and it chooses
wrong 4–5 times as often as $p^\star$ does. The measurement is not vacuous.

**The "KL 0.03" comparison needs splitting in two.** I refitted per-key beliefs
myself — the product optimum by L-BFGS on the convex 27-parameter objective
(final gradient norms below $2.2\times10^{-7}$, and the minimum over keys is 0
to $10^{-14}$, so these are family optima), and a 4-mixture by an Adam loop
written here, 4,000 steps × 3 restarts:

| per-key fit | 64 train keys (the self-check's own set) | 64 held screen keys |
|---|---|---|
| product-family optimum, mean KL | **0.25503290** (recorded: 0.25503406) | **0.3784** |
| 4-mixture fit, mean KL | **0.01361** (recorded: 0.03037) | **0.01386** |

The recorded product number reproduces to $1.2\times10^{-6}$. My mixture number
is *lower* than the recorded 0.030 because I ran a longer optimisation; both are
upper bounds on the mixture-family optimum, so the recorded figure is
conservative and the claim stands.

But the sentence "a per-key mixture fit reaches KL 0.03, so the family is not the
limit" is only true of the **mixture** family. For the two product arms the
product family's own per-key optimum on held keys is **0.378**, so their
observed 1.02–1.11 is about 2.7× their family floor, not 30×. Amortisation, not
family capacity, is most of their gap. This is a strengthening of the paper's
point, not a weakening, but it has to be said precisely.

### Boundary-epoch selection is reported, not hidden

All 15 fits selected epoch 40, the top of the $\{10,20,40\}$ grid, and every
validation trace is strictly decreasing across 10 → 20 → 40. The selected epoch
is the argmin of each recorded trace, no trace contains an epoch outside the
grid, and the grid matches the frozen protocol — **no epochs were extended after
the fact**. RESULTS.md states this in bold in "Design as run", in the Reading
section and in the scope list, and the paper's Sect. 7 paragraph ends on it.
That is adequate reporting, and I am requiring one upgrade: it belongs in the
Limitations section of the paper as well, since it bounds the whole learner
comparison.

### The wrapper exit

The background wrapper exited 1 after both scripts finished. I checked
independently: `train_stderr.txt` and `eval_stderr.txt` are both 0 bytes;
`training_complete.json` and `build_complete.json` exist; all 15 model
`.pt`/`.json` pairs exist with matching hashes; `eval_screen.json` and
`eval_confirmation.json` each contain exactly 1,024 complete key records with
all 15 arm entries plus `pstar` and `uniform`; `summary.json` contains both
stages and the primary verdict. **Nothing is truncated or missing.** The exit
code is unexplained and should stay recorded as such.

### Required changes

1. **Split the capacity sentence.** State the per-key product optimum
   (0.255 train, 0.378 held) alongside the mixture 0.030, and say that for the
   product arms the family floor is ~0.38 on held keys, so amortisation
   accounts for most of their gap. Correct in RESULTS.md and in the paper's
   Sect. 7 paragraph.
2. **Say the recorded mixture 0.030 is an upper bound** from a 500-step fit; a
   longer independent fit reaches 0.0136.
3. **Note the held-key difficulty shift**: the per-key product optimum is 0.255
   on train keys but 0.378 on held keys, so held keys are harder for the family
   and the two numbers are not interchangeable.
4. **Carry boundary-epoch selection into the paper's Limitations**, not only
   Sect. 7.

Nothing in the scientific conclusion changes.

---

## Payoff tables — CLOSED

The 27 November audit recorded this as the one open weakness: every exact result
rests on the integer payoff tables $Q(w,a)$, and no independent path had ever
re-derived them — they had only been checked by structural invariants. A single
wrong table would move many results together, so this is the first thing a
hostile reviewer attacks.

**It is now closed.** `rederive_payoffs.py` is a fresh derivation that imports
**nothing** from the `judgement` package and nothing from any round12 or round13
task module. Written from the published specification, it implements for itself:

- the toy rules — deck layout, suit and rank, follow-suit legality, the
  trump-then-led-suit trick comparison, the dealer hook, and exact-hit scoring
  (10 + bid on a hit, 0 on a miss);
- the 20-byte private key decoder;
- the structural-world enumeration from the hero's own hand, the cards already
  played and the observed voids;
- the fixed target-aware continuation, including its trick-win probability over
  void-consistent hidden deals and its need/sure-winner/cheapest-card tie-breaks;
- the forward rollout that produces each $Q(w,a)$.

It then diffs its tables entry by entry against the stored arrays, and
separately checks my structural world list, owner matrix, unseen-card list and
legal-action list against the stored ones.

| stored tables | tables | integer entries re-derived | mismatches |
|---|---|---|---|
| N22 — the 64 multi-step contexts behind N22/N24/N25/N29 | 64 (all) | **113,060** | **0** |
| N27 — the broader selected population | 256 (all) | **463,102** | **0** |
| N12 — the one-step tables behind N17/N19/N20/N21 | 1,375 (all) | **49,126** | **0** |
| N31 — held learner-evaluation tables | 256 sampled of 2,048 | **153,356** | **0** |
| **total** | **1,951** | **778,644** | **0** |

Coverage is complete for N22, N27 and N12 — every stored `.npz` in those result
trees — and a 128-per-stage random sample for N31, which draws its tables from
the same corpus and code path as N27.

Alongside the entries, my own enumeration reproduced exactly: the stored
world-hand arrays where they exist (N22, N27, N12 — 1,680 × 4 × 3 per 12-card
context), every owner matrix, every unseen-card list and every legal-action
list. Four negative controls confirm the reader is not vacuous (`negative_controls.json`):
it reports a mismatch when a single payoff entry is bumped by 1, when the action
list is reversed, when one world hands two cards to the wrong opponents, and when
one world row is dropped. The unperturbed control passes with 0 problems.

The 778,644 entries carry **no sampling interval**: this is exhaustive integer
recomputation over fixed finite sets.

**Verdict: the payoff tables are independently confirmed. The limitation
"checked by invariants, not re-derived from the engine" is retired**, and the
paper's Limitations entry and the board's inherited-limitation note must be
updated to say the tables were re-derived by a separate path with zero
mismatches.

---

## Tests

`python -m pytest -q -p no:cacheprovider` in `engine/`, this session:
**283 passed, 1 skipped in 36.57s**. The baseline is 283 passed, 1 skipped, so
the suite is unchanged. NumPy stays at 2.5.4 and torch at 2.15.0+cpu; no package
was installed or upgraded for this audit.

A LaTeX toolchain *was* added, outside the repository and outside the Python
environment: Tectonic 0.15.0 and Springer's `llncs.cls`, both unpacked in the
session scratchpad only, used to compile the paper. Nothing in `engine/` or in
`pip` changed.

## What this audit does not cover

- N4, N5, N6, N7 and N18 remain pending external review. Nothing here touches
  them.
- N30 is one shared-load Windows host, one hero against 3×TA, NT-only search on
  at most three cards; CPU-matched, so no latency claim.
- N31 is one toy NT condition under a fixed private-TA continuation, with
  amortized learners over observable features, few held hands (17 and 26
  relevant clusters) and under-trained selected pipelines. Not prevalence, not
  52-card, not game score.
- The re-derivation confirms the payoff tables *as specified*: the toy rules and
  the fixed TA continuation. It does not argue that this continuation is a good
  opponent model, which the papers and protocols already state it is not.
