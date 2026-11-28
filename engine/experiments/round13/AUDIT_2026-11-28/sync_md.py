"""Bring PAPER.md and CLAIMS_LEDGER.md into line with main.tex after the
2026-11-28 external audit (N30/N31 cleared, payoff tables re-derived)."""
import os, re, sys
from pathlib import Path

D = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\paper\acg2027")


def rewrite(path, pairs):
    p = D / path
    s = p.read_text(encoding="utf-8")
    bad = []
    for a, b in pairs:
        pat = re.compile(r"\s+".join(map(re.escape, a.split())), re.S)
        m = pat.search(s)
        if not m:
            bad.append(" ".join(a.split())[:70])
            continue
        s = s[:m.start()] + b + s[m.end():]
    if bad:
        print("NOT FOUND in", path)
        for x in bad:
            print("  ", x)
        return False
    tmp = str(p) + ".newtmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    os.replace(tmp, str(p))
    print("updated", path)
    return True


PAPER = [
# intro
("A predeclared equal-CPU policy-game experiment (N30) finds no replicated gain from the learned proposal; it is self-checked and pending external review.",
 "A predeclared equal-CPU policy-game experiment finds no replicated gain from the learned proposal [N30], and matched learners at the boundary itself carry 5-10 times the regret the boundary effect is worth [N31]."),
# payoff provenance in Sect. 2
("The payoff tables were replayed entry by entry by the implementing agent with separately written legal-move, trick-winner and scoring code. The external audit checked all 113,060 [N22] entries against six structural invariants (every score is 0 or 10 + b; the hero hand is constant across worlds; legal actions lie in that hand; owner encodings match allocations; every world partitions the deck; posterior indices are valid) with zero violations, and for [N27] independently re-enumerated the worlds and checked all 463,102 entries to be 0 or 10 + b. It did *not* re-derive the scores from the engine's own rollout. We state this dependency rather than imply a second derivation.",
 "Every exact result below rests on these tables, so they were re-derived from scratch. An external auditor wrote a second implementation of the rules (deck, follow-suit legality, the trump-then-led-suit comparison, the hook and exact-hit scoring), of the context decoder and structural-world enumeration, and of the fixed TA continuation, sharing no code with the engine or with any task module, and recomputed every table entry. It reproduces **all 113,060 [N22] entries, all 463,102 [N27] entries**, the one-step tables [N12] and a sample of the learner-evaluation tables [N31] **with zero mismatches**, together with every structural world list, owner matrix and legal-action list. Earlier passes had checked the same tables against six structural invariants with zero violations."),
# N30 result sentence: the game count and the labels
("**Result (self-checked; pending external review).** All 600 blocks completed with zero pilot-cap hits, and an independently written reader found no inconsistency in any of the 5,400 games.",
 "**Result.** All 600 blocks completed with zero pilot-cap hits in all 1,800 games, and two independently written readers recomputed every game and all 13,690 per-decision records without finding an inconsistency."),
("so we report it as a weak, secondary indication only. All effects are below 1 point on a hero score near 168, from a handful of searched decisions per game.",
 "so we report it as a weak, secondary indication only. The confirmation C−B upper bound (−0.0006) and the confirmation P−C lower bound (+0.0002) both sit on the knife edge, and neither sign should be leaned on. All effects are below 1 point on a hero score near 168, from a handful of searched decisions per game."),
# N31 paragraph: label and the capacity split
("**Matched learners at the boundary (N31; self-checked, pending external review).**",
 "**Matched learners at the boundary [N31].**"),
("All three learners are an order of magnitude worse than the ideal product belief on the same keys (mean regret about 0.09–0.12 against 0.01–0.02; joint KL about 0.85–1.1 nats). A per-key mixture fit reaches KL 0.03, so the family is not the limit. At this scale, learning error swamps the boundary effect, and every fit stopped at the top epoch of its selection grid.",
 "All three learners are 5-10x worse than the ideal product belief on the same keys: mean regret 0.086-0.119 against 0.011 and 0.018 for p*, wrong choices at 3-4% against 5/283 and 3/336, and joint KL 0.85-1.11 nats. A uniform belief on F is worse still (0.272 [0.038, 0.505] and 0.256 [0.077, 0.435]), so the measure has power. The gap is mostly amortisation rather than family capacity: fitting a single product *per key* reaches mean KL 0.378 on the same held keys, and a per-key four-mixture reaches 0.014. So the mixture family can represent these posteriors almost exactly, the product family cannot, and an amortized learner of either family is a further factor of about three from its own family's floor. Every fit stopped at the top epoch of its selection grid."),
# limitations
("*Payoff provenance.* The external audit verified everything downstream of the integer payoff tables and checked the tables by structural invariants, but did not re-derive them from the engine.",
 "*Learner budget.* Every one of the 15 [N31] fits selected the top epoch of its {10, 20, 40} grid with validation loss still falling, so the learner comparison is between under-trained pipelines. No epochs were extended after that was seen, and no convergence or capacity conclusion follows."),
("At matched CPU the learned proposal shows no replicated gain over the bid-likelihood sampler (N30, self-checked, pending external review).",
 "At matched CPU the learned proposal shows no replicated gain over the bid-likelihood sampler [N30]."),
]

LEDGER = [
("| T4 | N22 payoff entries checked by six invariants, 0 violations (Sect. 2) | 113,060 entries | EXACT | `CLAUDE_AUDIT_2026-11-27.md` §N22 | A27 (invariants only; not re-derived from engine) |",
 "| T4 | N22 payoff entries re-derived from the rules by a separate implementation, 0 mismatches (Sect. 2) | 113,060 entries | EXACT | `CLAUDE_AUDIT_2026-11-28.md` §payoff | VALIDATED (independent re-derivation) |"),
("| T5 | N27 worlds re-enumerated; payoff entries all 0 or 10+b (Sect. 2) | 463,102 entries | EXACT | `CLAUDE_AUDIT_2026-11-27.md` §N27 | A27 (not re-derived from engine) |",
 "| T5 | N27 payoff entries re-derived from the rules by a separate implementation, 0 mismatches (Sect. 2) | 463,102 entries | EXACT | `CLAUDE_AUDIT_2026-11-28.md` §payoff | VALIDATED (independent re-derivation) |"),
("| E10 | N30 primary C−B hero score, screen / confirmation | −0.297 [−0.851, +0.258] / −0.560 [−1.119, −0.0006]; rule: no replicated difference | GAME-paired (n=300 per stage, four-seat stratified Welch t95) | PENDING external (self-checked + independent reader, R13/N30/RESULTS.md) |",
 "| E10 | N30 primary C−B hero score, screen / confirmation | −0.297 [−0.851, +0.258] / −0.560 [−1.119, −0.0006]; rule: no replicated difference | GAME-paired (n=300 per stage, four-seat stratified Welch t95) | VALIDATED (Claude 2026-11-28, with changes) |"),
]

ok = rewrite("PAPER.md", PAPER) and rewrite("CLAIMS_LEDGER.md", LEDGER)
sys.exit(0 if ok else 1)
