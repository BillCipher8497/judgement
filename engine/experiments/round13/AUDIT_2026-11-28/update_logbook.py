import os
from pathlib import Path

ROOT = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research")
P = ROOT / "LOCAL_REVIEW_LOGBOOK.md"
s = P.read_text(encoding="utf-8")
assert not s.startswith("# 28 November")

ENTRY = """# 28 November 2026 — N30 and N31 externally validated; the payoff tables are closed

**N30 and N31 both PASS, with changes.** Each was recomputed by a reader written from scratch for this audit, importing no task code and rerunning no task verifier. Full evidence: CLAUDE_AUDIT_2026-11-28.md; scripts in round13/AUDIT_2026-11-28/.

- **N30:** every per-game record and **all 13,690 per-decision records at full depth** — weights, ESS, systematic resampling indices, unique worlds, the 0.100 s CPU pilot stop, the NT/3-card/seat conditions, the tie rule, the seed addresses, 10+bid scoring across all 25 rounds, every contrast, ratio and gate. **0 problems.** The pre-data amendment is inside the freeze commit `62a7d428f` itself, so it is genuinely pre-data, and CPU was predeclared as governing; the protocol text has not changed since, so the primary rule was not reinterpreted after the confirmation interval came back nearly excluding zero.
- **N31:** all **2,048 held keys × 15 fits** re-forwarded from the raw `state_dict` tensors with an independent numpy forward pass, own normalisation, own tie rule and exact `Fraction` regret. All 30,720 choices, regrets, KLs and marginal errors match, as do every CI and the primary verdict. **0 problems.** The 447 excluded key ids reproduce exactly, and the five known witnesses (1477, 1965, 233, 2296, 2699) are absent from every split.

**Changes required and applied:**
- N30's "zero pilot-cap hits in all 5,400 games" is really **1,806 games** (6 resource, 1,800 scientific); 5,400 triple-counted the arms. Cap hits are 0 in all of them.
- N30's primary confirmation sign is decided by 6e-4 points, the same knife edge as the replicated secondary P−C's +2e-4; neither sign should be leaned on.
- N31's "a per-key mixture reaches KL 0.03" is a **mixture-family** statement. The **product** family's own per-key optimum on held keys is **0.378** (0.255 on train keys), so arms A and B sit about 2.7× their family floor, not 30×: amortisation, not family capacity, accounts for most of their gap. An independent longer fit reaches mixture KL 0.0136, so the recorded 0.030 is a conservative upper bound.
- Boundary-epoch selection (all 15 fits at epoch 40) now appears in the paper's Limitations, not only in Sect. 7.

**The standing payoff-table weakness is CLOSED.** A fresh implementation of the toy rules (deck, follow-suit legality, the trump-then-led-suit comparison, the hook, exact-hit scoring), the 20-byte key decoder, the structural-world enumeration and the fixed TA continuation — sharing no code with the `judgement` package or any round12/round13 task module — re-derived **778,644 integer payoff entries over 1,951 tables with 0 mismatches**: N22 all 64 contexts (113,060), N27 all 256 (463,102), N12 all 1,375 one-step tables (49,126) and 256 sampled N31 held tables (153,356). Stored world-hand arrays, owner matrices, unseen lists and action lists all matched too, and four negative controls confirm the reader detects a single changed entry, a reversed action list, a swapped world and a dropped row. Every exact result in round12/round13 rested on these tables; the limitation "checked by invariants, not re-derived from the engine" is retired.

**Paper.** Compiled for the first time: Tectonic 0.15.0 plus Springer `llncs.cls`, both unpacked in the session scratchpad only — nothing added to the repo or to `pip`. It builds clean at **14 pages against a 12-page LNCS limit**, with the body ending on page 12 and the conclusion plus 18 references running to 14. Author block filled from the project's git identity (confirm before submission). Standard references added and cited where used: Schrijver for LP duality, Csiszár–Körner for Pinsker, Csiszár 1975 for the I-projection Pythagorean identity. Elmachtoub–Grigas now cites Manage. Sci. 68(1):9–26 (2022), verified; the Walsman et al. author list was verified; Frank et al.'s page range 500–507 is confirmed by one bibliographic source only. N30 and N31 are folded in with their external-validation labels, N31's scale finding is in the abstract and conclusion rather than buried, and the payoff-provenance limitation is replaced by the re-derivation. **PAPER.md is no longer a word-for-word mirror of main.tex**: its numbers and labels are synced, but main.tex has further trims.

**Still local / still pending:** round12 N4–N7 have no external verdict, and N18 stays held on N4. The paper draft stays local.

**Tests:** 283 passed, 1 skipped (36.57s). NumPy 2.5.4, torch 2.15.0+cpu, nothing installed or upgraded.

---

"""

tmp = str(P) + ".newtmp"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(ENTRY + s)
os.replace(tmp, str(P))
print("logbook updated")
