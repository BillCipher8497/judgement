import os, re, shutil
from pathlib import Path

ROOT = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research")
P = ROOT / "AGENTS.md"
s = P.read_text(encoding="utf-8")
ok = True


def sub(a, b, count=1):
    global s, ok
    pat = re.compile(r"\s+".join(map(re.escape, a.split())), re.S)
    m = pat.search(s)
    if not m:
        print("NOT FOUND:", " ".join(a.split())[:70])
        ok = False
        return
    s = s[:m.start()] + b + s[m.end():]


HANDOFF = """Last updated: 2026-11-28 (Claude: N30 and N31 externally validated; the payoff tables re-derived independently and the standing limitation retired; the paper compiles at 14 pages against a 12-page limit).

**Current handoff — 28 November 2026 (Claude, continuation). Read `CLAUDE_AUDIT_2026-11-28.md`, then `REPORT_2026-11-28.md`, then `LOCAL_REVIEW_LOGBOOK.md`.**
- **N30 and N31 are externally validated, PASS-with-changes.** Each was recomputed by a reader written from scratch, importing no task code and rerunning no task verifier; 0 problems each. Scripts in `engine/experiments/round13/AUDIT_2026-11-28/`.
  - N30: every per-game record and **all 13,690 per-decision records at full depth**. Firstness holds — the pre-data amendment is inside the freeze commit `62a7d428f` itself, CPU was predeclared as governing, and the protocol has not changed since, so the primary rule was not reinterpreted. Primary C−B screen −0.297 [−0.851, +0.258], confirmation −0.560 [−1.119, −0.0006] → **no replicated difference**, confirmed.
  - N31: all **2,048 held keys × 15 fits** re-forwarded from the raw weights with exact `Fraction` regret; all 30,720 choices, regrets, KLs and marginal errors match. The 447 excluded ids reproduce and the 5 known witnesses (1477, 1965, 233, 2296, 2699) are absent from every split.
- **Changes required and applied:** N30's "5,400 games" is really **1,806** (1,800 scientific); its primary confirmation sign is decided by 6e-4 and should not be leaned on. N31's "per-key mixture reaches KL 0.03" is a **mixture-family** statement — the **product** family's own per-key optimum on held keys is **0.378** (0.255 on train), so amortisation, not capacity, accounts for most of arms A and B's gap; an independent longer fit reaches mixture KL 0.0136.
- **The payoff-table weakness is CLOSED.** A fresh implementation of the toy rules, the key decoder, the world enumeration and the fixed TA continuation — sharing no code with `judgement/` or any task module — re-derived **778,644 integer entries over 1,951 tables with 0 mismatches** (N22 all 64, N27 all 256, N12 all 1,375, N31 256 sampled), with four negative controls. Never say "checked by invariants, not re-derived" again.
- **Paper:** compiles for the first time. **14 pages against the 12-page LNCS limit**, body ending p12, conclusion plus 18 refs to p14. Getting under the limit needs ~2 pages cut from audited content — an owner scope decision, with ranked options in `REPORT_2026-11-28.md`. Author block filled from the git identity (**confirm the name, affiliation and e-mail**). Standard citations added and verified. Tectonic 0.15.0 and `llncs.cls` live in the session scratchpad only; nothing was added to the repo or to `pip`.
- **Still pending external:** round12 N4–N7; N18 stays held on N4.
- **Tests:** 283 passed, 1 skipped (36.57s). NumPy 2.5.4, torch 2.15.0+cpu, nothing installed or upgraded.

"""

old_head = """Last updated: 2026-11-27 (Claude: round13 audit complete and published; N30 and N31 complete, self-checked, pending external).

**Current handoff — 27 November 2026 (Claude, continuation). Read `CLAUDE_AUDIT_2026-11-27.md` and `REPORT_2026-11-27.md` first.**"""
sub(old_head, HANDOFF + """**27 November 2026 handoff — historical.** Read `CLAUDE_AUDIT_2026-11-27.md` and `REPORT_2026-11-27.md`.""")

# Current status block
sub("""## Current status
**N28/N29 handoff — 23 November 2026.** Read""",
"""## Current status
**28 November 2026 (Claude).** N30 and N31 are **externally validated** (PASS-with-changes); the required changes are appended to each RESULTS.md. The **payoff tables are closed**: 778,644 integer entries over 1,951 tables re-derived by a separate implementation with 0 mismatches, so the inherited limitation is retired. The paper compiles at **14 pages against a 12-page limit** and needs an owner decision on ~2 pages of cuts. Round12 N4–N7 remain pending external, and N18 stays held on N4. Engine suite 283 passed, 1 skipped (36.57s). Nothing installed or upgraded; NumPy 2.5.4, torch 2.15.0+cpu. Blocks below are historical.

**N28/N29 handoff — 23 November 2026.** Read""")

# Results so far: add a leading bullet
sub("""## Results so far (headline numbers; details in the report and STATUS files)
- **N28/N29 pending external:**""",
"""## Results so far (headline numbers; details in the report and STATUS files)
- **Payoff tables independently re-derived (Claude, 2026-11-28):** 778,644 integer entries over 1,951 tables, **0 mismatches**, by a fresh implementation of the toy rules, key decoder, world enumeration and fixed TA continuation sharing no code with `judgement/` or any task module. Complete coverage of N22 (64 contexts, 113,060), N27 (256, 463,102) and N12 (1,375, 49,126), plus 256 sampled N31 held tables (153,356). Exhaustive integer recomputation over fixed finite sets; no sampling interval. World-hand arrays, owner matrices, unseen lists and action lists matched; four negative controls caught a changed entry, a reversed action list, a swapped world and a dropped row.
- **N30 externally validated (Claude, 2026-11-28, with changes):** equal-CPU policy games, CPU-matched at game level in both stages (C/B 1.0211 [1.0096, 1.0326] and 1.0205 [1.0089, 1.0321], n=300 paired games, t95%). Primary C−B screen −0.2966667 [−0.8512573, +0.2579240], confirmation −0.5600000 [−1.1194044, −0.0005956] → **no replicated difference**. Mean ESS 134.5/143.7 (C) against 545.5/518.1 (B). Secondary P−C above 0 in both stages (+0.803 [+0.287, +1.319]; +0.533 [+0.0002, +1.066]) — weak and uncorrected. **1,806 games total, 1,800 scientific**, zero pilot-cap hits. CPU, not wall; one shared-load host; one hero against 3×TA; NT-only search on at most three cards.
- **N31 externally validated (Claude, 2026-11-28, with changes):** matched learner controls. Primary C−A exact regret screen −0.01633 [−0.04243, +0.00977] (283 relevant keys, 17 hands), confirmation −0.03251 [−0.05885, −0.00618] (336, 26), own-hand cluster-robust t95% → **no replicated difference**; B−A and C−B likewise. Learner mean regret 0.086–0.119 against **0.011 and 0.018** for the ideal product belief on the same keys, wrong choices 3–4% against 5/283 and 3/336, joint KL 0.85–1.11 nats. The uniform control has power (0.2715 [0.0381, 0.5049]; 0.2560 [0.0771, 0.4350]). Per-key fits: product-family optimum **0.378** on held keys (0.255 on train), 4-mixture **0.0136** — so amortisation, not family capacity, dominates arms A and B's gap. All 15 fits stopped at boundary epoch 40; one toy NT condition under fixed private TA; not prevalence, not 52-card, not game score.
- **N28/N29 pending external:**""")

# Next steps
sub("""## Next steps (priority order)
0. Claude external review of N28/N29/M24 and N27/M23 with inherited N25/M22.
   Earlier R0/N20/N21/N22/N24, M20/M21 and N4/N5/N6/N7 holds persist.
1. N30 proposal: explicit new game-budget estimand, fresh seeds/gates and fixed
   paired replicated outcomes; do not relabel CPU as walltime or old secondary CIs.
2. N31 proposal: matched objective/family NumPy learners, linear/architecture
   controls, new hand/key holds and replication; known witnesses are not validation.
3. Literature/novelty/proof audit before submission; guide playtest and larger-toy
   encoder/team/equilibrium questions remain separate.""",
"""## Next steps (priority order)
0. **Owner decision on the paper's length.** It compiles at 14 pages against a
   12-page LNCS limit, body ending p12. Cutting ~2 pages means removing audited
   content; ranked options are in `REPORT_2026-11-28.md`. Also confirm the
   author block (name, affiliation, e-mail).
1. **Literature and novelty audit** before submission. The map is bounded, so no
   first-use claim is supportable yet. Frank et al.'s page range rests on one
   bibliographic source.
2. **Push N30 and N31 now that they are cleared**, then keep round12 N4–N7 held
   until they have an external verdict; N18 stays held on N4.
3. **N32 proposal (predeclared, not run):** a properly extended training budget
   for the boundary learners, to decide whether N31's learning gap is a budget
   artifact or structural. It needs a **new** protocol and fresh seeds, never an
   extension of N31's, since N31's grid was frozen before its data.
4. Guide playtest and the larger-toy encoder, team and equilibrium questions
   remain separate.""")

# Session log row
sub("""| 2026-11-27 | Claude continuation: audit, publish, N30/N31, paper |""",
"""| 2026-11-28 | Claude: N30/N31 external validation, payoff tables closed, paper compiled | N30 and N31 both PASS-with-changes under independent readers (0 problems each): all 13,690 N30 per-decision records and all 2,048 N31 held keys x 15 fits recomputed from raw arrays and weights. Firstness confirmed for both. Re-derived 778,644 integer payoff entries over 1,951 tables with 0 mismatches by a fresh implementation of the rules, retiring the inherited payoff limitation. Paper compiled for the first time (Tectonic + llncs, scratchpad only): 14 pages against a 12-page limit; author block and verified standard citations added; N31's scale finding moved into the abstract and conclusion. Suite 283 passed, 1 skipped (36.57s). |
| 2026-11-27 | Claude continuation: audit, publish, N30/N31, paper |""")

if not ok:
    raise SystemExit(1)
tmp = str(P) + ".newtmp"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
os.replace(tmp, str(P))
shutil.copyfile(str(P), str(ROOT / "engine/AGENTS.md"))
print("AGENTS updated and mirrored")
