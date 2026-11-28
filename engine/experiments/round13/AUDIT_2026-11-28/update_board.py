import os, re
from pathlib import Path

ROOT = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research")
B = ROOT / "engine/experiments/round13/BOARD.md"
s = B.read_text(encoding="utf-8")

header = """Current 2026-11-28 (Claude, continuation): **N30 and N31 EXTERNALLY VALIDATED** (PASS-with-changes), and the **payoff tables are CLOSED**. Both tasks were recomputed by readers written from scratch — for N30 every per-game record and all 13,690 per-decision records at full depth; for N31 all 2,048 held keys x 15 fits re-forwarded from the raw weights with exact Fraction regret — with 0 problems each. Firstness holds in both: N30's pre-data amendment is inside the freeze commit 62a7d428f, and N31's pre-fit correction b22000c33 precedes the earliest fit. Changes required: N30's "5,400 games" is really 1,806 (1,800 scientific), and the primary's confirmation sign is boundary-decided (-0.0006); N31's "per-key mixture reaches KL 0.03" is a mixture-family statement, while the product family's own per-key optimum on held keys is 0.378, so amortisation accounts for most of arms A and B's gap. Separately, a fresh implementation of the toy rules, the key decoder, the world enumeration and the fixed TA continuation — sharing no code with the engine or any task module — re-derived **778,644 integer payoff entries across 1,951 tables (N22 all 64, N27 all 256, N12 all 1,375, N31 256 sampled) with 0 mismatches**, retiring the standing limitation that the tables had only ever been checked by invariants. Engine suite 283 passed, 1 skipped (36.57s). See CLAUDE_AUDIT_2026-11-28.md. Earlier header lines are historical.

"""

assert "2026-11-28" not in s.split("\n")[0]
s = header + s

# task rows
s = s.replace(
"| N30 | Equal-CPU policy games (B, C, P) under the N28 CPU controller | **complete; self-checked, pending external** |",
"| N30 | Equal-CPU policy games (B, C, P) under the N28 CPU controller | **validated (Claude 28Nov, with changes)** |")
s = s.replace(
"| N31 | Matched learner objective/family controls (A product+marginal CE / B product+joint NLL / C 4-mixture+joint NLL), NT multi-step, held own hands | **complete; self-checked, pending external** |",
"| N31 | Matched learner objective/family controls (A product+marginal CE / B product+joint NLL / C 4-mixture+joint NLL), NT multi-step, held own hands | **validated (Claude 28Nov, with changes)** |")
s = s.replace(
"Independent reader: 0 problems. |",
"Independent reader: 0 problems. External audit: all 13,690 per-decision records re-read, 0 problems; 1,806 games total (not 5,400); confirmation sign boundary-decided. |")
s = s.replace(
"Learners ~10x ideal-product regret (0.09-0.12 vs 0.01-0.02); all fits at boundary epoch 40. |",
"Learners 5-10x ideal-product regret (0.086-0.119 vs 0.011/0.018); all fits at boundary epoch 40. External audit: all 2,048 held keys x 15 fits re-forwarded from raw weights, 0 problems; 447 excluded ids and 5 known witnesses confirmed absent; held per-key product optimum is 0.378, so amortisation dominates arms A/B's gap. |")

tmp = str(B) + ".newtmp"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
os.replace(tmp, str(B))
print("board updated")
