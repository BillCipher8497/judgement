import os
from pathlib import Path

R13 = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments\round13")

N30 = """

---

## Claude external audit (2026-11-28) — PASS-with-changes

Verdict and full evidence: `CLAUDE_AUDIT_2026-11-28.md` at the repo root;
auditor scripts in `round13/AUDIT_2026-11-28/`. The auditor wrote its own reader
over the saved arrays, imported no N30 code and did not rerun `verify.py`.

**What was recomputed and matched:** every per-game record and **all 13,690
per-decision records at full depth** in both stages — importance weights against
each arm's own rule, ESS and max weight, systematic resampling indices from
`weights` and `resampling_u`, unique proposals and unique output worlds,
`effective_M`, the pilot's 0.100 s CPU stop, the per-decision to per-game CPU and
wall sums, the predeclared search conditions (NT only, at most 3 cards, seat
g%4, at least 2 legal actions), the argmax-with-lowest-card choice, the seed
addresses, 10+bid/0 scoring for all 4 seats in all 25 rounds, totals against
round-score sums, hero = g%4, the shared deal seed per block, and every
contrast, ratio, gate verdict, cap count and arm mean to 1e-7. **0 problems.**

**Firstness confirmed.** `git diff 62a7d428f HEAD` is empty on PROTOCOL.md,
lib30.py, run.py, preflight.py, self_check.py, sources.json and preflight.json.
The pre-data amendment is present in PROTOCOL.md **at 62a7d428f itself**, so it
is genuinely pre-data. Timeline: collision check 17:11:49Z, sources committed
17:13:42Z, first resource outcome 17:14:21Z, first scientific game 17:14:25Z.
The primary rule was therefore not reinterpreted after the confirmation interval
came back nearly excluding zero, and CPU was predeclared as the governing clock.

### Required changes, applied here

1. **Game count corrected.** The body of this file says "zero pilot-cap hits in
   all 5,400 games". Recounting the saved records gives **1,806 games**: 6
   resource (timing only, outcomes excluded) and **1,800 scientific** = 300
   blocks x 3 arms x 2 stages. 5,400 triple-counts the arms. Cap hits are **0**
   in all 1,806.
2. **The primary's confirmation sign is decided at the boundary.** Its upper
   bound is -0.0005956, the same knife edge as P-C's +0.0002 lower bound. "C is
   nominally worse on the confirmation" should be read as boundary-decided, and
   neither sign should be leaned on.
3. **What `sampler_cpu` measures.** It is the outer total from the start of
   setup to after weighting and systematic resampling, not pilot + main: it
   exceeds that sum on 1.8% of decisions by at most one 1/64 s tick (mean
   surplus 0.00028 s over 13,690 decisions). The game-level gate was applied to
   this total, in which the pilot — equal across arms by construction — is about
   half the cost; that is why the main-phase-only ratio (1.050, 1.044) is larger
   than the matched total ratio (1.021).

No scientific conclusion changes. "No replicated difference" on the primary is
the correct reading of the frozen rule, the CPU-matched-at-game-level label is
earned in both stages, and the replicated secondary P-C remains correctly
labelled weak and uncorrected.
"""

N31 = """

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
"""

for name, text in (("N30", N30), ("N31", N31)):
    p = R13 / name / "RESULTS.md"
    s = p.read_text(encoding="utf-8")
    assert "Claude external audit (2026-11-28)" not in s
    tmp = str(p) + ".newtmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(s.rstrip() + "\n" + text)
    os.replace(tmp, str(p))
    print("appended", name)
